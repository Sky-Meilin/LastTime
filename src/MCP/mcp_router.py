"""Minimaler MCP-Router: leitet JSON-RPC-Requests an Server weiter.

Der Router kennt nur die Zuordnung Ziel -> Server und ist der
einzige Punkt, an dem Adressen stehen (Regel aus .env.example:
Pfade und Ports stehen nie im Code, sondern in der lokalen .env).

Start:
    python src/MCP/mcp_router.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parents[2]
SERVERS = {
    "skyos": Path(__file__).with_name("mcp-server.py"),
    "agency": ROOT / "Agency-Level-Up" / "mcp-server.py",
    "chore": ROOT / "SkyOS-Chore" / "mcp-server.py",
    "security": ROOT / "Sicherheitsrichtlinien" / "mcp-server.py",
}


def resolve_command(name: str) -> list[str]:
    server = SERVERS[name]
    if name == "skyos" and (override := os.getenv("MCP_TARGET_SKYOS", "").strip()):
        return override.split()
    return [sys.executable, str(server.resolve())]


def route(request: dict[str, Any]) -> dict[str, Any] | None:
    """Request an das in params.target genannte Ziel weiterreichen.

    Ohne target landet alles beim Standardziel. Rueckgabe: Antwort
    des Ziels als Dict, oder None wenn kein Ziel antwortet.
    """
    params_value = request.get("params")
    params: dict[str, Any] = (
        cast(dict[str, Any], params_value)
        if isinstance(params_value, dict)
        else {}
    )
    target_value = params.get("target", "skyos")
    name = target_value
    if not isinstance(name, str) or name not in SERVERS:
        return {
            "jsonrpc": "2.0",
            "id": request.get("id"),
            "error": {"code": -32602, "message": f"unbekanntes Ziel: {name}"},
        }
    if "target" in params:
        request = {**request, "params": {k: v for k, v in params.items() if k != "target"}}
    command = resolve_command(name)
    import subprocess

    try:
        completed = subprocess.run(
            command,
            env={k: v for k, v in os.environ.items() if not k.startswith("SKYOS_HOOK_")},
            input=json.dumps(request),
            capture_output=True,
            text=True,
            timeout=float(os.environ.get("MCP_ROUTE_TIMEOUT", "30")),
        )
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        return {
            "jsonrpc": "2.0",
            "id": request.get("id"),
            "error": {"code": -32603, "message": str(error)},
        }
    if not completed.stdout.strip():
        # Kein stdout: Fehler des Ziels melden statt den Request
        # stillschweigend fallen zu lassen.
        detail = (completed.stderr or "").strip().splitlines()
        message = (
            detail[-1]
            if detail
            else f"Ziel {name} lieferte keine Antwort (exit {completed.returncode})"
        )
        return {
            "jsonrpc": "2.0",
            "id": request.get("id"),
            "error": {"code": -32603, "message": message},
        }
    try:
        return json.loads(completed.stdout.splitlines()[0])
    except json.JSONDecodeError:
        return {
            "jsonrpc": "2.0",
            "id": request.get("id"),
            "error": {"code": -32603, "message": "Antwort des Ziels war kein JSON"},
        }


def main() -> int:
    """Zeilenweise von stdin lesen, weiterreichen, auf stdout schreiben."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = route(request)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
