"""Two scheduled legs, joined at a passenger halt. All dates are local IST."""
import json
import re
import time
from datetime import date, datetime, timedelta
from backend.models.catalog import DATA, STATIONS, instant
from backend.providers import feeds

BOOK = json.loads((DATA / "timetable.json").read_text(encoding="utf8"))
DAY = timedelta(days=1)
CODE = re.compile("[A-Z0-9]{1,10}")
NUMBER = re.compile("[A-Z0-9]{3,10}")


def published(number, name, days, rows):
    stops = {}
    for code, arrive, depart, *offset in rows:
        day = offset[0] if offset else 1
        stop = dict(name=STATIONS[code][0])
        if arrive:
            stop["arrival"] = (arrive, day)
        if depart:
            stop["departure"] = (depart, day)
        stops[code] = stop
    return dict(number=number, name=name, days=set(map(int, days)), stops=stops)


LOCAL = {row[0]: published(*row) for row in BOOK["services"]}


def lookup(key, ttl, read):
    with feeds.rail_slots[hash(key) % len(feeds.rail_slots)]:
        old = feeds.cache.get(key)
        if old and time.monotonic() - old[0] < ttl:
            return old[1]
        try:
            service = feeds.provider()
            if service.name != "RailRadar":
                raise ConnectionError
            result = read(service)
        except feeds.RailAccessError:
            raise
        except feeds.FAILURES:
            raise ConnectionError from None
        feeds.remember(key, (time.monotonic(), result))
        return result


def search(q, lang):
    if not 2 <= len(q.strip()) <= 40:
        raise ValueError
    return lookup(("names", q, lang), 600, lambda api: api.trains(q, lang))


def running_status(number, origin=""):
    if not re.fullmatch("[0-9]{3,10}", number) or (
            origin and date.fromisoformat(origin).isoformat() != origin):
        raise ValueError
    result = lookup(("running", number, origin), 60, lambda api: api.status(number, origin))
    if result["state"] != "running":
        return result
    age = int((time.time() - datetime.fromisoformat(result["stamp"]).timestamp()) // 60)
    if age < 0:
        raise ConnectionError
    if age > 30:
        return dict(provider=result["provider"], number=number, origin=result["origin"],
                    state="stale", stamp=result["stamp"], age=age)
    return dict(result, age=age)


def schedule(number):
    return lookup(("route", number), 3600, lambda api: api.schedule(number))


def leg(train, start, end, boarding):
    stops = train["stops"]
    if start not in stops or end not in stops or list(stops).index(start) >= list(stops).index(end):
        return None
    if "departure" not in stops[start] or "arrival" not in stops[end]:
        return None
    dep, day = stops[start]["departure"]
    arr, dest_day = stops[end]["arrival"]
    origin = boarding - (day - 1) * DAY
    if origin.isoweekday() not in train["days"]:
        return None
    depart = instant(f"{boarding}T{dep}")
    arrive = instant(f"{origin + (dest_day - 1) * DAY}T{arr}")
    if not depart < arrive <= depart + 10 * DAY:
        return None
    if train is LOCAL.get(train["number"]):
        if origin.year != BOOK["edition"] or boarding.year != BOOK["edition"]:
            return None
    return depart, arrive


def connections(body):
    catalog, source, dest = body["catalog"], body["source"], body["dest"]
    boarding = date.fromisoformat(body["boardDate"])
    if (set(body) - {"source", "dest", "first", "second", "catalog", "boardDate"}
            or source == dest or not all(CODE.fullmatch(c) for c in (source, dest))
            or boarding.isoformat() != body["boardDate"] or not 2000 <= boarding.year <= 2100):
        raise ValueError
    numbers = [body.get(k, "") for k in ("first", "second")]
    if catalog == "railradar":
        if not all(NUMBER.fullmatch(n) for n in numbers) or numbers[0] == numbers[1]:
            raise ValueError
        first, second = ([schedule(n)] for n in numbers)
    elif catalog == "tag":
        if boarding.year != BOOK["edition"] or any(n and n not in LOCAL for n in numbers):
            raise ValueError
        first, second = ([LOCAL[n]] if n else LOCAL.values() for n in numbers)
    else:
        raise ValueError

    results = []
    for a in first:
        for b in second:
            if a["number"] == b["number"]:
                continue
            common = (a["stops"].keys() & b["stops"].keys()) - {source, dest}
            for via in common:
                inbound = leg(a, source, via, boarding)
                if not inbound:
                    continue
                start, arrival = inbound
                for day in (arrival.date(), arrival.date() + DAY):
                    outbound = leg(b, via, dest, day)
                    if not outbound or outbound[0] <= arrival:
                        continue
                    departure, end = outbound
                    if catalog == "railradar":
                        for code, train in ((source, a), (via, a), (dest, b)):
                            coords = train["stops"][code].get("coords")
                            if coords and code not in STATIONS:
                                feeds.remember(("geo", code), (time.monotonic(), coords))
                    results.append(dict(source=source, dest=dest, via=via, interchange=a["stops"][via]["name"],
                                        catalog=catalog, boardDate=boarding.isoformat(),
                                        first=a["number"], second=b["number"], firstName=a["name"], secondName=b["name"],
                                        start=start.isoformat()[:16], arrival=arrival.isoformat()[:16],
                                        departure=departure.isoformat()[:16], end=end.isoformat()[:16],
                                        available=int((departure-arrival).total_seconds() // 60)))
                    break
    return sorted(results, key=lambda r: (r["end"], r["available"], r["via"]))[:50]


def validate_selection(j):
    query = {k: j[k] for k in ("source", "dest", "first", "second", "boardDate", "catalog")}
    for row in connections(query):
        if all(j[k] == row[k] for k in ("arrival", "departure", "via")):
            return row
    raise ValueError


def later(j):
    day = instant(j["departure"]).date()
    via, dest = j["via"], j["dest"]
    rows = []
    for when in (day, day + DAY):
        if j["catalog"] == "railradar":
            params = dict(via=via, dest=dest, departure=str(when), second=j["second"] if day == when else "")
            key = ("later", via, dest, when, params["second"])
            rows.extend(lookup(key, 900, lambda api: api.timetable(params)))
            continue
        for service in LOCAL.values():
            pair = leg(service, via, dest, when)
            if pair:
                rows.append(dict(name=service["number"] + " · " + service["name"],
                                 departure=pair[0].isoformat(), arrival=pair[1].isoformat()))
    return rows
