import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Agency-Level-Up/src"))
from skyos.integrations import chore_report, governance_check
from skyos_security import GovernanceGateManager


class IntegrationTests(unittest.TestCase):
    def test_chore(self):
        report = chore_report()
        self.assertEqual(report["components_checked"], 9)
        self.assertIn("missing", report["structure"])

    def test_missing_policy_denies(self):
        with tempfile.TemporaryDirectory() as directory:
            gate = GovernanceGateManager(Path(directory) / "missing.json")
            self.assertEqual(gate.validate_gate("test", {})["decision"], "deny")

    def test_gateway_adapter(self):
        self.assertIn(governance_check("test", {})["decision"], ("allow", "deny"))


    def test_write_governance(self):
        from unittest.mock import patch
        sys.path.insert(0, str(ROOT / "Agency-Level-Up/src/MCP"))
        import router
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "tasks.json"
            from skyos.progress_tracker import ProgressTracker
            with patch.object(router, "tracker", ProgressTracker(state)):
                args = dict(task_id="T1", target_module="test", title="Test", directive="Test")
                with patch.object(router, "governance_check", return_value={"decision": "deny", "reason": "policy_unavailable"}):
                    with self.assertRaises(PermissionError):
                        router.route("skyos_task_create", args)
                    with self.assertRaises(PermissionError):
                        router.route("skyos_task_update", dict(task_id="T1", new_status="in_progress"))
                    self.assertFalse(state.exists())
                with patch.object(router, "governance_check", return_value={"decision": "allow"}):
                    router.route("skyos_task_create", args)
                    result = router.route("skyos_task_update", dict(task_id="T1", new_status="in_progress"))
                    self.assertEqual(result["status"], "in_progress")
