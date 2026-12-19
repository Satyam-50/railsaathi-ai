"""Desktop automation with generated test values and an isolated credential target."""
import json
import os
import secrets
import sys
import time
import unittest
from unittest.mock import Mock, patch
from urllib.request import ProxyHandler, build_opener

import windows_vault
from backend.providers import feeds
from start_local import STATIC, local_environment


@unittest.skipUnless(sys.platform == "win32", "Windows Credential Manager")
class IsolatedVault(unittest.TestCase):
    def test_write_replace_delete(self):
        with patch.object(windows_vault, "TARGET", "RailSaathiAI/test-" + secrets.token_hex()):
            vault = windows_vault.WindowsVault()
            try:
                self.assertIsNone(vault.read())
            except OSError as err:
                if err.winerror in (5, 1312):
                    self.skipTest("Credential store unavailable to this Windows logon")
                raise
            try:
                for _ in range(2):
                    sample = secrets.token_hex()
                    vault.save(sample)
                    self.assertTrue(windows_vault.WindowsVault().read() == sample)
            finally:
                vault.forget()
            self.assertIsNone(vault.read())


@unittest.skipUnless(sys.platform == "win32" and (STATIC / "index.html").is_file(),
                     "Requires the Windows desktop and frontend export")
class Window(unittest.TestCase):
    def setUp(self):
        import live_setup
        self.ui = live_setup
        self.root = live_setup.tk.Tk()
        self.root.withdraw()
        self.vault = Mock()
        self.vault.read.return_value = None
        self.key = secrets.token_hex()
        self.patch(patch.dict(os.environ, {}, clear=False))
        local_environment()
        self.browser = self.patch(patch("live_setup.webbrowser.open", return_value=True))
        self.search = self.patch(patch("backend.services.planner.search", return_value=[dict(number="12074")]))
        self.gui = live_setup.Setup(self.root, self.vault, 0)
        self.addCleanup(self.gui.close)

    def patch(self, obj):
        value = obj.start()
        self.addCleanup(obj.stop)
        return value

    def wait(self):
        start = time.monotonic()
        while time.monotonic() - start < 5:
            self.root.update()
            if self.vault.read.called and not self.gui.busy:
                return
            time.sleep(.01)
        self.fail("Setup did not finish")

    def enter(self):
        self.wait()
        with patch.object(self.root, "clipboard_get", return_value=self.key):
            self.assertTrue(self.gui.entry.bind("<Control-v>"))
            self.gui.paste(None)
        self.assertTrue(self.gui.entry.get() == self.key)
        self.assertTrue(self.gui.entry.cget("show"))
        self.gui.toggle.invoke()
        self.assertFalse(self.gui.entry.cget("show"))
        self.gui.toggle.invoke()
        self.assertTrue(self.gui.entry.cget("show"))
        self.gui.primary.invoke()
        self.wait()

    def test_verify_save_launch_and_forget(self):
        self.enter()
        self.vault.save.assert_called_once_with(self.key)
        self.assertEqual(self.gui.entry.get(), "")
        self.assertNotIn("RAILRADAR_API_KEY", os.environ)
        self.browser.assert_called_once_with(self.gui.base)
        client = build_opener(ProxyHandler({}))
        with client.open(self.gui.base + "/api/planner", timeout=3) as response:
            payload = response.read()
        self.assertNotIn(self.key.encode(), payload)
        self.assertTrue(json.loads(payload)["railradar"])
        self.gui.stop.invoke()
        self.assertFalse(feeds.railradar_configured())
        with patch("live_setup.messagebox.askyesno", return_value=True):
            self.gui.remove.invoke()
        self.vault.forget.assert_called_once()

    def test_automatic_restart_does_not_reveal_saved_value(self):
        self.vault.read.return_value = self.key
        self.wait()
        self.browser.assert_called_once_with(self.gui.base)
        self.vault.save.assert_not_called()
        self.assertEqual(self.gui.entry.get(), "")
        self.assertNotIn(self.key, self.gui.notice.cget("text"))

    def test_rejected_replacement_is_never_saved_or_launched(self):
        self.search.side_effect = feeds.RailAccessError(401)
        self.vault.read.return_value = self.key
        self.enter()
        self.assertIn("rejected", self.gui.notice.cget("text"))
        self.assertEqual(self.search.call_count, 2)
        self.vault.save.assert_not_called()
        self.browser.assert_not_called()
        self.assertFalse(feeds.railradar_configured())

    def test_unavailable_store_never_falls_back_to_files(self):
        self.vault.read.side_effect = PermissionError()
        self.enter()
        self.vault.save.assert_not_called()
        self.browser.assert_called_once()
        self.assertIn("Session only", self.gui.notice.cget("text"))

    def test_save_failure_requires_explicit_session_choice(self):
        self.vault.save.side_effect = PermissionError()
        self.enter()
        self.browser.assert_not_called()
        self.assertFalse(feeds.railradar_configured())
        self.assertIn("session", self.gui.primary.cget("text"))

    def test_sanitized_network_error(self):
        self.search.side_effect = ConnectionError(self.key)
        self.enter()
        self.assertNotIn(self.key, self.gui.notice.cget("text"))
        self.vault.save.assert_not_called()
        self.browser.assert_not_called()
