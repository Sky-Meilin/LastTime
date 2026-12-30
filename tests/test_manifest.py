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

    def test_security_agency_profile_has_valid_references(self) -> None:
        project = json.loads((ROOT / "skyos_manifest.json").read_text(encoding="utf-8"))
        agency = project["securityAgency"]
        self.assertEqual(agency["purpose"], "defensive-security-agency")
        self.assertEqual(agency["schemaVersion"], 1)
        self.assertEqual(len(agency["departments"]), 6)
        ids = [department["id"] for department in agency["departments"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual([layer["id"] for layer in agency["protectionLayers"]], ["L1", "L2", "L3"])
        for section in agency["departments"] + agency["protectionLayers"]:
            self.assertTrue(section["components"])
            for component in section["components"]:
                self.assertIn(component, project["components"])
                self.assertTrue((ROOT / project["components"][component]).is_file(), component)
            for path in section.get("verification", []):
                self.assertTrue((ROOT / path).is_file(), path)
        for key in ("policy", "architecture"):
            self.assertTrue((ROOT / agency[key]).is_file(), key)

    def test_security_agency_defaults_and_workflow(self) -> None:
        project = json.loads((ROOT / "skyos_manifest.json").read_text(encoding="utf-8"))
        agency = project["securityAgency"]
        policy = agency["operatingModel"]
        self.assertIs(policy["localFirst"], True)
        self.assertIs(policy["authorizedScopeOnly"], True)
        self.assertIs(policy["humanApprovalForChanges"], True)
        self.assertIs(policy["publishConfidentialData"], False)
        self.assertEqual(policy["externalAccess"], "deny-by-default")
        self.assertEqual(agency["workflow"], [
            "SEARCH", "RESOLVE", "PREVIEW", "HUMAN-GATE", "EXECUTE", "VERIFY/RECOVER"
        ])


if __name__ == "__main__":
    unittest.main()
