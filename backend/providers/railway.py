"""Railway provider boundary. Each adapter returns an observed two-leg update."""
from datetime import datetime, timedelta
import math
import re
from urllib.parse import quote

from backend.models.catalog import IST, instant


class InvalidRun(ValueError):
    """An explicit exception invalidates even the last known verdict."""


class MissingObservation(ValueError):
    """The specific run has no usable live estimate on the station board."""


class LiveGap(ConnectionError):
    """A safe diagnostic code for the browser, independent of upstream text."""
    def __init__(self, code):
        self.code = code
        super().__init__(code)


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

    def trains(self, query, lang):
        rows = self.get("/lookup/search/trains", q=query, lang=lang, limit=10)
        return [dict(number=r["number"], name=r["name"][:120], source=r["source"], dest=r["dest"])
                for r in rows[:10] if re.fullmatch("[0-9A-Z]{3,10}", r["number"])]

    def schedule(self, number):
        required(re.fullmatch("[0-9A-Z]{3,10}", number))
        data = self.get("/trains/" + number, haltsOnly="true")
        train = data["train"]
        required(train["number"] == number and train["runDays"])
        week = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
        days = {week.index(day) + 1 for day in train["runDays"]}
        stops = {}
        sequence = 0
        for s in data["route"]:
            if not s["isHalt"]:
                continue
            station = s["station"]
            code = station["code"]
            required(s["sequence"] > sequence and re.fullmatch("[A-Z0-9]{1,10}", code))
            sequence = s["sequence"]
            # Repeated stations are ambiguous without a ticket stop index.
            required(code not in stops)
            stop = dict(name=station["name"][:100])
            lat, lon = station.get("lat"), station.get("lng")
            if (type(lat) in (int, float) and 6 <= lat <= 38 and
                    type(lon) in (int, float) and 67 <= lon <= 98):
                stop["coords"] = (lat, lon)
            for kind in ("arrival", "departure"):
                if s.get(kind):
                    day = s[kind+"Day"]
                    required(type(day) is int and 1 <= day <= 10)
                    instant("2000-01-01T" + s[kind])
                    stop[kind] = (s[kind], day)
            stops[code] = stop
        required(len(stops) >= 2)
        return dict(number=number, name=train["name"][:120], days=days, stops=stops)

    def status(self, number, origin):
        """Only surface documented facts for the requested run, never a scheduled ETA."""
        required(re.fullmatch("[0-9]{3,10}", number))
        params = {"haltsOnly": "true"}
        if origin:
            params["date"] = origin
        run = self.get("/trains/" + number + "/live", **params)
        required(run["trainNumber"] == number and isinstance(run["startDate"], str))
        day = datetime.strptime(run["startDate"], "%Y-%m-%d").date().isoformat()
        required(day == run["startDate"] and (not origin or origin == day))
        result = dict(provider=self.name, number=number, origin=day, state="unobserved")
        if run.get("exceptions") or run.get("status") == "cancelled":
            return dict(result, state="exception")
        if run.get("isLive") is not True or run.get("status") != "running":
            return result
        required(run.get("exceptions") == [])
        stamp = timestamp(run["lastUpdatedAt"])
        required(stamp.date().isoformat() >= day and stamp <= datetime.now(IST))
        result.update(stamp=stamp.isoformat(), state="running")
        delay = run.get("delayMinutes")
        if type(delay) is int and -1440 <= delay <= 2880:
            result["delay"] = delay
        for field in ("currentLocation", "nextHalt"):
            entry = run.get(field) or {}
            code = entry.get("stationCode")
            if isinstance(code, str) and re.fullmatch("[A-Z0-9]{1,10}", code):
                result[field] = code
        return result

    def leg(self, j, rows, first):
        kind = "arrival" if first else "departure"
        number = j["first" if first else "second"].strip().upper()
        scheduled = instant(j[kind])
        matches = [row for row in rows if row["train"]["number"].upper() == number
                   and row["stop"].get(kind) == scheduled.strftime("%H:%M")]
        if not matches:
            raise MissingObservation
        required(len(matches) == 1)
        stop, live = matches[0]["stop"], matches[0]["live"]
        if live["type"] in ("cancelled", "departed"):
            raise InvalidRun
        if live["type"] in ("not-started", "scheduled"):
            raise MissingObservation
        required(live["type"] in ("upcoming", "at-station") and stop["isHalt"] is True)
        origin = live["startDate"]
        required(datetime.strptime(origin, "%Y-%m-%d").date() + timedelta(days=stop["day"] - 1)
                 == scheduled.date())
        # A board estimate alone has no observation timestamp. Verify the same train run.
        run = self.get("/trains/" + quote(number, safe="") + "/live", date=origin, haltsOnly="true")
        required(run["trainNumber"].upper() == number and run["startDate"] == origin)
        if run["exceptions"] != [] or run["status"] == "cancelled":
            raise InvalidRun
        if run["status"] != "running" or run["isLive"] is not True:
            raise MissingObservation
        route = [s for s in run["route"] if s["isHalt"] is True]
        codes = [s["stationCode"] for s in route]
        a, b = (j["source"], j["via"]) if first else (j["via"], j["dest"])
        required(codes.count(a) == codes.count(b) == 1 and codes.index(a) < codes.index(b))
        halt = route[codes.index(j["via"])]
        required(halt["sequence"] == stop["sequence"])
        required(timestamp(halt["scheduled" + kind.title()]) == scheduled)
        # A predicted actualDeparture can describe a future halt. Only a departed status is final.
        if not first and halt.get("status") == "departed":
            raise InvalidRun
        reported = halt.get("actual" + kind.title()) or live.get("expected" + kind.title() + "Time")
        if not reported or not run.get("lastUpdatedAt"):
            raise MissingObservation
        estimate = timestamp(reported)
        seconds = (estimate - scheduled).total_seconds()
        required(-1440 * 60 <= seconds <= 2880 * 60)
        # Round against making an optimistic transfer promise.
        minutes = math.ceil(seconds / 60) if first else int(seconds // 60)
        return minutes, int(timestamp(run["lastUpdatedAt"]).timestamp() * 1000)

    def observe(self, j):
        for number in (j["first"], j["second"]):
            required(re.fullmatch(r"[a-zA-Z0-9 _/-]{1,20}", number))
        board = self.get("/stations/" + j["via"] + "/live", hours=8)
        required(board["station"]["code"] == j["via"])
        try:
            delay, one = self.leg(j, board["trains"], True)
        except MissingObservation:
            raise MissingObservation("inbound") from None
        try:
            onward, two = self.leg(j, board["trains"], False)
        except MissingObservation:
            raise MissingObservation("onward") from None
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
