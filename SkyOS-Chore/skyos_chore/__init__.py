"""Lokaler Wartungsbericht für das SkyOS-Gateway."""


def build_report(structure, workspace):
    components = workspace["components"]
    return {
        "structure": structure,
        "components_checked": len(components),
        "missing_components": [item["name"] for item in components if not item["present"]],
        "missing_entries": [item["name"] for item in components if item["entry_present"] is False],
        "scope": "local_read_only",
    }
