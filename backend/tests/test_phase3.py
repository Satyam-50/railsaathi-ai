"""Offline contract examples. No provider credentials or external requests."""
import json
import os
import time
import unittest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from backend.handlers.api import handler
from backend.providers import feeds
from backend.providers.railway import RailRadar, InvalidRun
from backend.risk_engine.core import calculate
from backend.services.monitor import process
from backend.tests.test_core import BASE, call


class Railway(unittest.TestCase):
    def setUp(self):
        feeds.cache.clear()
        self.addCleanup(feeds.cache.clear)
        self.trip = dict(BASE, mode="Live", first="12301", second="12302")
        self.board = {"station": {"code": "HWH"}, "trains": []}
        self.runs = {}
        for idx, (number, event, adjacent) in enumerate([("12301", "arrival", "TATA"), ("12302", "departure", "NJP")]):
            stamp = self.trip[event]
            start = "2026-12-16" if idx == 0 else "2026-12-17"
            stop = {"sequence": 5, "day": 2-idx, "isHalt": True, event: stamp[-5:]}
            live = {"startDate": start, "type": "upcoming",
                    "expected"+event.title()+"Time": ("2026-12-17T19:30" if not idx else stamp) + ":00+05:30"}
            self.board["trains"].append({"train": {"number": number}, "stop": stop, "live": live})
            via = {"isHalt": True, "stationCode": "HWH", "sequence": 5,
                   "scheduled"+event.title(): stamp+":00+05:30"}
            other = {"isHalt": True, "stationCode": adjacent}
            self.runs[number] = {"trainNumber": number, "startDate": start, "exceptions": [],
                                 "status": "running", "isLive": True, "route": [via, other] if idx else [other, via],
                                 "lastUpdatedAt": f"2026-12-17T18:0{idx}:00+05:30"}
        self.adapter = RailRadar(self.request)

    def request(self, url, params):
        if "/lookup/" in url:
            data = [dict(name="Howrah", code="HWH", isActive=True), dict(isActive=False)]
        elif "/stations/" in url:
            data = self.board
        elif "/between/" in url:
            data = {"trains": [{"train": {"number": "99999", "name": "Test"},
                                "from": {"code": "HWH", "departure": "20:30", "sequence": 3, "day": 1},
                                "to": {"code": "NJP", "arrival": "06:15", "sequence": 8, "day": 2}}]}
        else:
            data = self.runs[url.split("/")[-2]]
            self.assertEqual(params["date"], data["startDate"])
        return {"success": True, "data": data}

    def test_run_date_delays_and_overnight_options(self):
        result = self.adapter.observe(self.trip)
        self.assertEqual(result["stamp"], min(result["stamps"]))
        self.assertEqual((result["delay"], result["onward"]), (150, 0))
        with patch("backend.providers.feeds.provider", return_value=self.adapter), \
                patch("backend.providers.feeds.time.time", return_value=result["stamp"]/1000 + 90):
            body = json.loads(call("/risk/calculate", self.trip)["body"])
            self.assertEqual(body["provider"], "RailRadar")
            self.assertEqual(body["margin"], -15)
            self.assertEqual(body["options"][0]["margin"], 30)
            self.assertTrue(body["options"][0]["arrival"].startswith("2026-12-18"))
            self.assertTrue(body["cutoff"].startswith("2026-12-17T19:15"))
            self.assertEqual(self.adapter.search("How", "en"), [{"code":"HWH", "name":"Howrah"}])
        self.assertFalse(calculate(dict(self.trip, age=31), self.adapter.timetable(self.trip))["options"])

    def test_reject_timetable_fallback_and_round_arrival_up(self):
        self.runs["12301"]["isLive"] = False
        with self.assertRaises(ValueError):
            self.adapter.observe(self.trip)
        self.runs["12301"]["isLive"] = True
        self.board["trains"][0]["live"]["expectedArrivalTime"] = self.trip["arrival"] + ":00.500+05:30"
        self.assertEqual(self.adapter.observe(self.trip)["delay"], 1)

    def test_early_observations_round_conservatively(self):
        self.board["trains"][0]["live"]["expectedArrivalTime"] = "2026-12-17T16:56:10+05:30"
        self.board["trains"][1]["live"]["expectedDepartureTime"] = "2026-12-17T19:43:50+05:30"
        with patch.object(feeds, "provider", return_value=self.adapter), \
                patch.object(feeds.time, "time", return_value=self.adapter.observe(self.trip)["stamp"]/1000 + 90):
            reply = json.loads(call("/risk/calculate", self.trip)["body"])
            self.assertEqual((reply["latest"]["delay"], reply["latest"]["onward"]), (-3, -2))
            self.assertEqual(reply["margin"], 136)
        self.assertEqual(call("/simulate", dict(BASE, delay=-1))["statusCode"], 400)

    def test_missing_leg_has_actionable_error_and_no_margin(self):
        with patch.object(feeds, "provider", return_value=self.adapter):
            for i, reason in enumerate(("inbound", "onward")):
                live = self.board["trains"][i]["live"]
                live["type"] = "not-started"
                response = call("/risk/calculate", self.trip)
                body = json.loads(response["body"])
                self.assertEqual((response["statusCode"], body["reason"]), (503, reason))
                self.assertNotIn("margin", body)
                live["type"] = "upcoming"

    def test_accept_predicted_departure_and_reject_departed_status(self):
        via = next(s for s in self.runs["12302"]["route"] if s["stationCode"] == "HWH")
        stamp = datetime.fromisoformat(self.trip["departure"] + ":00+05:30")
        via.update(status="upcoming", actualDeparture=(stamp + timedelta(minutes=12)).isoformat(),
                   provenance="predicted")
        self.assertEqual(self.adapter.observe(self.trip)["onward"], 12)
        via["status"] = "departed"
        with self.assertRaises(InvalidRun):
            self.adapter.observe(self.trip)

    def test_reject_ambiguous_cancelled_and_schedule_only(self):
        self.runs["12301"]["exceptions"] = ["CANCELLED"]
        with self.assertRaises(InvalidRun):
            self.adapter.observe(self.trip)
        self.runs["12301"]["exceptions"] = []
        self.runs["12302"]["route"].reverse()
        with self.assertRaises(ValueError):
            self.adapter.observe(self.trip)
        self.runs["12302"]["route"].reverse()
        self.board["trains"][0]["live"]["type"] = "scheduled"
        with self.assertRaises(ValueError):
            self.adapter.observe(self.trip)
        self.board["trains"][0]["live"]["type"] = "upcoming"
        self.board["trains"][0]["stop"]["day"] = 1
        with self.assertRaises(ValueError):
            self.adapter.observe(self.trip)

    @patch.dict(os.environ, RAIL_PROVIDER="gateway", RAIL_URL="https://example.invalid", RAIL_TOKEN="test")
    @patch("backend.providers.feeds.fetch")
    def test_backoff_cache_and_expiry(self, fetch):
        now = int(time.time() * 1000)
        row = dict(delay=30, onward=1, stamp=now-60000)
        fetch.side_effect = [TimeoutError(), row, dict(row, stamp=now-70000, delay=99),
                             HTTPError("https://example.invalid", 401, "denied", {}, None)]
        with patch("backend.providers.feeds.time.monotonic", return_value=10) as timer:
            self.assertFalse(feeds.latest(self.trip)["cached"])
            self.assertTrue(feeds.latest(self.trip)["cached"])
            self.assertEqual(fetch.call_count, 2)
            timer.return_value = 41
            self.assertEqual(feeds.latest(self.trip)["delay"], 30)
            with patch("backend.providers.feeds.time.time", return_value=now/1000+1861):
                self.assertEqual(calculate(feeds.latest(self.trip))["risk"], "Uncertain")
            self.assertEqual(fetch.call_count, 4)

    def test_isolation_and_strict_validation(self):
        for invalid in (dict(cached=2), dict(fog="yes"), dict(first="A\n"), dict(via="../HWH")):
            self.assertEqual(call("/simulate", dict(BASE, **invalid))["statusCode"], 400)
        with patch("backend.providers.feeds.provider") as provider:
            self.assertEqual(call("/risk/calculate", dict(BASE, mode="Manual"))["statusCode"], 200)
            self.assertEqual(call("/simulate", BASE)["statusCode"], 200)
            provider.assert_not_called()
        for raw, media in [("{}", "text/plain"), ("文"*6000, "application/json")]:
            self.assertEqual(handler({"path": "/api/simulate", "httpMethod": "POST",
                                      "body": raw, "headers": {"Content-Type":media}})["statusCode"], 400)

    def test_conditional_claim_before_notification(self):
        previous = json.dumps(dict(id="test", trip=self.trip, subscribed=True, sent={},
                                   expires=int(time.time())+200, history=[{"risk":"Comfortable"}]))
        sns = Mock()
        with patch("backend.services.monitor.latest", return_value=dict(self.trip, delay=150)), \
                patch("backend.services.monitor.save", side_effect=[True, False]) as save, \
                patch.dict(os.environ, TOPIC="offline"):
            for _ in range(2):
                process({"body": previous}, sns)
        sns.publish.assert_called_once()
        self.assertEqual(save.call_args.kwargs["previous"], previous)
        self.assertIn("High risk", save.call_args.args[0]["sent"])

    @patch("backend.providers.feeds.provider")
    def test_independent_leg_updates(self, provider):
        now = int(time.time()*1000)
        service = provider.return_value
        service.name = "RailRadar"
        service.observe.side_effect = [
            dict(stamp=now-max(a, b), stamps=[now-a, now-b], delay=d, onward=o)
            for a, b, d, o in [(30,20,10,0), (30,10,10,8), (15,14,25,6), (30,9,80,12)]
        ]
        with patch("backend.providers.feeds.time.monotonic") as clock:
            for tick, expected in enumerate([(10,0), (10,8), (10,8), (10,8)]):
                clock.return_value = tick * 31
                row = feeds.latest(self.trip)
                self.assertEqual((row["delay"], row["onward"]), expected)

    @patch("backend.providers.feeds.provider", side_effect=ConnectionError)
    def test_do_not_revive_invalid_stored_trip(self, _provider):
        invalid = dict(self.trip, age=None, stamp=int(time.time()*1000)-10)
        with self.assertRaises(ConnectionError):
            feeds.latest(self.trip, invalid)

    @patch.dict(os.environ, TABLE="offline")
    @patch("backend.services.store.table")
    def test_rejected_cloud_claim(self, table):
        from backend.services.store import save
        db = table.return_value
        db.meta.client.exceptions.ConditionalCheckFailedException = ValueError
        db.put_item.side_effect = ValueError()
        self.assertFalse(save(dict(id="test", expires=int(time.time())+60), previous="old"))
        args = db.put_item.call_args.kwargs
        self.assertEqual(args["ExpressionAttributeValues"][":prior"], "old")
        self.assertIn("#expiry > :now", args["ConditionExpression"])
