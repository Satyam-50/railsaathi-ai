"""Offline checks for the launcher and project setup. Never use real AWS credentials."""
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from http.client import HTTPResponse
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import start_local
from infrastructure import toolkit
from serve import Server, STATIC


class InMemoryHTTP:
    """Pass actual HTTP messages through the request handler without a TCP connection."""
    def __init__(self):
        self.sent = []
        self.output = io.BytesIO()

    def sendall(self, block):
        self.output.write(block)

    def makefile(self, *args, **kwargs):
        return self.input

    def open(self, req, timeout=None):
        if isinstance(req, str):
            req = start_local.Request(req)
        data = req.data or b""
        method = req.get_method()
        self.sent.append((method, req.selector))
        message = (f"{method} {req.selector} HTTP/1.0\r\nHost: {req.host}\r\n"
                   f"Content-Type: {req.get_header('Content-type', 'text/plain')}\r\n"
                   f"Content-Length: {len(data)}\r\n\r\n").encode() + data
        self.input = io.BytesIO(message)
        self.output = io.BytesIO()
        Server(self, ("127.0.0.1", 0), None)
        self.input = io.BytesIO(self.output.getvalue())
        response = HTTPResponse(self)
        response.begin()
        if response.status != 200:
            raise AssertionError(response.status)
        return response


class LocalTests(unittest.TestCase):
    def test_peer_disconnect_during_response(self):
        server = Server.__new__(Server)
        with patch("http.server.SimpleHTTPRequestHandler.handle", side_effect=ConnectionAbortedError()):
            server.handle()
        self.assertTrue(server.close_connection)
        with patch("http.server.SimpleHTTPRequestHandler.handle", side_effect=RuntimeError()):
            with self.assertRaises(RuntimeError):
                server.handle()

    def test_local_cloud_switches(self):
        switches = ["TABLE", "TOPIC", "BEDROCK_MODEL", "MONITOR_TOKEN", "RAIL_URL", "RAIL_TOKEN"]
        with patch.dict(os.environ, dict.fromkeys(switches, "test")):
            start_local.local_environment()
            self.assertFalse(any(s in os.environ for s in switches))

    @unittest.skipUnless((STATIC / "index.html").is_file(), "Run npm run build first")
    def test_export_and_probe_without_network(self):
        client = InMemoryHTTP()
        with patch.object(start_local, "build_opener", return_value=client):
            start_local.probe("http://127.0.0.1:8080")
        self.assertEqual(client.sent, [("GET", "/"), ("GET", "/api/health"), ("POST", "/api/simulate")])

    def test_port_collision_never_probes_other_server(self):
        with start_local.listen(0) as busy, start_local.listen(busy.server_port) as fallback:
            self.assertNotEqual(busy.server_port, fallback.server_port)
            self.assertEqual(fallback.server_address[0], "127.0.0.1")

    def test_windows_port_exclusion(self):
        with patch.object(start_local, "DesktopServer", side_effect=[OSError(10013, "blocked"), "free"]) as factory:
            self.assertEqual(start_local.listen(8080), "free")
            self.assertEqual(factory.call_args.args[0], ("127.0.0.1", 0))

    def test_verified_url_opens_once(self):
        with patch.object(start_local, "probe") as probe, patch.dict(os.environ), \
                patch.object(Path, "is_file", return_value=True), \
                patch.object(start_local.webbrowser, "open", side_effect=KeyboardInterrupt) as browser:
            start_local.run(port=0)
            browser.assert_called_once_with(probe.call_args.args[0])
            self.assertRegex(probe.call_args.args[0], r"^http://127\.0\.0\.1:[1-9][0-9]+$")


