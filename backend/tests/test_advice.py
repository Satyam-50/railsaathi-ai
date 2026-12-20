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
        with patch.dict(sys.modules, modules), patch.dict(os.environ, BEDROCK_MODEL="test"), \
                patch.object(assistant, "calculate", return_value=result):
            for key, expected in [("LATER", "bedrock"), ("PLATFORM", "rules"), ("fake train", "rules")]:
                call.return_value = dict(stopReason="end_turn", output={"message":{"content":[{"text":key}]}})
                response = assistant.explain(data)
                self.assertEqual(response["source"], expected)
                self.assertIn("-10", response["answer"])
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
