import os
import sys
import unittest
from unittest.mock import MagicMock, patch

from backend.services import assistant


class AdviceTest(unittest.TestCase):
    def test_safe_actions(self):
        client = MagicMock()
        modules = {"boto3": client, "botocore.config": MagicMock()}
        call = client.client.return_value.converse
        data = dict(q="Why this risk?", trip=dict(via="PRIVATE", mode="Manual"))
        result = dict(risk="High risk", available=10, needed=20, margin=-10)
        with patch.dict(sys.modules, modules), patch.dict(os.environ, BEDROCK_MODEL=assistant.MODEL_ID), \
                patch.object(assistant, "calculate", return_value=result):
            for key, expected in [("LATER", "bedrock"), ("PLATFORM", "rules"), ("fake train", "rules")]:
                call.return_value = dict(stopReason="end_turn", output={"message":{"content":[{"text":key}]}})
                response = assistant.explain(data)
                self.assertEqual(response["source"], expected)
                self.assertIn("10 min short", response["answer"])
                self.assertEqual(response.get("model"), assistant.MODEL_ID if expected == "bedrock" else None)
                self.assertNotIn("fake train", response["answer"])
                self.assertNotIn("PRIVATE", str(call.call_args))
            data.update(q="Wheelchair transfer?", hi=True)
            call.return_value = dict(stopReason="end_turn", output={"message":{"content":[{"text":"ACCESS"}]}})
            self.assertIn("व्हीलचेयर", assistant.explain(data)["answer"])
            call.side_effect = TimeoutError
            self.assertEqual(assistant.explain(data)["source"], "rules")
            call.reset_mock()
            result["risk"] = "Uncertain"
            assistant.explain(data)
            call.assert_not_called()


    def test_boundaries_and_invalid_responses(self):
        sdk = MagicMock()
        call = sdk.client.return_value.converse
        data = dict(q="Why this risk?", trip=dict(via="HWH", mode="Manual"))
        result = dict(risk="Critical", needed=30, available=30, margin=0)
        with patch.dict(sys.modules, {"boto3": sdk, "botocore.config": MagicMock()}), \
                patch.dict(os.environ, BEDROCK_MODEL=assistant.MODEL_ID), \
                patch.object(assistant, "calculate", return_value=result):
            for stop, blocks in [("max_tokens", [{"text": "CHECK"}]),
                                 ("end_turn", [{"text": "CHECK"}, {"text": "Seats confirmed"}]),
                                 ("end_turn", [{"text": "CHECK 19:00"}])]:
                call.return_value = dict(stopReason=stop, output={"message": {"content": blocks}})
                response = assistant.explain(data)
                self.assertEqual(response["source"], "rules")
                self.assertIn("no time to spare", response["answer"])
                self.assertNotIn("19:00", response["answer"])
            call.reset_mock()
            os.environ["BEDROCK_MODEL"] = "other"
            result.update(available=-2, margin=-32)
            self.assertIn("2 min before", assistant.explain(data)["answer"])
            self.assertIn("32 मिनट और", assistant.explain(dict(data, hi=True))["answer"])
            call.assert_not_called()
