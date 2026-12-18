"""Railway provider boundary. Each adapter returns an observed two-leg update."""
from datetime import datetime, timedelta
import math
import re
from urllib.parse import quote

from backend.models.catalog import IST, instant


class InvalidRun(ValueError):
    """An explicit exception invalidates even the last known verdict."""


def timestamp(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("Timestamp requires an offset")
    return dt.astimezone(IST)


def required(condition):
    if not condition:
        raise ValueError("Incomplete railway observation")


class Gateway:
    name = "Gateway"

    def __init__(self, request, endpoint):
        self.request, self.endpoint = request, endpoint

    def observe(self, params):
        data = self.request(self.endpoint, params)
        if data.get("cancelled") or data.get("exceptions"):
            raise InvalidRun
        return data

    def search(self, query, lang):
        return []


class RailRadar:
    name = "RailRadar"
    root = "https://api.railradar.in/v1"

    def __init__(self, request):
        self.request = request

    def get(self, path, **params):
        result = self.request(self.root + path, params)
        required(result["success"] is True)
        return result["data"]

    def search(self, query, lang):
        rows = self.get("/lookup/search/stations", q=query, lang=lang, limit=10)
        return [{"code": s["code"], "name": s["name"][:100]} for s in rows[:10]
                if s.get("isActive") is True and re.fullmatch(r"[A-Z0-9]{1,10}", s["code"])
                and isinstance(s["name"], str)]

    def leg(self, j, rows, first):
        kind = "arrival" if first else "departure"
        number = j["first" if first else "second"].strip().upper()
        scheduled = instant(j[kind])
        matches = [row for row in rows if row["train"]["number"].upper() == number
                   and row["stop"].get(kind) == scheduled.strftime("%H:%M")]
        required(len(matches) == 1)
        stop, live = matches[0]["stop"], matches[0]["live"]
        if live["type"] in ("cancelled", "departed"):
            raise InvalidRun
        required(live["type"] in ("upcoming", "at-station") and stop["isHalt"] is True)
        origin = live["startDate"]
        required(datetime.strptime(origin, "%Y-%m-%d").date() + timedelta(days=stop["day"] - 1)
                 == scheduled.date())
        # A board estimate alone has no observation timestamp. Verify the same train run.
        run = self.get("/trains/" + quote(number, safe="") + "/live", date=origin, haltsOnly="true")
        required(run["trainNumber"].upper() == number and run["startDate"] == origin)
        if run["exceptions"] != [] or run["status"] == "cancelled":
            raise InvalidRun
        required(run["status"] == "running" and run["isLive"] is True)
        route = [s for s in run["route"] if s["isHalt"] is True]
        codes = [s["stationCode"] for s in route]
        a, b = (j["source"], j["via"]) if first else (j["via"], j["dest"])
        required(codes.count(a) == codes.count(b) == 1 and codes.index(a) < codes.index(b))
        halt = route[codes.index(j["via"])]
        required(halt["sequence"] == stop["sequence"])
        required(timestamp(halt["scheduled" + kind.title()]) == scheduled)
        if not first and (halt.get("actualDeparture") or halt.get("status") == "departed"):
            raise InvalidRun
        estimate = timestamp(halt.get("actual" + kind.title()) or live["expected" + kind.title() + "Time"])
        seconds = (estimate - scheduled).total_seconds()
        required(0 <= seconds <= 2880 * 60)
        # Round against making an optimistic transfer promise.
        minutes = math.ceil(seconds / 60) if first else int(seconds // 60)
        return minutes, int(timestamp(run["lastUpdatedAt"]).timestamp() * 1000)

    def observe(self, j):
        for number in (j["first"], j["second"]):
            required(re.fullmatch(r"[a-zA-Z0-9 _/-]{1,20}", number))
        board = self.get("/stations/" + j["via"] + "/live", hours=8)
        required(board["station"]["code"] == j["via"])
        delay, one = self.leg(j, board["trains"], True)
        onward, two = self.leg(j, board["trains"], False)
        return dict(delay=delay, onward=onward, stamp=min(one, two), stamps=[one, two])

    def timetable(self, j):
        day = j["departure"][:10]
        data = self.get("/trains/between/" + j["via"] + "/" + j["dest"], date=day)
        result = []
        for row in data["trains"][:200]:
            a, b, train = row["from"], row["to"], row["train"]
            if (a["code"], b["code"]) != (j["via"], j["dest"]) or a["sequence"] >= b["sequence"]:
                continue
            if train["number"].upper() == j["second"].strip().upper():
                continue
            dep = instant(day + "T" + a["departure"])
            arr = instant(day + "T" + b["arrival"]) + timedelta(days=b["day"] - a["day"])
            if dep < arr <= dep + timedelta(days=7):
                result.append(dict(name=(train["number"] + " · " + train["name"])[:90],
                                   departure=dep.isoformat(), arrival=arr.isoformat()))
        return result
