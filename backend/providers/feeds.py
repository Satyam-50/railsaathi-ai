"""Provider adapters. Cache only validated observations, never an error payload."""
import json
import math
import os
import time
from datetime import datetime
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


def fetch(url, params, headers=None):
    parts = urlsplit(url)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or parts.query or parts.fragment):
        raise ValueError
    request = Request(url + "?" + urlencode(params), headers=headers or {})
    with build_opener(NoRedirect).open(request, timeout=5) as response:
        return json.loads(response.read(65536))


def latest(j, stored=None):
    params = {k: j[k] for k in ("source", "via", "dest", "first", "second", "arrival", "departure")}
    key = tuple(params.values())
    update = None
    try:
        token = os.getenv("RAIL_TOKEN")
        if not token:
            raise ValueError
        candidate = fetch(os.environ["RAIL_URL"], params, {"Authorization": "Bearer " + token})
        stamp = candidate["stamp"]
        if type(stamp) is not int or not 0 < stamp <= int(time.time() * 1000):
            raise ValueError
        if any(type(candidate[k]) is not int or not 0 <= candidate[k] <= 2880
               for k in ("delay", "onward")):
            raise ValueError
        update = {k: candidate[k] for k in ("stamp", "delay", "onward")}
    except (ValueError, KeyError, TypeError, OSError, TimeoutError):
        pass

    with rail_lock:
        # Re-read *after* the network call so a slower request cannot rewind a newer one.
        old = cache.get(key)
        if stored and (not old or stored["stamp"] > old["stamp"]):
            old = stored
        if update and (not old or update["stamp"] > old["stamp"]):
            old = update
            if len(cache) >= 256:
                cache.pop(next(iter(cache)))
            cache[key] = update
        if not old:
            raise ConnectionError
        return {**j, **{k: old[k] for k in ("stamp", "delay", "onward")},
                "age": max(0, (int(time.time()*1000)-old["stamp"])//60000),
                "cached": not update or update["stamp"] < old["stamp"]}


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
        except (TypeError, ValueError, KeyError, OSError, OverflowError, TimeoutError):
            if old and now - old[0] <= MAX_FALLBACK:
                return dict(old[1], status="stale")
            return dict(status="unavailable", summary="Weather unavailable. Check local conditions.")
