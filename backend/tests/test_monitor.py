import json
import sys
import time
import unittest
from unittest.mock import patch, Mock
from backend.services.monitor import monitor
from backend.tests.test_core import BASE


class Cloud(unittest.TestCase):
    @patch.dict("os.environ",TOPIC="local-test")
    @patch("backend.services.monitor.table")
    @patch("backend.services.monitor.save")
    @patch("backend.services.monitor.latest")
    def test_change_and_repeat(self,latest,save,table):
        now=int(time.time())
        item=dict(trip=dict(BASE,mode="Live"),subscribed=True,expires=now+1000,
                  history=[{"risk":"Comfortable"}],sent={},id="test")
        latest.return_value=dict(item["trip"],delay=150)
        sdk=Mock()
        with patch.dict(sys.modules,boto3=sdk):
            for _ in range(2):
                table.return_value.scan.return_value={"Items":[{"body":json.dumps(item)}]}
                monitor({},None)
                item=save.call_args.args[0]
            sdk.client.return_value.publish.assert_called_once()
            self.assertEqual(item["history"][-1]["risk"],"High risk")
