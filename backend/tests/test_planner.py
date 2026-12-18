"""Published timetable tests plus isolated, synthetic provider contracts."""
import json
import os
import io
import time
import unittest
from unittest.mock import patch
from backend.providers import feeds
from backend.providers.railway import RailRadar
from backend.services import planner
from backend.tests.test_core import BASE, call


QUERY = dict(catalog="tag", boardDate="2026-12-19", source="BBS", dest="PNBE")
TRIP = dict(BASE, **QUERY, via="HWH", first="12074", second="12023", arrival="2026-12-19T12:40",
            departure="2026-12-19T14:05", mode="Timetable", age=None)


class Published(unittest.TestCase):
    def risk(self, **changes):
        result = call("/risk/calculate", dict(TRIP, **changes))
        self.assertEqual(result["statusCode"], 200)
        return json.loads(result["body"])

    def test_day_calendar_and_pair(self):
        rows = planner.connections(QUERY)
        self.assertEqual([x["second"] for x in rows], ["12023", "13005", "12331"])
        self.assertEqual(rows[0]["available"], 85)
        self.assertEqual(rows[1]["end"], "2026-12-20T03:33")
        sunday = planner.connections(dict(QUERY, boardDate="2026-12-20", second="12023"))
        self.assertEqual(sunday[0]["departure"], "2026-12-21T14:05")
        self.assertEqual(planner.connections(dict(QUERY, first="12073")), [])

    def test_overnight_and_shared_interchanges(self):
        query = dict(QUERY, boardDate="2026-12-21", source="TATA", dest="LKO", first="18103", second="13005")
        results = planner.connections(query)
        self.assertEqual({r["via"] for r in results}, {"DDU", "BSB"})
        self.assertEqual({r["end"] for r in results}, {"2026-12-22T15:20"})
        self.assertEqual(planner.connections(dict(query, boardDate="2026-12-22")), [])

    def test_no_manufactured_observation(self):
        risk = self.risk()
        self.assertEqual((risk["quality"], risk["margin"], risk["catches"]), ("Timetable", 55, None))
        self.assertEqual(risk["options"][0]["arrival"], "2026-12-20T03:33:00+05:30")
        for change in (dict(delay=1), dict(age=0), dict(via="BSB"), dict(boardDate="2027-01-01"),
                       dict(first="D101"), dict(arrival="2026-12-19T12:41")):
            self.assertEqual(call("/risk/calculate", dict(TRIP, **change))["statusCode"], 400)

    def test_manual_missed_stale_and_mobility(self):
        high = self.risk(mode="Manual", delay=70, age=0)
        self.assertEqual((high["risk"], high["margin"]), ("High risk", -15))
        self.assertTrue(high["options"][0]["name"].startswith("13005"))
        self.assertEqual(self.risk(pace="Wheelchair", bags=True, kids=True)["needed"], 60)
        self.assertEqual(self.risk(pace="Senior")["needed"], 40)
        missed = self.risk(mode="Manual", delay=400, age=0)
        self.assertTrue(missed["options"][0]["name"].startswith("12331"))
        stale = self.risk(mode="Manual", age=31)
        self.assertEqual((stale["risk"], stale["options"]), ("Uncertain", []))

    def test_assistant_cutoff_and_alternative(self):
        for question, word in [("Time remaining?", "13:35"), ("Next train?", "13005")]:
            for hi in [True, False]:
                result = call("/assistant/explain", dict(trip=TRIP, q=question, hi=hi))
                self.assertIn(word, json.loads(result["body"])["answer"])


class Launcher(unittest.TestCase):
    @patch("start_local.sys.stdin.isatty", return_value=True)
    @patch("start_local.getpass.getpass", return_value="fixture")
    @patch("backend.services.planner.search")
    def test_private_login_probe(self, search, prompt, terminal):
        import start_local
        search.return_value = [dict(number="12074")]
        with patch.dict(os.environ, {}, clear=True), patch("sys.stdout", new_callable=io.StringIO) as stdout:
            start_local.connect_railradar()
            self.assertEqual(os.environ["RAIL_PROVIDER"], "railradar")
            self.assertNotIn("fixture", stdout.getvalue())
            self.assertNotIn("RAILRADAR_API_KEY", os.environ)
            self.assertTrue(feeds.railradar_configured())
            self.assertTrue(json.loads(call("/health")["body"])["railConfigured"])
            self.assertNotIn("fixture", call("/planner")["body"])
            search.side_effect = ConnectionError
            with self.assertRaises(SystemExit):
                start_local.connect_railradar()
            self.assertNotIn("RAILRADAR_API_KEY", os.environ)

    @patch("start_local.sys.stdin.isatty", return_value=False)
    @patch("start_local.getpass.getpass")
    def test_never_read_piped_credentials(self, prompt, terminal):
        import start_local
        with self.assertRaises(SystemExit):
            start_local.connect_railradar()
        prompt.assert_not_called()


