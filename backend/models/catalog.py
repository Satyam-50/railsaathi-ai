import json
import re
from pathlib import Path
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
DATA = Path(__file__).resolve().parents[2] / "data"
STATIONS = json.loads((DATA / "stations.json").read_text(encoding="utf8"))
TRAINS = json.loads((DATA / "sample_trains.json").read_text(encoding="utf8"))


def instant(value):
    result = datetime.strptime(value, "%Y-%m-%dT%H:%M").replace(tzinfo=IST)
    if result.isoformat(timespec="minutes")[:16] != value:
        raise ValueError
    return result


def validate(j):
    allowed = {"mode", "source", "via", "dest", "first", "second", "arrival", "departure",
               "delay", "onward", "walk", "pace", "bags", "kids", "age", "stamp", "fog", "cached", "catalog", "boardDate"}
    if set(j) - allowed or ("stamp" in j and type(j["stamp"]) is not int):
        raise ValueError
    if j["mode"] not in ("Simulation", "Manual", "Live", "Timetable"):
        raise ValueError
    if ("catalog" in j or "boardDate" in j or j["mode"] == "Timetable") and (
            j.get("catalog") not in ("tag", "railradar") or "boardDate" not in j or j["mode"] == "Simulation"):
        raise ValueError
    if j["mode"] == "Timetable" and (j["delay"] or j["onward"] or j["age"] is not None):
        raise ValueError
    route = [j[k] for k in ("source", "via", "dest")]
    if len(set(route)) != 3 or not all(isinstance(s, str) and re.fullmatch(r"[A-Z0-9]{1,10}", s)
                                       and (s in STATIONS or j["mode"] != "Simulation") for s in route):
        raise ValueError
    if any(k in j and type(j[k]) is not bool for k in ("fog", "cached")):
        raise ValueError
    for k in ("first", "second"):
        if not isinstance(j[k], str) or not 1 <= len(j[k]) <= 60 or not j[k].strip() or not j[k].isprintable():
            raise ValueError
    if j["first"].strip().lower() == j["second"].strip().lower():
        raise ValueError
    for k, limit in dict(delay=2880, onward=2880, walk=240).items():
        minimum = -1440 if j["mode"] == "Live" and k != "walk" else 0
        if type(j[k]) is not int or not minimum <= j[k] <= limit:
            raise ValueError
    if not j["walk"] or j["pace"] not in ("Standard", "Senior", "Wheelchair"):
        raise ValueError
    if any(type(j[k]) is not bool for k in ("bags", "kids")):
        raise ValueError
    if not timedelta(0) < instant(j["departure"]) - instant(j["arrival"]) <= timedelta(days=3):
        raise ValueError
    if j["age"] is not None and (type(j["age"]) is not int or j["age"] < 0):
        raise ValueError
