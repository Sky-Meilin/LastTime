"""Adapter für die lokalen SkyOS-Komponenten."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
for folder in ("SkyOS-Chore", "Sicherheitsrichtlinien"):
    directory = str(ROOT / folder)
    if directory not in sys.path:
        sys.path.append(directory)


def chore_report():
    from skyos_chore import build_report
    from tools.audit import audit
    from skyos.workspace import workspace_status
    return build_report(audit(), workspace_status())


def governance_check(action_id, payload):
    from skyos_security import GovernanceGateManager
    return GovernanceGateManager().validate_gate(action_id, payload)
