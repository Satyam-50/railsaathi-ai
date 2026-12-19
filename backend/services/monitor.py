import json
import os
import time
from backend.providers.feeds import latest
from backend.risk_engine.core import calculate
from backend.services.store import save, table


def transition(item, r, now):
    status = r["risk"]
    history = item["history"]
    if history and history[-1]["risk"] == status:
        return False
    history.append(dict(time=now, risk=status, margin=None if status == "Uncertain" else r["margin"]))
    item["history"] = history[-50:]
    return len(history)>1 and now-item["sent"].get(status,0)>=600


def process(row, sns):
    item = json.loads(row["body"])
    now = int(time.time())
    if item["expires"] <= now or not item.get("subscribed") or item["trip"]["mode"] != "Live":
        return
    trip = item["trip"]
    try:
        item["trip"] = latest(trip, trip)
    except ConnectionError:
        # An explicit cancellation or rejected run cannot be treated as on time.
        item["trip"] = dict(trip, age=None, cached=True)
    result = calculate(item["trip"])
    notify = transition(item, result, now)
    if notify:
        item["sent"][result["risk"]] = now
    # Claim the transition atomically before publishing. A stale scan can never resend it.
    if not save(item, previous=row["body"]):
        return
    if notify:
        detail = ("Update unavailable. Recheck with the station." if result["risk"] == "Uncertain"
                  else f"Margin {result['margin']} min. Verify with the railway.")
        sns.publish(TopicArn=os.environ["TOPIC"], Subject="RailSaathi | " + result["risk"],
                    Message=f"{trip['via']} · {result['risk']}. {detail}")
    print(json.dumps({"risk": result["risk"], "quality": result["quality"]}))


def monitor(event, context):
    import boto3
    db, sns = table(), boto3.client("sns")
    page = {}
    failures = 0
    while True:
        batch = db.scan(Limit=20, **page)
        for row in batch["Items"]:
            if context and context.get_remaining_time_in_millis() < 12000:
                raise RuntimeError("Monitor capacity reached. Reduce active registrations.")
            try:
                process(row, sns)
            except Exception:
                failures += 1
        if "LastEvaluatedKey" not in batch:
            break
        page = {"ExclusiveStartKey": batch["LastEvaluatedKey"]}
    if failures:
        raise RuntimeError(f"Monitor could not process {failures} records")
