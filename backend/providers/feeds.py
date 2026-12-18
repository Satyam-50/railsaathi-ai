"""Provider adapters. Cache only validated observations, never an error payload."""
import json
import math
import os
import time
from datetime import datetime
from http.client import HTTPException
from urllib.error import HTTPError
from backend.providers.config import secret
from backend.providers.railway import Gateway, InvalidRun, RailRadar
from threading import Lock
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from backend.models.catalog import IST, STATIONS, instant

cache = {}
rail_lock = Lock()
weather_locks = {code: Lock() for code in STATIONS}
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_TTL = 600
MAX_FALLBACK = 1800


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # An upstream redirect must never receive our Authorization header.
        return None


def fetch(url, params, headers=None, timeout=5):
    parts = urlsplit(url)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or parts.query or parts.fragment):
        raise ValueError
    request = Request(url + "?" + urlencode(params), headers=headers or {})
    with build_opener(NoRedirect).open(request, timeout=timeout) as response:
        limit = 1024 * 1024 if headers else 65536
        payload = response.read(limit + 1)
        if len(payload) > limit:
            raise ValueError
        return json.loads(payload)


FAILURES = (ValueError, KeyError, TypeError, AttributeError, OSError, OverflowError, HTTPException, RecursionError)
rail_slots = [Lock() for _ in range(16)]


def provider():
    mode = os.getenv("RAIL_PROVIDER", "gateway")
    url = os.getenv("RAIL_URL")
    token = secret("RAILRADAR_API_KEY" if mode == "railradar" else "RAIL_TOKEN", "RAIL_PARAMETER")
    if not token or mode not in ("gateway", "railradar") or (mode == "gateway" and not url):
        raise ConnectionError

    def request(endpoint, params):
        for attempt in range(2):
            try:
                return fetch(endpoint, params, {"Authorization": "Bearer " + token}, timeout=1.25)
            except (OSError, HTTPException) as exc:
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
        if not old or time.monotonic() - old.get("fetched", -100) >= 30:
            try:
                service = provider()
                data = service.observe(params)
                stamp = data["stamp"]
                stamps = data.get("stamps", [stamp, stamp])
                if (len(stamps) != 2 or type(stamp) is not int or
                        any(type(v) is not int or not 0 < v <= int(time.time()*1000) for v in stamps)
                        or min(stamps) != stamp or
                        any(type(data[k]) is not int or not 0 <= data[k] <= 2880 for k in ("delay", "onward"))):
                    raise ValueError
                if old:
                    previous = old.get("stamps")
                    # One leg may advance while the older leg still sets freshness.
                    # Never rewrite a frozen observation.
                    if not previous and stamp <= old["stamp"]:
                        raise ValueError
                    if previous and (stamps == previous or any(
                            t < last or (t == last and data[k] != old[k])
                            for t, last, k in zip(stamps, previous, ("delay", "onward")))):
                        raise ValueError
                old = dict(delay=data["delay"], onward=data["onward"], stamp=stamp, stamps=stamps,
                           fetched=time.monotonic(), source=service.name)
                remember(key, old)
                reused = False
            except InvalidRun:
                cache.pop(key, None)
                raise ConnectionError from None
            except FAILURES:
                pass
        if not old:
            raise ConnectionError
        age = max(0, (int(time.time()*1000)-old["stamp"])//60000)
        if details is not None:
            details["provider"] = old.get("source", "Stored")
            if age <= 30 and old.get("source") == "RailRadar":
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
    if code not in STATIONS:
        return dict(status="unavailable")
    _, lat, lon = STATIONS[code]
    with weather_locks[code]:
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
            cache[code] = time.time(), data
            return dict(data, status="fresh")
        except FAILURES:
            if old and now - old[0] <= MAX_FALLBACK:
                return dict(old[1], status="stale")
            return dict(status="unavailable", summary="Weather unavailable. Check local conditions.")
