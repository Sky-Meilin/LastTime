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
