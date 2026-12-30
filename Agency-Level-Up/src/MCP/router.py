"""MCP-Routen für Strukturprüfung und lokalen Aufgabenfortschritt."""
from dataclasses import asdict
from tools.audit import audit
from skyos.core import catalog
from skyos.workspace import workspace_status
from skyos.integrations import chore_report, governance_check
from skyos.progress_tracker import ProgressTracker

tracker = ProgressTracker()
routes = {
    "skyos_chore_report": "Lokalen Wartungsbericht lesen",
    "skyos_governance_check": "Aktion gegen lokale Richtlinie prüfen",
    "skyos_workspace": "Lokalen Workspace-Status prüfen",
    "skyos_check": "Sollpfade prüfen",
    "skyos_docs": "Gemeinsame Markdown-Pfade auflisten",
    "skyos_progress": "Aufgabenübersicht nach Abteilung lesen",
    "skyos_task_create": "Lokale Aufgabe anlegen",
    "skyos_task_update": "Status einer lokalen Aufgabe ändern",
}

def schema(properties=None, required=()):
    return {"type": "object", "properties": properties or {},
            "required": list(required), "additionalProperties": False}

STRING = {"type": "string", "minLength": 1}
SCHEMAS = {
    "skyos_chore_report": schema(),
    "skyos_governance_check": schema({"action_id": STRING, "payload": {"type": "object"}}, ("action_id", "payload")),
    "skyos_workspace": schema(),
    "skyos_check": schema(),
    "skyos_docs": schema(),
    "skyos_progress": schema(),
    "skyos_task_create": schema(
        {k: STRING for k in ("task_id", "target_module", "title", "directive")},
        ("task_id", "target_module", "title", "directive")),
    "skyos_task_update": schema({
        "task_id": STRING,
        "new_status": {"type": "string", "enum": [
            "pending", "in_progress", "quality_check", "completed", "failed", "escalated"]},
        "result_data": {"type": "object"}, "error_log": {"type": "string"},
    }, ("task_id", "new_status")),
}

def route(name, args):
    if name not in routes or not isinstance(args, dict):
        raise ValueError("Unbekanntes Werkzeug oder ungültige Argumente")
    spec = SCHEMAS[name]
    if set(args) - set(spec["properties"]) or set(spec["required"]) - set(args):
        raise ValueError("Ungültige Argumente")
    if name == "skyos_chore_report":
        return chore_report()
    if name == "skyos_governance_check":
        return governance_check(**args)
    if name == "skyos_workspace":
        return workspace_status()
    if name == "skyos_check":
        return audit()
    if name == "skyos_docs":
        return catalog()
    if name == "skyos_progress":
        return tracker.get_agency_overview()
    if name in ("skyos_task_create", "skyos_task_update"):
        decision = governance_check(name, args)
        if decision.get("decision") != "allow":
            raise PermissionError("Governance: " + decision.get("reason", "denied"))
    if name == "skyos_task_create":
        task = tracker.create_task(**args)
    else:
        task = tracker.update_status(**args)
    return {"task_id": task.task_id, "status": task.status.value, "updated_at": task.updated_at}
