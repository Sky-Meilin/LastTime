"""Lokales SkyOS-MCP-Gateway über stdio."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import route, routes, SCHEMAS

def reply(request):
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid request"}}
    if "id" not in request:
        return None
    response = {"jsonrpc": "2.0", "id": request["id"]}
    method = request.get("method")
    params = request.get("params", {})
    try:
        if method == "initialize":
            requested = params.get("protocolVersion")
            version = requested if requested in ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25") else "2025-06-18"
            result = {"protocolVersion": version, "capabilities": {"tools": {}},
                      "serverInfo": {"name": "SkyOS", "version": "1.1.0"}}
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": [{"name": name, "description": desc, "inputSchema": SCHEMAS[name]}
                                for name, desc in routes.items()]}
        elif method == "tools/call":
            value = route(params["name"], params.get("arguments", {}))
            result = {"content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False)}]}
        else:
            return {**response, "error": {"code": -32601, "message": "Unknown method"}}
        return {**response, "result": result}
    except (ValueError, TypeError, KeyError, AttributeError):
        return {**response, "error": {"code": -32602, "message": "Invalid parameters or task transition"}}
    except PermissionError as exc:
        return {**response, "error": {"code": -32001, "message": str(exc)}}
    except OSError:
        return {**response, "error": {"code": -32603, "message": "Local storage error"}}

if __name__ == "__main__":
    for line in sys.stdin:
        try:
            response = reply(json.loads(line))
        except ValueError:
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if response is not None:
            print(json.dumps(response, ensure_ascii=True), flush=True)
