"""Lokaler, lesender Status der SkyOS-Workspace-Komponenten."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
COMPONENTS = (
    (".venv", "Python-Umgebung", ".venv", ".venv/Scripts/python.exe", None),
    (".expo", "Expo-Laufzeitdaten", ".expo", None, None),
    (".vscode", "Editor und MCP", ".vscode", ".vscode/mcp.json", None),
    ("Agency-Level-Up", "Gateway und Aufgaben", "Agency-Level-Up",
     "Agency-Level-Up/src/MCP/gateway.py", "Agency-Level-Up/master_spec.yaml"),
    ("my-app", "Webanwendung", "my-app", "my-app/package.json", "my-app/master_spec.yaml"),
    ("docs", "Gemeinsame Dokumentation", "docs", "docs/MCP/README.md", "docs/master_spec.yaml"),
    ("Sicherheitsrichtlinien", "Sicherheitsdokumentation", "Sicherheitsrichtlinien",
     None, "Sicherheitsrichtlinien/master_spec.yaml"),
    ("SkyOS", "Architektur und Manifest", "SkyOS", "SkyOS/manifest.json", "SkyOS/master_spec.yaml"),
    ("SkyOS-Chore", "Wartung und Tracker", "SkyOS-Chore",
     "SkyOS-Chore/tracker/progress_tracker.py", "SkyOS-Chore/master_spec.yaml"),
)


def workspace_status(root=ROOT):
    root = Path(root)
    components = []
    for name, role, directory, entry, spec in COMPONENTS:
        components.append({
            "name": name, "role": role, "path": directory,
            "present": (root / directory).is_dir(),
            "entry_present": (root / entry).is_file() if entry else None,
            "spec_present": (root / spec).is_file() if spec else None,
        })
    return {"components": components, "mode": "local_read_only"}


if __name__ == "__main__":
    print(json.dumps(workspace_status(), ensure_ascii=True))
