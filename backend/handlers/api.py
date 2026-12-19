import hmac
import json
import os
import secrets
import re
import time
from backend.models.catalog import STATIONS, TRAINS, validate
from backend.providers.feeds import latest, weather, station_search, railradar_configured
from backend.providers.config import secret
from backend.providers.railway import LiveGap
from backend.risk_engine.core import calculate
from backend.services import planner
from backend.services.assistant import explain
from backend.services.monitor import transition
from backend.services.store import get, save


def resolve(trip, details=None):
    validate(trip)
    if "catalog" in trip:
        selection = planner.validate_selection(trip)
        if details is not None:
            details["selection"] = selection
    if trip["mode"] == "Live":
        trip = latest(trip, details=details)
    if trip["mode"] == "Manual" and "stamp" in trip:
        stamp = trip["stamp"]
        if type(stamp) is not int or not 0 < stamp <= int(time.time()*1000) + 60000:
            raise ValueError
        trip = dict(trip, age=max(0, (int(time.time()*1000)-stamp)//60000))
    if ("catalog" in trip and details is not None and
            (trip["mode"] == "Timetable" or trip["age"] is not None and trip["age"] <= 30)):
        try:
            details["services"] = planner.later(trip)
        except ConnectionError:
            details["alternativesUnavailable"] = True
    return trip


def route(method, path, body, headers, query):
    if len(path) > 128 or "//" in path:
        raise ValueError
    if method == "GET":
        q = query.get("q","").casefold()
        if len(q) > 60:
            raise ValueError
        if path == "/planner":
            configured = railradar_configured()
            return dict(railradar=configured, edition=planner.BOOK["edition"], sources=planner.BOOK["sources"],
                        trains=[dict(number=s["number"], name=s["name"], stops=list(s["stops"]))
                                for s in planner.LOCAL.values()])
        if path == "/trains/status":
            return planner.running_status(query["number"], query.get("date", ""))
        if path == "/trains/search":
            return dict(source="RailRadar", trains=planner.search(q, "hi" if query.get("lang") == "hi" else "en"))
        if path == "/stations/search":
            if not 2 <= len(q.strip()) <= 40:
                raise ValueError
            return {"source": "RailRadar", "stations": station_search(q, "hi" if query.get("lang") == "hi" else "en")}
        if path == "/health":
            return {"ok":True,"railConfigured":bool(railradar_configured() or os.getenv("RAIL_PARAMETER") or (os.getenv("RAIL_PROVIDER", "gateway") == "gateway" and os.getenv("RAIL_URL") and os.getenv("RAIL_TOKEN")))}
        if path == "/stations":
            return {k:v for k,v in STATIONS.items() if q in (k+v[0]).casefold()}
        if path == "/trains":
            return {"source":"Simulation","services":[t for t in TRAINS if q in str(t).casefold()]}
        if path.startswith("/weather/"):
            return weather(path.split("/")[-1])
        if path.startswith("/journeys/"):
            parts = path.split("/")
            if len(parts) not in (3, 4) or not re.fullmatch("[A-Za-z0-9_-]{32}", parts[2]):
                raise LookupError
            item = get(parts[2])
            if len(parts)==3:
                return item
            if parts[3]=="history":
                return item["history"]
            if parts[3]=="alternatives":
                details = {}
                return calculate(resolve(item["trip"], details), details.get("services", ()))["options"]
    if method == "POST":
        if path == "/connections":
            return dict(connections=planner.connections(body))
        if path == "/assistant/explain":
            if body.get("q") not in ("Why this risk?", "Next train?", "Wheelchair transfer?", "Time remaining?"):
                raise ValueError
            details = {}
            trip = resolve(body["trip"], details)
            return explain(dict(body, trip=trip), details.get("services", ()))
        if path == "/alerts/subscribe":
            # The demo SNS destination is private to the stack owner.
            token = secret("MONITOR_TOKEN", "MONITOR_PARAMETER")
            if not token or not hmac.compare_digest(headers.get("x-railsaathi-monitor", headers.get("authorization", "")),"Bearer "+token):
                raise PermissionError
            if type(body.get("enabled", True)) is not bool or not re.fullmatch("[A-Za-z0-9_-]{32}", body["id"]):
                raise ValueError
            item = get(body["id"])
            if item["trip"]["mode"] != "Live":
                raise ValueError
            item["subscribed"] = body.get("enabled",True) is True
            save(item)
            return {"subscribed":item["subscribed"]}
        if path in ("/simulate","/risk/calculate","/journeys"):
            if path=="/simulate" and body["mode"]!="Simulation":
                raise ValueError
            details = {}
            body = resolve(body, details)
            r = calculate(body, details.get("services", ()))
            if path=="/journeys":
                now = int(time.time())
                item = dict(id=secrets.token_urlsafe(24),trip=body,history=[],sent={},expires=now+86400)
                transition(item,r,now)
                save(item)
                return item
            for key in ("selection", "issue", "alternativesUnavailable"):
                if key in details:
                    r[key] = details[key]
            if body["mode"]=="Live":
                r["latest"] = body
                r["provider"] = details["provider"]
            return r
    raise LookupError


def reject_constant(value):
    raise ValueError


def handler(event, context=None):
    status = 200
    try:
        path = event["path"].removeprefix("/api/")
        raw = event.get("body") or "{}"
        headers = {k.lower():v for k,v in (event.get("headers") or {}).items()}
        media = headers.get("content-type", "application/json").partition(";")[0].lower().strip()
        if event["httpMethod"] == "POST" and (media != "application/json" or
                                               ("requestContext" in event and "content-type" not in headers)):
            raise ValueError
        if len(raw.encode("utf8")) > 16384 or event.get("isBase64Encoded"):
            raise ValueError
        body = json.loads(raw, parse_constant=reject_constant) if event["httpMethod"] == "POST" else {}
        if not isinstance(body, dict):
            raise ValueError
        result = route(event["httpMethod"],"/"+path.lstrip("/"),body,
                       headers,
                       event.get("queryStringParameters") or {})
    except LiveGap as gap:
        status,result = 503,{"error":"Live transfer unverified.", "reason":gap.code}
    except ConnectionError:
        status,result = 503,{"error":"Railway feed unavailable. Enter the delays manually."}
    except PermissionError:
        status,result = 403,{"error":"Private monitor access required."}
    except (KeyError,ValueError,TypeError,AttributeError,OverflowError,RecursionError):
        status,result = 400,{"error":"Check stations, train IDs, walking time and dates (within 72 hours)."}
    except LookupError:
        status,result = 404,{"error":"Not found or expired."}
    except Exception:
        status,result = 500,{"error":"Service unavailable."}
    return dict(statusCode=status,headers={"Content-Type":"application/json","Cache-Control":"no-store"},
                body=json.dumps(result,allow_nan=False))
