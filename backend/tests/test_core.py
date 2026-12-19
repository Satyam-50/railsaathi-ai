import json
import time
import unittest
from unittest.mock import patch
from backend.risk_engine.core import calculate, classify, freshness
from backend.handlers.api import handler
from backend.services.monitor import transition
from backend.providers.feeds import latest, weather, cache

BASE = dict(source="TATA",via="HWH",dest="NJP",first="D101",second="D202",
            mode="Simulation",arrival="2026-12-17T17:00",departure="2026-12-17T19:45",
            delay=0,onward=0,walk=25,bags=False,kids=False,pace="Standard",age=0)


def calc(**changes):
    return calculate(dict(BASE,**changes))


def call(path,body=None):
    return handler(dict(path="/api"+path,httpMethod="GET" if body is None else "POST",body=json.dumps(body)))


class Cases(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(calc()["risk"],"Comfortable")

    def test_delay(self):
        self.assertEqual(calc(delay=150)["margin"],-15)

    def test_onward(self):
        self.assertEqual(calc(delay=150,onward=45)["margin"],30)

    def test_missed(self):
        self.assertEqual(len(calc(delay=180)["options"]),3)

    @patch.dict("os.environ",{},clear=True)
    def test_unavailable(self):
        cache.clear()
        self.assertEqual(call("/risk/calculate",dict(BASE,mode="Live"))["statusCode"],503)
        self.assertEqual(call("/risk/calculate",dict(BASE,mode="Manual"))["statusCode"],200)

    def test_stale(self):
        for age in (31,None):
            self.assertEqual(calc(age=age)["risk"],"Uncertain")
        self.assertEqual([freshness(a) for a in (4,5,15,30)],["Fresh","Reduced","Unreliable","Unreliable"])

    def test_wheelchair(self):
        self.assertEqual(calc(pace="Wheelchair")["needed"],50)

    def test_luggage(self):
        self.assertEqual(calc(bags=True)["needed"],35)

    def test_overnight(self):
        self.assertEqual(calc(arrival="2026-12-17T23:55",departure="2026-12-18T00:30")["margin"],5)

    def test_duplicates(self):
        item = dict(history=[],sent={})
        transition(item,calc(),1)
        self.assertFalse(transition(item,calc(),2))
        self.assertEqual(len(item["history"]),1)

    @patch.dict("os.environ",RAIL_URL="https://example.invalid",RAIL_TOKEN="test")
    @patch("backend.providers.feeds.fetch")
    def test_late(self,fetch):
        cache.clear()
        stamp = int(time.time()*1000)-100
        fetch.return_value = dict(delay=150,onward=0,stamp=stamp)
        latest(BASE)
        fetch.return_value = dict(delay=1,onward=0,stamp=stamp-1)
        self.assertEqual(latest(BASE)["delay"],150)
        fetch.side_effect = TimeoutError()
        self.assertEqual(latest(BASE)["delay"],150)
        cache.clear()

    @patch("backend.providers.feeds.fetch",side_effect=TimeoutError)
    def test_weather(self,_):
        self.assertIn("unavailable",weather("HWH")["summary"])
        self.assertEqual(calc()["margin"],135)

    def test_none(self):
        self.assertFalse(calc(delay=400)["options"])
        self.assertFalse(calc(mode="Manual")["options"])

    def test_invalid(self):
        self.assertEqual(call("/simulate",dict(BASE,walk=-1))["statusCode"],400)

    def test_recovery(self):
        item = dict(history=[],sent={})
        transition(item,calc(delay=150),1000)
        self.assertTrue(transition(item,calc(),1001))
        item["sent"]["Comfortable"]=1001
        transition(item,calc(delay=150),1002)
        self.assertFalse(transition(item,calc(),1003))

    def test_boundaries(self):
        self.assertEqual(list(map(classify,[-1,0,4,5,19,20])),["High risk","Critical","Critical","Tight","Tight","Comfortable"])

    def test_history_withholds_stale_margin_and_records_recovery(self):
        item = dict(history=[], sent={})
        transition(item, calc(delay=150), 1000)
        self.assertTrue(transition(item, calc(delay=150, age=35), 1001))
        self.assertIsNone(item["history"][-1]["margin"])
        self.assertFalse(transition(item, calc(age=None), 1002))
        self.assertTrue(transition(item, calc(delay=150), 1003))
        self.assertEqual([row["margin"] for row in item["history"]], [-15, None, -15])

    def test_assistant(self):
        self.assertIn("50 min",call("/assistant/explain",dict(trip=BASE,q="Wheelchair transfer?"))["body"])

    def test_store(self):
        import tempfile
        import sqlite3
        with tempfile.TemporaryDirectory() as d, patch.dict("os.environ",{},clear=True), patch("backend.services.store.db") as db:
            c=sqlite3.connect(":memory:")
            c.execute("CREATE TABLE trips(id TEXT PRIMARY KEY,body TEXT,expires INTEGER)")
            db.return_value=c
            key=json.loads(call("/journeys",BASE)["body"])["id"]
            for path in ("","/alternatives","/history"):
                self.assertEqual(call("/journeys/"+key+path)["statusCode"],200)
            self.assertEqual(call("/alerts/subscribe",{"id":key})["statusCode"],403)
            c.close()
