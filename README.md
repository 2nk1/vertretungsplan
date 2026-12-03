# Vertretungsplan AEG Neubrandenburg

Zeigt den Vertretungsplan (stundenplan24.de / Indiware mobil) für ausgewählte Klassen als GitHub-Pages-Seite.
Eine GitHub Action läuft tagsüber durchgehend und holt den Plan Mo–Fr 5:00–7:45 alle 15 Minuten, sonst stündlich bis 22 Uhr (Sa nicht). Veröffentlicht wird über den Branch `gh-pages`.

## Einrichtung

1. **Secrets** anlegen: *Settings → Secrets and variables → Actions → Secrets → New repository secret*
   - `SP24_SCHULNUMMER` – die 8-stellige Nummer aus der stundenplan24-Adresse
   - `SP24_BENUTZER` – Benutzername (meist `schueler`)
   - `SP24_PASSWORT` – Passwort
2. **Variable** anlegen: gleiche Seite, Tab *Variables*
   - `KLASSEN` – z. B. `7a,10b`
3. **Pages** aktivieren: *Settings → Pages → Source: Deploy from a branch → `gh-pages` / `(root)`*
4. *Actions → Vertretungsplan aktualisieren → Run workflow*

Ohne `KLASSEN` zeigt die Seite eine Liste aller Klassen im Plan an.

Lokal testen: `SP24_SCHULNUMMER=… SP24_PASSWORT=… KLASSEN=7a,10b python scripts/fetch.py` und dann `site/` mit einem Webserver öffnen.
