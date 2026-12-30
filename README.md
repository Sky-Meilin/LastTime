# SkyOS

[![Code check](https://github.com/SkyMeilin/Sky-OS/actions/workflows/code-check.yml/badge.svg)](https://github.com/SkyMeilin/Sky-OS/actions/workflows/code-check.yml) [![SkyOS Core CI](https://github.com/SkyMeilin/Sky-OS/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyMeilin/Sky-OS/actions/workflows/ci.yml) [![CodeQL](https://github.com/SkyMeilin/Sky-OS/actions/workflows/codeql.yml/badge.svg)](https://github.com/SkyMeilin/Sky-OS/actions/workflows/codeql.yml)

[Einrichtung](REQUIREMENTS.md) · [Architektur](docs/architecture.md) · [Projektübersicht](docs/README.md) · [Gemma über USB](#gemma-3-über-usb-android)

## Wo starte ich?

| Aufgabe | Einstieg |
| --- | --- |
| Python-Kern und Automatisierung | [Kernmodule](src/skyos/) und [HTTP-App](app.py) |
| Lokale Modelle | [CLI](src/main.py) und [Modell-Client](src/model_client.py) |
| Android, Desktop und Web | [Compose-App](composeApp/src/) |
| MCP | [Gateway](src/MCP/README.md) |
| Projekt prüfen | `npm run check` und `python -m unittest discover -s tests` |

## Kernkomponenten

| Komponente | Datei | Zweck |
| --- | --- | --- |
| Six-Verb-Orchestrator | `src/skyos/orchestrator.py` | Deterministische State Machine mit Human-Gate und Security-Gate |
| WORM-Ledger | `src/skyos/worm_ledger.py` | Append-only Audit-Log mit SHA-256-Hash-Kette |
| Dokument-Siegel | `src/skyos/seal.py` | Versiegelt die Wissensdatenbank (`data/L4_organized/seal.json`) |
| Progress-Tracker | `src/skyos/progress_tracker.py` | SQLite mit 12 Aktionskarten (0-11) |
| Security-Agent | `src/skyos/security_agent.py` | PII-Filter, Secrets-Erkennung, Kommando-Guard |
| Rollen-Agenten | `src/skyos/agents.py` | Planer, Anwalt, Validierung, Support |
| BOS/KRITIS-Container | `src/skyos/bos_container.py` | DIN 14505 / DIN 30722-1 Validierung |
| 4-Stufen-Labor | `src/skyos/labor_prinzip.py` | Audits und Zertifikate (Score, SHA-256, optional Ed25519) |
| SkyOS MCP-Gateway | `src/MCP/mcp_server.py` | SkyOS-eigener FastMCP-Server ueber stdio |
| Agent-Bridge | `src/skyos_agent_bridge.py` | Self-Test des MCP-Handshakes |
| HTTP-App | `app.py` | Status-, Progress-, WORM- und Seal-Endpunkte |
| Wissensdatenbank | `docs/ALLGEMEINE_WISSENSDATENBANK_PASCAL.md` | Allgemeine Wissensdatenbank (38 Quellen) |

## Python-Beispiel starten

Wähle Ollama oder LM Studio mit `SKYOS_MODEL_PROVIDER` (`ollama` oder
`lmstudio`) und wähle mit `SKYOS_MODEL` ein installiertes Modell. Lokal ist bei Ollama `gemma3` voreingestellt.
Ollama nutzt standardmaessig `http://127.0.0.1:11434`, LM Studio
`http://127.0.0.1:1234`. `SKYOS_MODEL_URL` ueberschreibt die Basisadresse;
`LM_API_TOKEN` wird bei gesetztem Wert als Bearer-Token gesendet.

```sh
python src/main.py "Wie schreibe ich einen Unit-Test in Python?"
python -m unittest discover -s tests
```

Fuer LM Studio den lokalen Server starten und den Provider waehlen:

```powershell
$env:SKYOS_MODEL_PROVIDER = "lmstudio"
$env:SKYOS_MODEL = "<Modellkennung aus LM Studio>"
python src/main.py "Wie schreibe ich einen Unit-Test in Python?"
```

## Tests und Pruefungen

```sh
python -m unittest discover -s tests
python src/skyos_agent_bridge.py
python src/scripts/verify_all.py
npm run check
python -m unittest discover -s src/Wasserkocher-Benchmark
```

## L4-Wissensbasis: WORM und Fortschritt

```sh
python src/skyos/progress_tracker.py summary
python src/skyos/progress_tracker.py update 0 --percent 100 --note "Setup abgeschlossen"
python src/skyos/security_agent.py scan --text "Kontakt test@example.com"
python src/scripts/seal_docs.py --verify
python app.py --host 127.0.0.1 --port 8080
```

Die L4-Dateien liegen unter `data/L4_organized/` (`worm_ledger.jsonl`,
`seal.json`, `progress_tracker.db`). Die Hash-Kette ist append-only; das
Siegel wird mit `python src/scripts/seal_docs.py` erneuert.

## REST und Webhooks

[Einrichtung und Datenübertragung](docs/resthooks.md) mit begrenzter SQLite-Warteschlange und signierten HTTPS-Aufrufen. Standardmäßig deaktiviert.

## SkyOS MCP-Gateway

VS Code und andere MCP-Clients verbinden sich mit dem SkyOS-eigenen Gateway
`src/MCP/mcp_server.py`. Es stellt lesende Tools fuer Status, Komponenten, Fortschritt,
Security-Pruefung, WORM-Verifikation und Dokument-Siegel bereit. Nach Bestätigung kann die Schnittstellenprüfung einen [Statusbericht einreihen](docs/resthooks.md#mcpreport).

## Deployment

```sh
docker compose -f docker-compose-v2.yml config
docker build -f Dockerfile.distroless -t skyos-core:local .
docker compose -f docker-compose-v2.yml run --rm checks
```

Das FastMCP-Gateway benötigt das optionale Extra `mcp`. Mit `uv run --extra mcp python src/MCP/mcp_server.py` lässt es sich lokal starten. Der Python-Kern bleibt ohne Zusatzpakete nutzbar.

## Gemma 3 über USB (Android)

Auf dem eigenen Rechner Ollama starten und `ollama pull gemma3` ausführen.
Die Python-CLI nutzt bei lokalem Ollama ohne Modellangabe gemma3.
SKYOS_MODEL hat Vorrang. Bei anderen Endpunkten das Modell explizit setzen.

1. Android-App aus diesem Branch in Android Studio auf dem Handy installieren.
2. USB-Debugging nur für den eigenen Rechner bestätigen. Mit `adb devices` prüfen.
3. `adb reverse tcp:11434 tcp:11434` am Rechner ausführen.
4. In SkyOS eine Frage senden. Jede Anfrage geht einzeln direkt an Ollama,
   ohne Python-Orchestrator oder Chatverlauf. Gemma läuft auf dem Rechner.
5. Danach `adb reverse --remove tcp:11434` ausführen und USB-Debugging abschalten.

Während der Weiterleitung können auch andere Apps auf dem Gerät die lokale
Ollama-API erreichen. Nur auf einem vertrauenswürdigen Gerät verwenden.
Kein Port im WLAN erforderlich.
