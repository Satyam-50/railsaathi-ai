"""Provider adapters. Cache only validated observations, never an error payload."""
from collections import deque
import json
import math
import os
import time
from datetime import datetime
from http.client import HTTPException
from urllib.error import HTTPError
from backend.providers.config import secret
from backend.providers.railway import Gateway, InvalidRun, LiveGap, MissingObservation, RailRadar
from threading import Lock
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from backend.models.catalog import IST, STATIONS, instant

cache = {}
rail_lock = Lock()
weather_locks = [Lock() for _ in range(32)]
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_TTL = 600
MAX_FALLBACK = 1800


class Quota:
    """Conservative single-process budget, including retries. The provider is authoritative."""
    def __init__(self):
        self.requests = deque()
        self.blocked_until = 0
        self.lock = Lock()

    def take(self):
        with self.lock:
            now = time.monotonic()
            while self.requests and now - self.requests[0] >= 60:
                self.requests.popleft()
            if len(self.requests) >= 30 or now < self.blocked_until:
                raise ConnectionError
            self.requests.append(now)

    def update(self, headers, limited=False):
        delay = 0
        if limited or headers.get("X-RateLimit-Remaining-Min") == "0":
            retry = headers.get("Retry-After", "")
            delay = max(60, int(retry)) if retry.isdecimal() else 60
        if headers.get("X-RateLimit-Remaining-Month") == "0":
            delay = 86400
        if delay:
            with self.lock:
                self.blocked_until = max(self.blocked_until, time.monotonic() + delay)


quota = Quota()


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # An upstream redirect must never receive our Authorization header.
        return None


def fetch(url, params, headers=None, timeout=8):
    parts = urlsplit(url)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or parts.query or parts.fragment):
        raise ValueError
    request = Request(url + "?" + urlencode(params), headers=headers or {})
    with build_opener(NoRedirect).open(request, timeout=timeout) as response:
        if parts.hostname == "api.railradar.in":
            quota.update(response.headers)
        limit = 1024 * 1024 if headers else 65536
        payload = response.read(limit + 1)
        if len(payload) > limit:
            raise ValueError
        return json.loads(payload)


FAILURES = (ValueError, KeyError, TypeError, AttributeError, OSError, OverflowError, HTTPException, RecursionError)
rail_slots = [Lock() for _ in range(16)]


class RailAccessError(ConnectionError):
    """Fixed local diagnostics only. Never include upstream payloads or request headers."""
    def __init__(self, status):
        self.status = status
        super().__init__({
            401: "RailRadar rejected the key. Use the current key from your dashboard.",
            403: "RailRadar denied access. Check whether this endpoint is enabled.",
            429: "RailRadar request limit reached. Wait for the quota to reset.",
        }.get(status, "RailRadar access unavailable."))


_session_key = None


def set_session_key(value):
    """Desktop launcher only. A key is never exported to child processes."""
    global _session_key
    _session_key = value
    with rail_lock:
        cache.clear()


def railradar_configured():
    return os.getenv("RAIL_PROVIDER") == "railradar" and bool(
        _session_key or os.getenv("RAILRADAR_API_KEY") or os.getenv("RAIL_PARAMETER"))


def provider():
    mode = os.getenv("RAIL_PROVIDER", "gateway")
    url = os.getenv("RAIL_URL")
    token = _session_key if mode == "railradar" else None
    token = token or secret("RAILRADAR_API_KEY" if mode == "railradar" else "RAIL_TOKEN", "RAIL_PARAMETER")
    if not token or mode not in ("gateway", "railradar") or (mode == "gateway" and not url):
        raise ConnectionError

    def request(endpoint, params):
        for attempt in range(2):
            if mode == "railradar":
                quota.take()
            try:
                return fetch(endpoint, params, {"Authorization": "Bearer " + token}, timeout=2.5 if mode == "railradar" else 1.25)
            except (OSError, HTTPException) as exc:
                if mode == "railradar" and isinstance(exc, HTTPError):
                    quota.update(exc.headers or {}, exc.code == 429)
                    if exc.code in (401, 403, 429):
                        raise RailAccessError(exc.code) from None
                if attempt or isinstance(exc, HTTPError) and exc.code not in (502, 503, 504):
                    raise
                time.sleep(0.1)

    return RailRadar(request) if mode == "railradar" else Gateway(request, url)


def remember(key, value):
    with rail_lock:
        if len(cache) >= 256:
            cache.pop(next(iter(cache)))
        cache[key] = value


def station_search(query, lang):
    key = ("station", query, lang)
    old = cache.get(key)
    if old and time.monotonic() - old[0] < 300:
        return old[1]
    try:
        rows = provider().search(query, lang)
        remember(key, (time.monotonic(), rows))
        return rows
    except FAILURES:
        raise ConnectionError from None


