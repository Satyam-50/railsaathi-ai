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
    history.append(dict(time=now,risk=status,margin=r["margin"]))
    item["history"] = history[-50:]
    return len(history)>1 and now-item["sent"].get(status,0)>=600


def monitor(event, context):
    import boto3
    page = {}
    while True:
        batch = table().scan(**page)
        for row in batch["Items"]:
            item = json.loads(row["body"])
            now = int(time.time())
            if item["expires"] <= now or not item.get("subscribed"):
                continue
            j = item["trip"]
            item["trip"] = latest(j,j)
            r = calculate(item["trip"])
            if transition(item,r,now):
                boto3.client("sns").publish(TopicArn=os.environ["TOPIC"],
                    Subject="RailSaathi | "+r["risk"],
                    Message=f"{j['via']} · {r['risk']}. Last margin {r['margin']} min. Verify railway updates.")
                item["sent"][r["risk"]] = now
            save(item)
            print(json.dumps({"risk":r["risk"], "quality":r["quality"]}))
        if "LastEvaluatedKey" not in batch:
            break
        page = {"ExclusiveStartKey":batch["LastEvaluatedKey"]}
