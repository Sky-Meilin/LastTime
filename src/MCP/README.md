# src/MCP

Zusammengeführte MCP-Komponenten:

- `mcp_server.py` – FastMCP-Gateway (aktiv, `.vscode/mcp.json`)
- `mcp-server.py` – Legacy-JSON-RPC-Server (stdlib)
- `mcp_router.py` – Legacy-Router

Dokumentation: `docs/MCP/README.md`.

## Teilprojekte

Die Startdateien in Agency-Level-Up, SkyOS-Chore und Sicherheitsrichtlinien
verwenden den Router und den JSON-RPC-Server aus diesem Verzeichnis. Sie
benötigen den gemeinsamen Quellbaum. Der Start bleibt aus jedem Arbeitsordner
möglich. Beispiel aus dem Repository-Stamm:

```sh
python Agency-Level-Up/mcp-router.py
```

Der Server liest das Manifest des jeweiligen Teilprojekts. Fehlt es, meldet
er die Version „unbekannt“. Die gemeinsamen Einstiegspunkte lassen sich mit
`python -m unittest tests.test_mcp` prüfen.