def latest(j, stored=None, details=None):
    params = {k: j[k] for k in ("source", "via", "dest", "first", "second", "arrival", "departure")}
    key = (os.getenv("RAIL_PROVIDER", "gateway"), os.getenv("RAIL_URL"), *params.values())
    with rail_slots[hash(key) % len(rail_slots)]:
        old = cache.get(key)
        if stored and stored.get("age") is not None and (not old or stored["stamp"] > old["stamp"]):
            old = {k: stored[k] for k in ("stamp", "delay", "onward")}
        reused = True
        problem = old.get("problem") if old else None
        if not old or time.monotonic() - old.get("fetched", -100) >= 30:
            try:
                service = provider()
                data = service.observe(params)
                stamp = data["stamp"]
                stamps = data.get("stamps", [stamp, stamp])
                if (len(stamps) != 2 or type(stamp) is not int or
                        any(type(v) is not int or not 0 < v <= int(time.time()*1000) for v in stamps)
                        or min(stamps) != stamp or
                        any(type(data[k]) is not int or not (-1440 if service.name == "RailRadar" else 0)
                            <= data[k] <= 2880 for k in ("delay", "onward"))):
                    raise ValueError
                reused = False
                if old:
                    previous = old.get("stamps")
                    # One leg may advance while the older leg still sets freshness.
                    # Never rewrite a frozen observation.
                    if not previous and stamp <= old["stamp"]:
                        raise ValueError
                    if previous and any(
                            t < last or (t == last and data[k] != old[k])
                            for t, last, k in zip(stamps, previous, ("delay", "onward"))):
                        problem = "conflict"
                        raise ValueError
                    reused = stamps == previous
                problem = None
                old = dict(delay=data["delay"], onward=data["onward"], stamp=stamp, stamps=stamps,
                           fetched=time.monotonic(), source=service.name)
                remember(key, old)
            except InvalidRun:
                cache.pop(key, None)
                raise LiveGap("changed") from None
            except FAILURES as exc:
                if not old:
                    if isinstance(exc, MissingObservation):
                        raise LiveGap("inbound" if exc.args == ("inbound",) else "onward") from None
                    if isinstance(exc, RailAccessError):
                        raise LiveGap("quota" if exc.status == 429 else "access") from None
                    if isinstance(exc, (ValueError, KeyError, TypeError, AttributeError)):
                        raise LiveGap("mismatch") from None
                problem = problem or "missing"
                if old:
                    old["problem"] = problem
        if not old:
            raise ConnectionError
        age = max(0, (int(time.time()*1000)-old["stamp"])//60000)
        if problem:
            age = None
        if details is not None:
            if problem:
                details["issue"] = problem
            details["provider"] = old.get("source", "Stored")
            if "catalog" not in j and age is not None and age <= 30 and old.get("source") == "RailRadar":
                if "services" not in old:
                    try:
                        old["services"] = provider().timetable(params)
                    except FAILURES:
                        old["services"] = []
                details["services"] = old["services"]
        return {**j, **{k: old[k] for k in ("stamp", "delay", "onward")}, "age": age, "cached": reused}


def number(value, low, high):
    if type(value) not in (float, int) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError
    return value


def parse_weather(result, now):
    current, hourly = result["current"], result["hourly"]
    if result["utc_offset_seconds"] != 19800:
        raise ValueError
    observed = instant(current["time"])
    if not -900 <= now - observed.timestamp() <= 3600:
        raise ValueError
    hours = []
    for stamp, temp, distance in zip(hourly["time"], hourly["temperature_2m"],
                                     hourly["visibility"], strict=True):
        if instant(stamp) >= observed:
            hours.append(dict(time=stamp, temperature=number(temp, -100, 70),
                              visibility=number(distance, 0, 1000000)))
    if not hours:
        raise ValueError
    return dict(source="Open-Meteo", observed=current["time"],
                fetched=datetime.fromtimestamp(now, IST).isoformat(timespec="seconds"),
                temperature=number(current["temperature_2m"], -100, 70),
                humidity=number(current["relative_humidity_2m"], 0, 100),
                visibility=number(current["visibility"], 0, 1000000),
                code=number(current["weather_code"], 0, 99), hours=hours[:3])


def weather(code):
    coords = STATIONS.get(code)
    if coords:
        _, lat, lon = coords
    else:
        # Only provider-resolved stops can extend the local weather catalogue.
        saved = cache.get(("geo", code))
        if not saved or time.monotonic() - saved[0] >= 3600:
            return dict(status="unavailable")
        lat, lon = saved[1]
    with weather_locks[hash(code) % len(weather_locks)]:
        now = time.time()
        old = cache.get(code)
        if old and now - old[0] < WEATHER_TTL:
            return dict(old[1], status="cached")
        try:
            result = fetch(WEATHER_URL, dict(
                latitude=lat, longitude=lon, timezone="Asia/Kolkata",
                current="temperature_2m,relative_humidity_2m,visibility,weather_code",
                hourly="temperature_2m,visibility", forecast_hours=5))
            data = parse_weather(result, time.time())
            remember(code, (time.time(), data))
            return dict(data, status="fresh")
        except FAILURES:
            if old and now - old[0] <= MAX_FALLBACK:
                return dict(old[1], status="stale")
            return dict(status="unavailable", summary="Weather unavailable. Check local conditions.")
