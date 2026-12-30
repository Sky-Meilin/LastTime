"""SkyOS-eigener MCP-Einstiegspunkt fuer lesende Kernfunktionen."""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for candidate in (ROOT, ROOT / "src"):
    if str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from mcp.server.fastmcp import Context, FastMCP  # pyright: ignore[reportMissingImports, reportUnknownVariableType, reportAttributeAccessIssue]

from pydantic import BaseModel
from MCP.routing import plan, run_checks
from skyos.resthooks import RestHooks
from urllib.parse import urlsplit
from app import component_status, status_payload
from skyos.progress_tracker import ProgressTracker
from skyos.security_agent import SecurityAgent
from skyos.seal import verify_seal
from skyos.worm_ledger import verify_chain

app: FastMCP = FastMCP("SkyOS")  # pyright: ignore[reportUnknownVariableType]


@app.tool()  # pyright: ignore[reportUnknownMemberType, reportUntypedFunctionDecorator]
def skyos_status() -> dict[str, Any]:
    """Liefert den aktuellen SkyOS-Gesamtstatus."""
    return status_payload()


@app.tool()  # pyright: ignore[reportUnknownMemberType, reportUntypedFunctionDecorator]
def skyos_components() -> list[dict[str, Any]]:
    """Listet registrierte SkyOS-Komponenten und deren Verfuegbarkeit."""
    return component_status()


@app.tool()  # pyright: ignore[reportUnknownMemberType, reportUntypedFunctionDecorator]
def skyos_projekte() -> list[str]:
    """Listet direkte Projektordner im SkyOS-Workspace."""
    result: list[str] = []
    for path in sorted(ROOT.iterdir(), key=lambda item: item.name.casefold()):
        if path.name.startswith(".") or path.is_symlink():
            continue
        if path.is_dir():
            result.append(path.name)
    return result


@app.tool()  # pyright: ignore[reportUnknownMemberType, reportUntypedFunctionDecorator]
def skyos_progress_summary() -> dict[str, Any]:
    """Liefert den aktuellen Fortschritt der 12 Aktionskarten."""
    return ProgressTracker().summary()


@app.tool()  # pyright: ignore[reportUnknownMemberType, reportUntypedFunctionDecorator]
def skyos_policy_check(text: str) -> dict[str, Any]:
    """Prueft Text vor einer Weitergabe auf erkannte PII und Secrets."""
    return SecurityAgent().audit_text(text)


@app.tool()  # pyright: ignore[reportUnknownMemberType, reportUntypedFunctionDecorator]
def skyos_command_guard(command: str) -> dict[str, Any]:
    """Prueft einen Befehl gegen die SkyOS-Sicherheitsregeln."""
    result = SecurityAgent().guard_command(command)
    return {"allowed": result["allowed"], "rule": result["rule"]}


@app.tool()  # pyright: ignore[reportUnknownMemberType, reportUntypedFunctionDecorator]
def skyos_worm_verify() -> dict[str, Any]:
    """Prueft Sequenz und Hash-Kette des WORM-Ledgers."""
    return verify_chain()


@app.tool()  # pyright: ignore[reportUnknownMemberType, reportUntypedFunctionDecorator]
def skyos_seal_verify() -> dict[str, Any]:
    """Prueft Siegel, Dokument-Hash und WORM-Verknuepfung."""
    return verify_seal()


@app.tool()  # pyright: ignore[reportUnknownMemberType, reportUntypedFunctionDecorator]
def skyos_project_info() -> dict[str, Any]:
    """Liefert Name, Version und registrierte Komponenten aus dem Manifest."""
    manifest_path = ROOT / "skyos_manifest.json"
    return json.loads(manifest_path.read_text(encoding="utf-8"))


class Approval(BaseModel):
    confirm: bool


@app.tool()
async def skyos_check_interfaces(targets: list[str], ctx: Context, webhook: str | None = None) -> dict[str, Any]:
    """Prüft die Erreichbarkeit und Version von skyos, agency, chore oder security. Optional Status an eine konfigurierte Webhook-Route senden."""
    selected = plan(targets)
    delivery = None
    message = "Ping und Projektversion lesen für " + ", ".join(selected) + "?"
    if webhook is not None:
        hooks = await asyncio.to_thread(RestHooks.from_env)
        if not hooks or webhook not in hooks.routes:
            raise ValueError("Webhook nicht eingerichtet")
        host = urlsplit(hooks.routes[webhook]["url"]).hostname
        message += f" Zielnamen und Ergebnis je Ziel an {webhook} ({host}) senden?"
        delivery = (hooks, webhook)
    approval = await ctx.elicit(
        message=message,
        schema=Approval,
    )
    if approval.action != "accept" or not approval.data or not approval.data.confirm:
        return {"status": "cancelled"}
    return await asyncio.to_thread(run_checks, selected, approved=True, delivery=delivery)


if __name__ == "__main__":
    app.run(transport="stdio")  # pyright: ignore[reportUnknownMemberType]
