import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Agency-Level-Up/src"))
from skyos.progress_tracker import ProgressTracker, TaskStatus

class ProgressTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "state.json"
        self.tracker = ProgressTracker(self.path)

    def test_persistence_and_duplicates(self):
        self.tracker.create_task("T1", "05_sales", "Titel", "Anweisung")
        with self.assertRaises(ValueError):
            self.tracker.create_task("T1", "02_marketing", "Titel", "Anweisung")
        overview = ProgressTracker(self.path).get_agency_overview()
        self.assertEqual(overview["05_sales"][0]["status"], "pending")
        self.assertNotIn("directive", overview["05_sales"][0])

    def test_transitions(self):
        self.tracker.create_task("T1", "05_sales", "Titel", "Anweisung")
        with self.assertRaises(ValueError):
            self.tracker.update_status("T1", TaskStatus.COMPLETED)
        for status in ("in_progress", "quality_check", "completed"):
            self.tracker.update_status("T1", status)
        with self.assertRaises(ValueError):
            self.tracker.update_status("T1", "in_progress")
        with self.assertRaises(KeyError):
            self.tracker.update_status("missing", "in_progress")

    def test_corruption_preserved(self):
        self.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            self.tracker.create_task("T1", "05_sales", "Titel", "Anweisung")
        self.assertEqual(self.path.read_text(encoding="utf-8"), "{broken")

    def test_router(self):
        sys.path.insert(0, str(ROOT / "Agency-Level-Up/src/MCP"))
        import router
        with patch.object(router, "tracker", self.tracker), patch.object(
            router, "governance_check", return_value={"decision": "allow"}
        ):
            router.route("skyos_task_create", dict(task_id="T1", target_module="05_sales",
                                                   title="Titel", directive="Anweisung"))
            router.route("skyos_task_update", dict(task_id="T1", new_status="in_progress"))
            self.assertEqual(router.route("skyos_progress", {})["05_sales"][0]["status"], "in_progress")
            with self.assertRaises(ValueError):
                router.route("skyos_progress", {"path": "private"})

    def test_gateway_list(self):
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
        output = subprocess.check_output(
            [sys.executable, "-B", ROOT / "Agency-Level-Up/src/MCP/gateway.py"],
            input=json.dumps(request) + "\n", text=True)
        names = {t["name"] for t in json.loads(output)["result"]["tools"]}
        self.assertTrue({"skyos_check", "skyos_docs", "skyos_progress",
                         "skyos_task_create", "skyos_task_update"} <= names)
