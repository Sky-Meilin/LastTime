# SkyOS-Chore

[Die statische Sky-Meilin-Seite](../index.html) lässt sich aus dem Stamm von
Sky-OS mit `python -m http.server 8000 --bind 127.0.0.1 --directory SkyOS-Chore`
unter http://127.0.0.1:8000/ prüfen. Der Server stellt das gesamte Teilverzeichnis
bereit. Nur lokal verwenden und mit Strg+C beenden.

Änderungen an dieser HTML-Datei aktualisieren die WordPress-Website nicht.
Der Android-Client liegt separat in [composeApp](../../composeApp/src/androidMain/).

[Manifest](../skyos_manifest.json) und [Modulspezifikation](../master_spec.yaml)
beschreiben die technische Umgebung. Die Prüfungen starten im Repository-Stamm.
