import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from MCP.routing import plan, run_checks
from MCP.mcp_router import resolve_command
from skyos.orchestrator import HumanGateRequired


class RoutingTests(unittest.TestCase):
    def test_servers(self):
        names = ["skyos", "agency", "chore", "security"]
        with patch.dict("os.environ", {"MCP_TARGET_SKYOS": ""}):
            self.assertEqual(len({resolve_command(n)[1] for n in names}), 4)
            report = run_checks(names, approved=True)
        self.assertTrue(report["ok"], report)
        self.assertEqual(list(report["results"]), names)

    def test_plan(self):
        self.assertEqual(plan(["agency", "agency"]), ["agency"])
        for targets in ([], ["agency", "../other"]):
            with self.assertRaises(ValueError):
                plan(targets)

    def test_no_approval(self):
        with patch("MCP.routing.route") as send:
            with self.assertRaises(HumanGateRequired):
                run_checks(["agency"])
            send.assert_not_called()

    def test_partial_failure(self):
        with patch("MCP.routing.read_tool", side_effect=[ValueError(), "pong", "Example 1"]):
            report = run_checks(["agency", "chore"], approved=True)
        self.assertFalse(report["ok"])
        self.assertFalse(report["results"]["agency"]["ok"])
        self.assertTrue(report["results"]["chore"]["ok"])


class ReportTests(unittest.TestCase):
    def test_denial_blocks_report(self):
        from unittest.mock import Mock
        hooks = Mock()
        with self.assertRaises(HumanGateRequired):
            run_checks(["agency"], delivery=(hooks, "report"))
        hooks.enqueue.assert_not_called()

    def test_partial_report_and_full_queue(self):
        import json
        from unittest.mock import Mock
        hooks = Mock()
        hooks.enqueue.return_value = None
        with patch("MCP.routing.read_tool", side_effect=[ValueError(), "pong", "private"]):
            result = run_checks(["chore", "agency"], approved=True, delivery=(hooks, "report"))
        self.assertEqual(result["delivery"]["status"], "full")
        self.assertFalse(result["ok"])
        self.assertEqual(json.loads(hooks.enqueue.call_args.args[1]), {
            "type": "skyos.interfaces.checked", "targets": {"chore": False, "agency": True}
        })

    def test_persistent_report(self):
        import tempfile
        from skyos.resthooks import RestHooks
        with tempfile.TemporaryDirectory() as tmp:
            routes = {"report": {"url": "https://example.invalid/", "secret": "s"*32}}
            hooks = RestHooks(str(Path(tmp) / "queue.db"), "t"*32, routes)
            result = run_checks(["agency"], approved=True, delivery=(hooks, "report"))
            event = result["delivery"]["id"]
            self.assertEqual(hooks.status(event)["status"], "queued")
            with patch("skyos.resthooks.deliver", return_value=204):
                hooks.process_one()
            self.assertEqual(hooks.status(event)["status"], "sent")
