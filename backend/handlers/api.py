import hmac
import json
import os
import secrets
import time
from backend.models.catalog import STATIONS, TRAINS, validate
from backend.providers.feeds import latest, weather
from backend.risk_engine.core import calculate
from backend.services.assistant import explain
from backend.services.monitor import transition
from backend.services.store import get, save


def resolve(trip):
    validate(trip)
    if trip["mode"] == "Live":
        return latest(trip)
    if trip["mode"] == "Manual" and "stamp" in trip:
        stamp = trip["stamp"]
        if type(stamp) is not int or not 0 < stamp <= int(time.time()*1000) + 60000:
            raise ValueError
        return dict(trip, age=max(0, (int(time.time()*1000)-stamp)//60000))
    return trip


def route(method, path, body, headers, query):
    if method == "GET":
        q = query.get("q","").casefold()
        if path == "/health":
            return {"ok":True,"railConfigured":bool(os.getenv("RAIL_URL") and os.getenv("RAIL_TOKEN"))}
        if path == "/stations":
            return {k:v for k,v in STATIONS.items() if q in (k+v[0]).casefold()}
        if path == "/trains":
            return {"source":"Simulation","services":[t for t in TRAINS if q in str(t).casefold()]}
        if path.startswith("/weather/"):
            return weather(path.split("/")[-1])
        if path.startswith("/journeys/"):
            parts = path.split("/")
            item = get(parts[2])
            if len(parts)==3:
                return item
            if parts[3]=="history":
                return item["history"]
            if parts[3]=="alternatives":
                return calculate(item["trip"])["options"]
    if method == "POST":
        if path == "/assistant/explain":
            return explain(dict(body, trip=resolve(body["trip"])))
        if path == "/alerts/subscribe":
            # The demo SNS destination is private to the stack owner.
            token = os.getenv("MONITOR_TOKEN")
            if not token or not hmac.compare_digest(headers.get("authorization",""),"Bearer "+token):
                raise PermissionError
            item = get(body["id"])
            if item["trip"]["mode"] != "Live":
                raise ValueError
            item["subscribed"] = body.get("enabled",True) is True
            save(item)
            return {"subscribed":item["subscribed"]}
        if path in ("/simulate","/risk/calculate","/journeys"):
            if path=="/simulate" and body["mode"]!="Simulation":
                raise ValueError
            body = resolve(body)
            r = calculate(body)
            if path=="/journeys":
                now = int(time.time())
                item = dict(id=secrets.token_urlsafe(24),trip=body,history=[],sent={},expires=now+86400)
                transition(item,r,now)
                save(item)
                return item
            if body["mode"]=="Live":
                r["latest"] = body
            return r
    raise LookupError


def reject_constant(value):
    raise ValueError


def handler(event, context=None):
    status = 200
    try:
        path = event["path"].removeprefix("/api/")
        raw = event.get("body") or "{}"
        if len(raw)>16384 or event.get("isBase64Encoded"):
            raise ValueError
        body = json.loads(raw, parse_constant=reject_constant) if event["httpMethod"] == "POST" else {}
        if not isinstance(body, dict):
            raise ValueError
        result = route(event["httpMethod"],"/"+path.lstrip("/"),body,
                       {k.lower():v for k,v in (event.get("headers") or {}).items()},
                       event.get("queryStringParameters") or {})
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

