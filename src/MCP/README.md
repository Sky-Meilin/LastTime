# src/MCP

Zusammengeführte MCP-Komponenten:

- `mcp_server.py` – FastMCP-Gateway (aktiv, `.vscode/mcp.json`)
- `mcp-server.py` – Legacy-JSON-RPC-Server (stdlib)
- `mcp_router.py` – Legacy-Router

Dokumentation: `docs/MCP/README.md`.

## Mehrere Schnittstellen prüfen

Im FastMCP-Gateway das Tool `skyos_check_interfaces` mit
`{"targets":["skyos","agency","chore","security"]}` aufrufen.
Der Client muss MCP-Formulare (Elicitation) unterstützen. Erst nach
Bestätigung startet der SixVerbOrchestrator den Ablauf. Ohne Unterstützung
kann der Client die Anfrage abbrechen. Es gibt keine automatische Freigabe.

| Ziel | Eigenständiger Server |
| --- | --- |
| skyos | src/MCP/mcp-server.py oder die lokale Konfiguration MCP_TARGET_SKYOS |
| agency | Agency-Level-Up/mcp-server.py |
| chore | SkyOS-Chore/mcp-server.py |
| security | Sicherheitsrichtlinien/mcp-server.py |

Der Router übergibt die Aufrufe einzeln über stdio. Der Check ruft nur
`ping` und `project_info` auf. Doppelte Ziele werden einmal geprüft.
Ein Fehler setzt das Gesamtergebnis auf false. Die übrigen Ziele laufen weiter.
Eine unbekannte Projektversion bedeutet, dass der Server erreichbar ist,
aber keine Version liefert. Der Check bewertet keine Sicherheitsrichtlinien.

Die bisherigen direkten Serveraufrufe und ihre Berechtigungen bleiben bestehen.
Die Bestätigung gilt für dieses Gateway-Tool, nicht für direkte lokale Aufrufe.