class Contract(unittest.TestCase):
    def setUp(self):
        feeds.cache.clear()
        self.addCleanup(feeds.cache.clear)

    def test_limit(self):
        limit = feeds.Quota()
        with patch("backend.providers.feeds.time.monotonic", return_value=100) as now:
            for _ in range(30):
                limit.take()
            with self.assertRaises(ConnectionError):
                limit.take()
            now.return_value = 160
            limit.take()
            limit.update({"X-RateLimit-Remaining-Month":"0"})
            with self.assertRaises(ConnectionError):
                limit.take()

    @patch("backend.providers.feeds.provider")
    def test_train_lookup_schedule_cache_and_day_offset(self, provider):
        calls = []

        def request(url, params):
            calls.append(url)
            if "/lookup" in url:
                return dict(success=True, data=[dict(number="00001", name="Fixture", source="AAA", dest="BBB")])
            first = url.endswith("00001")
            train = dict(number=url.split("/")[-1], name="Fixture", runDays=["sat"] if first else ["sun"])
            a, b = ("AAA","BBB") if first else ("BBB","CCC")
            route = [dict(sequence=1, isHalt=True, station=dict(code=a, name=a),
                          departure="23:35" if first else "01:00", departureDay=1),
                     dict(sequence=2, isHalt=True, station=dict(code=b, name=b),
                          arrival="00:05" if first else "02:00", arrivalDay=2 if first else 1)]
            return dict(success=True, data=dict(train=train, route=route))

        provider.return_value = RailRadar(request)
        self.assertEqual(planner.search("00001", "en")[0]["source"], "AAA")
        query = dict(QUERY, catalog="railradar", source="AAA", dest="CCC", first="00001", second="00002")
        for _ in range(2):
            row = planner.connections(query)[0]
            self.assertEqual((row["available"], row["via"]), (55, "BBB"))
        self.assertEqual(len(calls), 3)

    @patch("backend.providers.feeds.provider")
    def test_conflicting_and_missing_updates_suspend_advice(self, provider):
        stamp = int(time.time()*1000)-100
        info = dict(delay=40, onward=2, stamp=stamp)
        provider.return_value.name = "Gateway"
        provider.return_value.observe.side_effect = [info, dict(info, delay=2), TimeoutError(),
                                                       dict(info, stamp=stamp+1, delay=5)]
        trip = dict(BASE, mode="Live")
        with patch("backend.providers.feeds.time.monotonic") as clock:
            for i, expected in enumerate(["Comfortable", "Uncertain", "Uncertain", "Comfortable"]):
                clock.return_value = 31*i
                data = json.loads(call("/risk/calculate", trip)["body"])
                self.assertEqual(data["risk"], expected)
                if i == 1:
                    self.assertEqual(data["issue"], "conflict")
                    self.assertEqual(data["latest"]["delay"], 40)


class SingleTrain(unittest.TestCase):
    def setUp(self):
        from datetime import datetime, timedelta, timezone
        feeds.cache.clear()
        self.addCleanup(feeds.cache.clear)
        now = datetime.now(timezone.utc) - timedelta(seconds=2)
        self.data = dict(trainNumber="00001", startDate=now.date().isoformat(), status="running",
                         lastUpdatedAt=now.isoformat(), exceptions=[], isLive=True, delayMinutes=13,
                         currentLocation=dict(stationCode="AAA"), nextHalt=dict(stationCode="BBB"))
        self.calls = []

        def read(url, params):
            self.calls.append((url, params))
            return dict(success=True, data=self.data)

        self.adapter = RailRadar(read)

    def test_verified_run_cache_and_staleness(self):
        with patch.object(feeds, "provider", return_value=self.adapter):
            live = planner.running_status("00001")
            self.assertEqual((live["state"], live["delay"], live["nextHalt"]), ("running",13,"BBB"))
            self.assertNotIn("date", self.calls[0][1])
            self.assertEqual(live["stamp"][-6:], "+05:30")
            with patch.object(time, "time", return_value=time.time()+1900):
                old = planner.running_status("00001")
            self.assertEqual(len(self.calls), 1)
            self.assertEqual(old["state"], "stale")
            self.assertNotIn("delay", old)

    def test_rejects_wrong_run_and_schedule_only(self):
        with self.assertRaises(ValueError):
            self.adapter.status("00002", "")
        with self.assertRaises(ValueError):
            self.adapter.status("00001", "2000-01-01")
        self.data.update(isLive=False)
        self.assertEqual(self.adapter.status("00001","")["state"], "unobserved")
        self.data.update(exceptions=["test"])
        self.assertEqual(self.adapter.status("00001","")["state"], "exception")

    def test_status_route_validation_and_no_fabrication(self):
        from backend.handlers.api import handler
        event = dict(path="/api/trains/status", httpMethod="GET", queryStringParameters={"number":"../../"})
        with patch.object(feeds, "provider", return_value=self.adapter):
            self.assertEqual(handler(event)["statusCode"], 400)
            self.assertFalse(self.calls)
            event["queryStringParameters"] = {"number":"00001", "date":self.data["startDate"]}
            self.data.pop("delayMinutes")
            result = json.loads(handler(event)["body"])
            self.assertEqual(result["state"], "running")
            self.assertNotIn("delay", result)
            self.assertEqual(self.calls[-1][1]["date"], self.data["startDate"])

    def test_denied_access_diagnostics_never_echo_tokens(self):
        from urllib.error import HTTPError
        with patch.dict(os.environ, {"RAIL_PROVIDER":"railradar"}, clear=True), \
                patch.object(feeds, "_session_key", "fixture"), \
                patch.object(feeds, "fetch", side_effect=HTTPError("https://example.invalid",401,"fixture",{},None)):
            with self.assertRaises(feeds.RailAccessError) as caught:
                planner.search("00001","en")
            self.assertNotIn("fixture", str(caught.exception))
            self.assertIn("rejected", str(caught.exception))
