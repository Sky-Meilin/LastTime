# Agency Level Up

[Manifest](../skyos_manifest.json) und [Modulspezifikation](../master_spec.yaml)
beschreiben Plattformen und Prüfungen. Die Spec verweist auf den gemeinsamen
SkyOS-Quellbaum. Für neue Funktionen zuerst die [zentralen Module](../../src/skyos/) prüfen.

## MCP und Daten

Der [Router](../mcp-router.py) und der [Server](../mcp-server.py) gehören zum
Teilprojekt. VS Code nutzt das [zentrale Gateway](../../src/MCP/README.md).
Das lokale Ledger bleibt vom Datenbestand in `data/L4_organized` getrennt.

## Prüfung

Im Stammverzeichnis von Sky-OS zunächst `npm run check` und danach
`python -m unittest discover -s tests` ausführen.
