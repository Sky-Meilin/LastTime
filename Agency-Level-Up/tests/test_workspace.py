import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skyos.workspace import workspace_status


class WorkspaceTests(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".venv").mkdir()
            status = workspace_status(root)
            components = {item["name"]: item for item in status["components"]}
            self.assertEqual(len(components), 9)
            self.assertTrue(components[".venv"]["present"])
            self.assertFalse(components[".venv"]["entry_present"])
            self.assertFalse(components["SkyOS"]["present"])
            self.assertNotIn("private", str(status))