class ToolkitTests(unittest.TestCase):
    toml = ('[mcp_servers.other]\ncommand = "existing"\n\n[mcp_servers.aws-mcp]\n'
            'command = "uvx"\nargs = ["proxy"]\nstartup_timeout_sec = 30\n')

    def test_new_profile_only(self):
        with tempfile.TemporaryDirectory() as path:
            home = Path(path)
            (home / ".aws").mkdir()
            self.assertEqual(toolkit.check_profile("railsaathi", home), {})
            for name in ["default", "root", "x\nx", "--query", ""]:
                with self.assertRaises(ValueError):
                    toolkit.check_profile(name, home)
            for key, value in [("credential_process", "never"), ("region", "other"),
                               ("login_session", "arn:aws:iam::example:root")]:
                (home / ".aws/config").write_text(f"[profile demo]\n{key}={value}\n")
                with self.assertRaises(ValueError):
                    toolkit.check_profile("demo", home)
            (home / ".aws/credentials").write_text("[railsaathi]\n")
            with self.assertRaises(ValueError):
                toolkit.check_profile("railsaathi", home)

    def test_mcp_preserves_commands(self):
        edited = toolkit.merge_mcp(self.toml, "railsaathi")
        self.assertIn('[mcp_servers.other]\ncommand = "existing"', edited)
        server = toolkit.tomllib.loads(edited)["mcp_servers"]["aws-mcp"]
        self.assertEqual(server["enabled_tools"], toolkit.READ_TOOLS)
        self.assertEqual(server["args"], ["proxy"])
        self.assertEqual(server["startup_timeout_sec"], 30)
        env = toolkit.tomllib.loads(edited)["mcp_servers"]["aws-mcp"]["env"]
        self.assertEqual(env["AWS_REGION"], "ap-south-1")
        self.assertEqual(env["AWS_MCP_PROXY_PROFILES"], "railsaathi")
        with self.assertRaises(ValueError):
            toolkit.merge_mcp(edited, "another")
        with self.assertRaises(ValueError):
            toolkit.merge_mcp("[mcp_servers.other]", "railsaathi")

    def test_no_mcp_expansion(self):
        narrow = self.toml + 'enabled_tools = ["aws___list_regions"]\n'
        result = toolkit.tomllib.loads(toolkit.merge_mcp(narrow, "railsaathi"))
        self.assertEqual(result["mcp_servers"]["aws-mcp"]["enabled_tools"], ["aws___list_regions"])
        with self.assertRaises(ValueError):
            toolkit.merge_mcp(self.toml + 'enabled_tools = ["write"]\n', "railsaathi")

    def test_rules_keep_project_text(self):
        text = toolkit.merge_rules("Project\n", "First")
        self.assertEqual(text, toolkit.merge_rules(text, "First"))
        replaced = toolkit.merge_rules(text + "Later\n", "Second")
        self.assertTrue(replaced.startswith("Project\n"))
        self.assertTrue(replaced.endswith("Later\n"))
        self.assertNotIn("First", replaced)
        with self.assertRaises(ValueError):
            toolkit.merge_rules(toolkit.BEGIN, "wrong")

    def test_concurrent_change(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "example"
            file.write_bytes(b"first")
            toolkit.update(file, "first", "second")
            with self.assertRaises(ValueError):
                toolkit.update(file, "first", "third")
            self.assertEqual(file.read_bytes(), b"second")

    def test_block_ambient_credentials(self):
        with patch("builtins.input", side_effect=["railsaathi", "n"]), \
                patch.dict(os.environ, {"AWS_PROFILE": "other", "AWS_SESSION_TOKEN": "test"}), \
                patch.object(toolkit.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "clean terminal"):
                toolkit.configure()
            run.assert_not_called()

    def test_setup_sequence_with_stand_ins(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            (home / ".aws").mkdir()
            config = home / ".codex/config.toml"
            config.parent.mkdir()
            agents = home / "AGENTS.md"
            agents.write_text("Keep local mode.\n")
            commands = []

            def cli(cmd, **kwargs):
                self.assertEqual(cmd[-4:-2] if "--region" in cmd else cmd[-2:], ["--profile", "demo"])
                commands.append(cmd[1])
                if cmd[1] == "login":
                    (home / ".aws/config").write_text("[profile demo]\nregion=ap-south-1\nlogin_session=local-test\n")
                if cmd[1:3] == ["configure", "agent-toolkit"]:
                    self.assertIn("--no-auto-update", cmd)
                    self.assertNotIn("--yes", cmd)
                    config.write_text(self.toml)
                if "--region" in cmd:
                    self.assertEqual(cmd[-1], "ap-south-1" if cmd[1] in ("login", "sts") else "us-east-1")
                output = {"sts": "arn:aws:iam::example:user/offline", "agent-toolkit": "1"}
                return SimpleNamespace(stdout=output.get(cmd[1]))

            document = io.BytesIO(b"# AWS Guidance\nLocal test fixture")
            document.url = toolkit.RULES + "aws-agent-rules.md"
            with patch.dict(os.environ, {}, clear=True), patch.object(Path, "home", return_value=home), \
                    patch.object(toolkit, "ROOT", home), patch.object(toolkit, "urlopen", return_value=document), \
                    patch.object(toolkit.shutil, "which", return_value="aws"), \
                    patch.object(toolkit.subprocess, "check_output", return_value="aws-cli/2.35.0"), \
                    patch.object(toolkit.subprocess, "run", side_effect=cli), \
                    patch("builtins.input", side_effect=["demo", "n", "y", "y", "y"]), \
                    redirect_stdout(io.StringIO()) as output:
                toolkit.configure()
            self.assertNotIn("arn:aws", output.getvalue())
            self.assertEqual(commands, ["configure", "login", "sts", "configure", "agent-toolkit"])
            self.assertIn('AWS_MCP_PROXY_PROFILES = "demo"', config.read_text())
            self.assertTrue(agents.read_text().startswith("Keep local mode."))
            self.assertIn(toolkit.END, agents.read_text())
