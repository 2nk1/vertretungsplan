# Vertretungsplan AEG Neubrandenburg

Zeigt den Vertretungsplan (stundenplan24.de / Indiware mobil) für ausgewählte Klassen als GitHub-Pages-Seite.
Eine GitHub Action holt den Plan an Schultagen alle 15 Minuten und abends stündlich ab.

## Einrichtung

1. **Secrets** anlegen: *Settings → Secrets and variables → Actions → Secrets → New repository secret*
   - `SP24_SCHULNUMMER` – die 8-stellige Nummer aus der stundenplan24-Adresse
   - `SP24_BENUTZER` – Benutzername (meist `schueler`)
   - `SP24_PASSWORT` – Passwort
2. **Variable** anlegen: gleiche Seite, Tab *Variables*
   - `KLASSEN` – z. B. `7a,10b`
3. **Pages** aktivieren: *Settings → Pages → Source: GitHub Actions*
4. *Actions → Vertretungsplan aktualisieren → Run workflow*

Ohne `KLASSEN` zeigt die Seite eine Liste aller Klassen im Plan an.

Lokal testen: `SP24_SCHULNUMMER=… SP24_PASSWORT=… KLASSEN=7a,10b python scripts/fetch.py` und dann `site/` mit einem Webserver öffnen.
