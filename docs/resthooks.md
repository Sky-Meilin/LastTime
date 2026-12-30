# REST und Webhook-Versand

Der bestehende HTTP-Dienst nimmt JSON-Objekte entgegen. Ein separater
Worker-Thread in `python app.py` versendet sie nacheinander. Das entkoppelt
Annahme und Versand. Es verteilt keine Rechenjobs auf weitere Rechner.
Der Dienst ist unabhängig vom MCP-Router. Daten lösen keine MCP-Befehle aus.

## Aktivieren

Ohne `SKYOS_HOOK_ROUTES` bleiben die neuen Routen deaktiviert.
Die folgenden Werte über die Prozessumgebung bereitstellen. Keine Schlüssel
in Git oder im Client-Code speichern. Eine lokale .env wird nicht automatisch geladen.

- `SKYOS_HOOK_DB` ist der Pfad einer separaten SQLite-Datei in einem privaten,
  beschreibbaren, dauerhaften Verzeichnis außerhalb des Repositorys.
- `SKYOS_HOOK_TOKEN` ist ein zufälliges ASCII-Geheimnis mit mindestens 32 Zeichen.
  Es gewährt Zugriff auf alle konfigurierten Routen und den Ereignisstatus.
- `SKYOS_HOOK_ROUTES` enthält ein JSON-Objekt wie
  `{"report":{"url":"https://example.invalid/inbox","secret":"…"}}`.
  Beispieladresse ersetzen und je Empfänger ein eigenes, zufälliges Geheimnis
  mit mindestens 32 Zeichen hinterlegen. Nur freigegebene HTTPS-Ziele verwenden.

Lokal mit `python app.py --host 127.0.0.1 --port 8080` starten. Bei externem
Zugriff nur die beiden neuen Pfade über einen TLS-Proxy mit Ratenlimit freigeben.
Andere SkyOS-Endpunkte erhalten durch diese Erweiterung keinen Zugriffsschutz.

## Übertragen

```sh
curl -H "Authorization: Bearer $SKYOS_HOOK_TOKEN" -H "Content-Type: application/json" \
  -d '{"type":"report.ready","report_id":"demo-1"}' http://127.0.0.1:8080/api/v1/hooks/report
curl -H "Authorization: Bearer $SKYOS_HOOK_TOKEN" http://127.0.0.1:8080/api/v1/events/ID
```

202 bestätigt die dauerhafte Aufnahme. ID durch das Feld `id` ersetzen.
Statuswerte sind queued, sending, sent und failed. Maximal 64 KiB pro Objekt.
Bei 500 offenen Ereignissen antwortet die API mit 429, bei Datenbankfehlern
mit 503. Sender sollten mit Wartezeit erneut versuchen.

## Empfang

Der Empfänger prüft `X-SkyOS-Signature` gegen `sha256=` plus HMAC-SHA256
in Hex über die UTF-8-Bytes von `X-SkyOS-Time.X-SkyOS-Id.` (Headerwerte mit
Punkten) gefolgt vom unveränderten Body. Zeitstempel in Unix-Sekunden auf
Aktualität prüfen, Signaturen zeitkonstant vergleichen und IDs deduplizieren.
Eine erneute Einlieferung über REST erzeugt eine neue ID.

2xx bestätigt den Empfang. Bei Netzwerkfehlern, 408, 429 und 5xx gibt es
bis zu fünf Versuche mit 2, 4, 8 und 16 Sekunden Wartezeit. Keine Redirects.
Nach einem Abbruch können reservierte Aufträge nach 60 Sekunden erneut
zugestellt werden. Bei geänderter Zieladresse endet der Auftrag mit failed.
Das gilt auch bei fehlender Route, sobald der Worker wieder läuft.
Payloads liegen bis zum Abschluss unverschlüsselt in SQLite. Danach wird
das Body-Feld geleert, auch bei endgültigen Fehlern. Es gibt keine automatische
Wiederherstellung fehlgeschlagener Daten. Statusdaten werden bei der nächsten
Einlieferung nach 24 Stunden entfernt.

## MCPReport

Das Gateway und die HTTP-App müssen denselben absoluten Datenbankpfad und
dieselbe Routenkonfiguration nutzen. Die HTTP-App führt den Versand aus.
Bei getrennten Containern ein gemeinsames beschreibbares lokales Volume
einbinden und beiden Prozessen die Konfiguration bereitstellen. Die
Standard-Compose-Datei aktiviert keinen Versand.

Beispiel für `skyos_check_interfaces` mit einer eingerichteten Route `report`

```json
{"targets":["agency","security"],"webhook":"report"}
```

Der Client zeigt die Route, den Host und die Ziele zur Bestätigung an.
Bei Ablehnung laufen weder Prüfungen noch Versand. Ohne das Feld `webhook`
bleibt der Bericht lokal. Die Nachricht enthält nur den Ereignistyp
`skyos.interfaces.checked` und unter `targets` pro Ziel einen Wahrheitswert.
Auch fehlgeschlagene Prüfungen werden gemeldet.

`ok` beschreibt die Prüfung. `delivery.status` meldet getrennt `queued`,
`full` oder `unavailable`. Bei `queued` lässt sich mit `delivery.id` der
Versandstatus über die REST-API abfragen. Die Annahme ist keine Zustellbestätigung.
