import json
import unittest
from unittest.mock import patch
from private_saathi import DEMO, Gemini, explain


class PrivateTests(unittest.TestCase):
    @patch("private_saathi.HTTPSConnection")
    def test_private(self, conn):
        reply = conn.return_value.getresponse.return_value
        reply.status = 200
        for code in ["LATER", "ROUTE", "Train 12345 has seats"]:
            reply.read.return_value = json.dumps({"candidates": [{"finishReason": "STOP",
                "content": {"parts": [{"text": code}]}}]})
            provider = Gemini()
            source, answer = explain(DEMO, 0, provider, "test")
            self.assertEqual(source, "Gemini" if code == "LATER" else "Rules")
            self.assertIn("15 min short", answer)
            self.assertNotIn("12345", answer)
            body = conn.return_value.request.call_args.args[2]
            for value in ["HWH", "D101", "2026", "Standard", "test"]:
                self.assertNotIn(value, body)
            self.assertEqual(explain(DEMO, 1, provider, "test")[0], "Rules")
        self.assertEqual(conn.call_count, 3)

    @patch("private_saathi.HTTPSConnection")
    def test_failure(self, conn):
        provider = Gemini()
        self.assertIn("ताज़ा", explain(dict(DEMO, age=35), 1, provider, "test")[1])
        self.assertIn("15 min kam", explain(DEMO, 2, provider, "")[1])
        conn.assert_not_called()
        conn.return_value.request.side_effect = TimeoutError()
        self.assertEqual(explain(DEMO, 0, provider, "test")[0], "Rules")
