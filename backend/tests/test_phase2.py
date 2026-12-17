import json
import math
import time
import unittest
from datetime import datetime
from unittest.mock import patch

from backend.handlers.api import handler
from backend.models.catalog import IST
from backend.providers import feeds
from backend.tests.test_core import BASE, calc, call


class Integration(unittest.TestCase):
    def test_invalid_payloads(self):
        for raw in ("NaN", "[]", '{"delay": Infinity}', "null", "bad"):
            self.assertEqual(handler(dict(path="/simulate", httpMethod="POST", body=raw))["statusCode"], 400)
        for field in [dict(first=" "), dict(walk=True), dict(age=-1), dict(extra="sensitive"),
                      dict(source="NJP"), dict(arrival="2026-12-17T7:00")]:
            self.assertEqual(call("/simulate", dict(BASE, **field))["statusCode"], 400)

    def test_manual_age_comes_from_stamp(self):
        j = dict(BASE, mode="Manual", stamp=int(time.time()*1000)-31*60000)
        self.assertEqual(json.loads(call("/risk/calculate", j)["body"])["risk"], "Uncertain")

    def test_overnight_delays_and_alternatives(self):
        r = calc(arrival="2026-12-31T23:50", departure="2027-01-01T00:15", delay=30, onward=40)
        self.assertEqual(r["available"], 35)
        self.assertEqual(r["margin"], 5)
        self.assertTrue(r["arrival"].startswith("2027-01-01T00:20"))
        self.assertEqual(calc(delay=150)["options"][0]["arrival"], "2026-12-18T06:15:00+05:30")
        self.assertFalse(calc(mode="Live")["options"])

    def test_simulation_against_normal_cdf(self):
        # Integrate P(N >= walk_noise - margin) across equally spaced walk samples.
        for age, sigma in [(0,5),(5,10),(15,20)]:
            for walk in (1,25):
                for margin in (-8,0,8):
                    delay = 165 - walk - 5 - margin
                    r = calc(delay=delay, age=age, walk=walk)
                    expected = sum(math.erfc((max(1-walk, -3+9*(i+0.5)/1000)-margin)
                                             / (math.sqrt(2)*sigma))/2 for i in range(1000))/1000
                    self.assertAlmostEqual(r["catches"]/5000, expected, delta=0.025)
                    self.assertEqual(calc(delay=delay,age=age,walk=walk)["catches"],r["catches"])
        self.assertIsNone(calc(age=31)["catches"])

    def test_insecure_provider_url(self):
        for url in ("http://example.invalid", "https://x@example.invalid", "https://example.invalid/?key=x"):
            with self.assertRaises(ValueError):
                feeds.fetch(url, {})
        self.assertIsNone(feeds.NoRedirect().redirect_request(None,None,302,"",{},"https://example.invalid"))

    @patch.dict("os.environ", RAIL_URL="https://example.invalid", RAIL_TOKEN="fixture")
    @patch("backend.providers.feeds.fetch")
    def test_future_and_conflicting_updates(self, fetch):
        feeds.cache.clear()
        now = int(time.time()*1000)
        fetch.return_value = dict(stamp=now+60000,delay=10,onward=1)
        with self.assertRaises(ConnectionError):
            feeds.latest(BASE)
        fetch.return_value = dict(stamp=now-60000,delay=40,onward=1)
        feeds.latest(BASE)
        fetch.return_value = dict(stamp=now-60000,delay=99,onward=1)
        self.assertEqual(feeds.latest(BASE)["delay"],40)
        feeds.cache.clear()


class Weather(unittest.TestCase):
    def setUp(self):
        feeds.cache.clear()
        self.addCleanup(feeds.cache.clear)
        self.now = datetime(2026,12,17,17,0,tzinfo=IST).timestamp()
        self.fixture = dict(utc_offset_seconds=19800,
            current=dict(time="2026-12-17T17:00",temperature_2m=14,relative_humidity_2m=88,
                         visibility=180,weather_code=45),
            hourly=dict(time=["2026-12-17T18:00"],temperature_2m=[13],visibility=[120]))

    @patch("backend.providers.feeds.time.time")
    @patch("backend.providers.feeds.fetch")
    def test_cache_and_stale(self, fetch, clock):
        fetch.return_value = self.fixture
        clock.return_value = self.now
        data = feeds.weather("HWH")
        self.assertEqual(data["status"], "fresh")
        self.assertIn("+05:30", data["fetched"])
        clock.return_value += 599
        self.assertEqual(feeds.weather("HWH")["status"],"cached")
        fetch.assert_called_once()
        fetch.side_effect = TimeoutError()
        clock.return_value += 1
        self.assertEqual(feeds.weather("HWH")["status"], "stale")
        self.assertEqual(feeds.weather("NJP")["status"], "unavailable")
        clock.return_value += 1201
        self.assertEqual(feeds.weather("HWH")["status"],"unavailable")

    @patch("backend.providers.feeds.fetch")
    def test_invalid_response(self, fetch):
        self.fixture["current"]["visibility"] = None
        fetch.return_value = self.fixture
        with patch("backend.providers.feeds.time.time",return_value=self.now):
            self.assertEqual(feeds.weather("HWH")["status"],"unavailable")
        self.assertNotIn("HWH",feeds.cache)
