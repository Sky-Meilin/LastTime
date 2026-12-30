"""Orchestrierter, lesender Check der registrierten SkyOS-Schnittstellen."""
import json
import sqlite3
from typing import Any

from skyos.resthooks import RestHooks

from MCP.mcp_router import SERVERS, route
from skyos.orchestrator import SixVerbOrchestrator


def plan(targets: list[str]) -> list[str]:
    if not targets or any(name not in SERVERS for name in targets):
        raise ValueError("Erlaubte Ziele: " + ", ".join(SERVERS))
    return list(dict.fromkeys(targets))


def read_tool(target: str, tool: str) -> str:
    reply = route({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"target": target, "name": tool, "arguments": {}}})
    if not isinstance(reply, dict) or reply.get("id") != 1 or "error" in reply:
        raise ValueError("Keine gültige Antwort")
    result = reply["result"]
    text = result["content"][0]["text"]
    if result.get("isError") or not isinstance(text, str) or not text.strip():
        raise ValueError("Fehlerhafte Tool-Antwort")
    return text


def run_checks(
    targets: list[str], *, approved: bool = False,
    delivery: tuple[RestHooks, str] | None = None,
) -> dict[str, Any]:
    selected = plan(targets)

    def execute(_state: dict) -> dict:
        results = {}
        for target in selected:
            try:
                if read_tool(target, "ping") != "pong":
                    raise ValueError("Ping fehlgeschlagen")
                results[target] = {"ok": True, "project": read_tool(target, "project_info")}
            except (KeyError, ValueError, IndexError, TypeError, AttributeError):
                results[target] = {"ok": False}
        report = {"ok": all(v["ok"] for v in results.values()), "results": results}
        if delivery is not None:
            hooks, name = delivery
            # Only send registered names and boolean outcomes, never raw server replies.
            body = json.dumps({
                "type": "skyos.interfaces.checked",
                "targets": {key: item["ok"] for key, item in results.items()},
            }).encode()
            try:
                event = hooks.enqueue(name, body)
                report["delivery"] = ({"status": "queued", "id": event}
                                      if event else {"status": "full"})
            except sqlite3.Error:
                report["delivery"] = {"status": "unavailable"}
        return report

    state = SixVerbOrchestrator().run(
        "MCP-Schnittstellen prüfen", approved=approved,
        handlers={"RESOLVE": lambda _: selected, "PREVIEW": lambda _: ["ping", "project_info"],
                  "EXECUTE": execute,
                  "VERIFY/RECOVER": lambda s: s["result"]["ok"]},
    )
    if state.error:
        raise RuntimeError("MCP-Prüfung abgebrochen")
    return state.result
