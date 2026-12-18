from datetime import timedelta
from random import Random
from backend.models.catalog import instant, validate, TRAINS


def classify(m):
    for threshold, label in [(20, "Comfortable"), (5, "Tight"), (0, "Critical")]:
        if m >= threshold:
            return label
    return "High risk"


def freshness(age):
    if age is None:
        return "Missing"
    return ("Fresh" if age < 5 else "Reduced" if age < 15 else
            "Unreliable" if age <= 30 else "Stale")


def alternatives(j, ready, services=()):
    options = []
    if j["mode"] == "Simulation":
        for start, end, name, dep, arr in TRAINS:
            if (start, end) != (j["via"], j["dest"]):
                continue
            day = j["departure"][:11]
            d, a = instant(day + dep), instant(day + arr)
            if a < d:
                a += timedelta(days=1)
            if d >= ready and d > instant(j["departure"]) + timedelta(minutes=j["onward"]):
                options.append(dict(name=name, departure=d.isoformat(), arrival=a.isoformat(),
                                    margin=int((d-ready).total_seconds()/60)))
    if j["mode"] != "Simulation":
        from datetime import datetime
        onward = instant(j["departure"]) + timedelta(minutes=j["onward"])
        for service in services:
            dep = datetime.fromisoformat(service["departure"])
            if dep >= ready and dep > onward:
                options.append(dict(service, margin=int((dep - ready).total_seconds() / 60)))
    unique = {(o["name"], o["departure"]): o for o in options}
    return sorted(unique.values(), key=lambda x: (x["departure"], x["arrival"], x["name"]))[:5]


def calculate(j, services=()):
    validate(j)
    arrival = instant(j["arrival"]) + timedelta(minutes=j["delay"])
    departure = instant(j["departure"]) + timedelta(minutes=j["onward"])
    available = int((departure-arrival).total_seconds()/60)
    extra = {"Standard": 0, "Senior": 10, "Wheelchair": 20}[j["pace"]]
    needed = j["walk"] + extra + 5 * (1 + j["bags"] + j["kids"])
    margin = available - needed
    scheduled = j["mode"] == "Timetable"
    quality = "Timetable" if scheduled else freshness(j["age"])
    uncertain = quality in ("Missing", "Stale")
    rng = Random(42)
    spread = {"Fresh": 5, "Reduced": 10, "Unreliable": 20}.get(quality)
    catches = None if uncertain or scheduled else sum(
        margin + rng.gauss(0, spread) >= max(1 - j["walk"], rng.uniform(-3, 6)) for _ in range(5000))
    cutoff = departure - timedelta(minutes=needed)
    return dict(cutoff=cutoff.isoformat(), assistance=extra, spread=spread,
                arrival=arrival.isoformat(), departure=departure.isoformat(),
                available=available, needed=needed, margin=margin, quality=quality,
                risk="Uncertain" if uncertain else classify(margin), catches=catches,
                options=[] if uncertain else alternatives(j, arrival + timedelta(minutes=needed), services))
