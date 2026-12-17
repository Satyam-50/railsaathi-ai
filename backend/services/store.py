import json
import os
import sqlite3
import time


def table():
    import boto3
    return boto3.resource("dynamodb").Table(os.environ["TABLE"])


def db():
    conn = sqlite3.connect(".trips.sqlite")
    conn.execute("CREATE TABLE IF NOT EXISTS trips (id TEXT PRIMARY KEY, body TEXT, expires INTEGER)")
    conn.execute("DELETE FROM trips WHERE expires < ?", (int(time.time()),))
    conn.commit()
    return conn


def save(item):
    body = json.dumps(item)
    if os.getenv("TABLE"):
        table().put_item(Item=dict(id=item["id"], body=body, expires=item["expires"]))
    else:
        with db() as conn:
            conn.execute("INSERT OR REPLACE INTO trips VALUES(?,?,?)",(item["id"],body,item["expires"]))


def get(key):
    if os.getenv("TABLE"):
        row = table().get_item(Key={"id":key},ConsistentRead=True).get("Item")
        raw = row and row["body"]
    else:
        with db() as conn:
            row = conn.execute("SELECT body FROM trips WHERE id=?",(key,)).fetchone()
            raw = row and row[0]
    if raw:
        item = json.loads(raw)
        if item["expires"] > time.time():
            return item
    raise LookupError
