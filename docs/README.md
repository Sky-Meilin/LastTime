# SkyOS – Projektübersicht

## Entwicklung

- [Architektur](architecture.md) beschreibt die Schnittstellen und offenen Arbeiten.
- [Wissensdatenbank](ALLGEMEINE_WISSENSDATENBANK_PASCAL.md) ist die versiegelte Referenz. Änderungen daran separat prüfen.
- [MCP-Dokumentation](MCP/README.md) und [Implementierung](../src/MCP/README.md) unterscheiden Gateway und ältere Server.
- [Android, Desktop und Web](../composeApp/src/) teilen das Layout in `commonMain`. Der Gemma-Dialog liegt in `androidMain`.
- [Modellvergleich](../src/Wasserkocher-Benchmark/README.md) enthält eigene Testfälle.
- [Tests](../tests/) prüfen den Kern. MCP-Tests liegen in [test_mcp.py](../tests/test_mcp.py).

## Teilprojekte

| Bereich | Was liegt dort? |
| --- | --- |
| [Agency Level Up](../Agency-Level-Up/docs/README.md) | Agenturkonfiguration und lokaler MCP-Server |
| [SkyOS-Chore](../SkyOS-Chore/docs/README.md) | Statische Website und eigenes Projektmanifest |
| [Sicherheitsrichtlinien](../Sicherheitsrichtlinien/README.md) | Modulregister, Richtlinien und Prüfungen |

Die aktiven GitHub-Workflows liegen in [/.github/workflows](../.github/workflows/).
Verschachtelte GitHub-Konfigurationen der Teilprojekte werden hier nicht automatisch ausgeführt.
Die Pfade in den Modulspezifikationen gelten ab dem Stamm von Sky-OS.

## Lokale Dateien

Private Dokumente gehören außerhalb des Repositories. Git ignoriert zusätzlich
Ordner namens `private_docs` und `private-docs`. Dieser Schutz gilt nur für
unversionierte Dateien. Modellgewichte gehören in den Speicher des Modellservers.
