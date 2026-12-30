# Lokale SkyOS-Integration

VS Code bietet den bisherigen Server unter skyos und das Agency-Gateway unter skyos-agency an. Letzteres nutzt Python ab 3.10 aus dem Suchpfad und benötigt keine zusätzlichen Pakete.

Im Stamm des Repositories prüfen diese Befehle die Integration.

    python -B -m unittest discover -s Agency-Level-Up/tests -v
    python -B Agency-Level-Up/src/scripts/check.py
    npm test

SkyOS/START.html prüft den ausgewählten Repository-Ordner. Die Wissensdatenbank liegt unter docs. Die Laufzeitübersicht zeigt zusätzlich optionale lokale Komponenten wie my-app, .expo und die Windows-Umgebung .venv an.

Ohne lokale Sicherheitsrichtlinie unter Sicherheitsrichtlinien/skyos_security/governance_policy.json sperrt das Agency-Gateway das Anlegen und Ändern von Aufgaben. Private Zustandsdaten und lokale Freigaben gehören nicht ins Repository.
