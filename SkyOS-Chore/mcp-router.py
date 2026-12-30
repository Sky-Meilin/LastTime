"""Starte die gemeinsame MCP-Implementierung für dieses Teilprojekt."""
from pathlib import Path
from runpy import run_path


if __name__ == "__main__":
    project = Path(__file__).resolve().parents[0]
    module = project.parent / "src" / "MCP" / "mcp_router.py"
    raise SystemExit(run_path(str(module))["main"](project))
