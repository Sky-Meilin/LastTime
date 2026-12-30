import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ManifestTests(unittest.TestCase):
    def test_manifest_declares_supported_platforms(self) -> None:
        manifest_path = ROOT / "skyos_manifest.json"
        project = json.loads(manifest_path.read_text(encoding="utf-8"))

        self.assertEqual(project["name"], "SkyOS")
        self.assertEqual(project["platforms"], ["android", "desktop", "web"])

    def test_workspace_interpreter_is_not_machine_specific(self) -> None:
        settings = json.loads((ROOT / ".vscode/settings.json").read_text(encoding="utf-8"))
        self.assertNotIn("python.defaultInterpreterPath", settings)

    def test_security_registry_paths_exist(self) -> None:
        registry = json.loads(
            (ROOT / "Sicherheitsrichtlinien/modules_registry.json").read_text(encoding="utf-8")
        )
        for module in registry["modules"]:
            with self.subTest(module=module["id"]):
                path = Path(module["path"])
                self.assertFalse(path.is_absolute())
                self.assertNotIn("..", path.parts)
                self.assertTrue((ROOT / path).exists(), module["path"])

    def test_security_structure_check_uses_current_path(self) -> None:
        policy = json.loads(
            (ROOT / "Sicherheitsrichtlinien/security_policy.json").read_text(encoding="utf-8")
        )
        check = next(check for check in policy["checks"] if check["id"] == "structure")
        self.assertEqual(check["command"], "node src/tools/node/check-project.mjs")
        self.assertTrue((ROOT / "src/tools/node/check-project.mjs").is_file())


if __name__ == "__main__":
    unittest.main()
