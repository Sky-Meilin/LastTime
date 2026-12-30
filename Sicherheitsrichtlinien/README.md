# SkyOS – Sicherheitsagentur

## Auftrag und Geltungsbereich

SkyOS wird als Local-First-Plattform für defensive digitale Sicherheit,
Informationsschutz, Audits und nachvollziehbare Wiederherstellung ausgerichtet.
Bestehende Teilprojekte und technische Pfade bleiben erhalten. Die
maschinenlesbare organisatorische Zuordnung steht unter `securityAgency` im
[SkyOS-Manifest](../skyos_manifest.json).

## Organisation

| Bereich | Verantwortung | Vorhandene technische Basis |
| --- | --- | --- |
| Leitung, Governance und Freigabe | Aufträge, Zuständigkeit, menschliche Freigabe | Orchestrator, Rollen-Agenten, Progress-Tracker |
| Informationsschutz und Datenschutz | Erkennung sensibler Daten und Zugangsdaten, kontrollierte Befehle | Security-Agent, Sicherheitsrichtlinie |
| Sicherheitsbetrieb und Schnittstellen | Statusprüfung, kontrollierte lokale Anbindungen | MCP-Gateway, Agent-Bridge, HTTP-App |
| Digitale Forensik und Nachweisführung | Dokumentierte Aufnahme, Hash-Prüfung, Review | Ledger, Dokument-Siegel, Vier-Stufen-Labor |
| Risiko, Compliance und KRITIS-Dokumentation | Interne Regelprüfung und Dokumentation | BOS/KRITIS-Validator, Wissensbasis |
| Qualitätssicherung und Wiederherstellung | Reproduzierbare Prüfungen, Fehlermeldungen, kontrollierte Korrektur | Test-Suite, Gesamtprüfung, Orchestrator |

## Auftragsablauf

1. SEARCH – Auftrag und zulässigen Prüfbereich erfassen.
2. RESOLVE – Zuständigkeit, vorhandene Nachweise und Anforderungen klären.
3. PREVIEW – Geplante Änderungen, Auswirkungen und Prüfkriterien dokumentieren.
4. HUMAN-GATE – Änderungen erst nach menschlicher Freigabe.
5. EXECUTE – Nur freigegebene defensive Maßnahmen im autorisierten Umfang.
6. VERIFY/RECOVER – Ergebnis prüfen, Abweichungen protokollieren und kontrolliert wiederherstellen.

## Schutzmodell (Zielarchitektur)

- L1: freigegebene Oberfläche und öffentliche Metadaten.
- L2: kontrollierte Orchestrierung, Sicherheitsprüfung und Schnittstellen.
- L3: geschützte interne Logik, Nachweise und Daten. Vertrauliche Kundendaten,
  Zugangsdaten und proprietäre Prompts verbleiben außerhalb des öffentlichen
  Repositorys.

Die L1–L3-Schichten sind logische Schutzgrenzen; der bestehende Ordner
`data/L4_organized/` bleibt unverändert. Ein Verzeichnisname wie
`private-docs` oder `private_docs` ist **kein Zugriffsschutz**. Das Profil
legt die Zielregeln fest, setzt aber weder Netzwerkisolation noch
Dateiberechtigungen zur Laufzeit durch.

## Sicherheitsregeln

- Local First, externe Zugriffe standardmäßig untersagt; begründete Freigaben
  müssen separat eingerichtet werden.
- Ausschließlich autorisierte Prüfung und Bearbeitung.
- Keine Geheimnisse im Code, Protokoll oder öffentlichen Repository.
- Freigaben, nachvollziehbare Änderungen und grüne Tests vor Integration.
- Hash-Ketten und interne Prüfbescheinigungen sind technische Nachweise,
  keine unabhängige Zertifizierung oder Garantie der Unveränderbarkeit.

## Bestehende Dateien

| Datei | Zweck |
| --- | --- |
| [security_policy.json](security_policy.json) | Maschinenlesbare Regeln und Checks |
| [modules_registry.json](modules_registry.json) | Bestehendes Modulregister (separat vom Agenturprofil) |
| [api_hooks.py](api_hooks.py) | Hook-Kette für interne API-Aufrufe |
| [airgap_bridge_violation.py](airgap_bridge_violation.py) | Prüfung der Airgap-Allowlist |
| [kritis_csv_saitizer.py](kritis_csv_saitizer.py) | CSV-Bereinigung für KRITIS-Importe |

## Verifikation und offene Aufgaben

Die [Projektprüfungen](../tests/) prüfen auch die referenzierten Pfade und
verbindlichen Zielregeln des Agenturprofils. [GitHub Actions](https://github.com/SkyMeilin/Sky-OS-the-Chore/actions)
führt die automatisierten Prüfungen aus.

Noch zu verifizieren: tatsächliche Laufzeitdurchsetzung der Schutzschichten,
Berechtigungen, Netzgrenzen, Abdeckung der Sicherheitsprüfungen und
Wiederherstellungstests. Das Profil allein bestätigt keine produktive
Betriebsbereitschaft oder regulatorische Konformität.
