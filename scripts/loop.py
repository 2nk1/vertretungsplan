#!/usr/bin/env python3
"""Läuft als lange GitHub Action und ruft den Plan zu festen Zeiten ab.

GitHub führt geplante (cron) Läufe oft stark verspätet oder gar nicht aus.
Darum startet die Action früh am Morgen und wartet selbst bis zu den Zeitpunkten:
  Mo–Fr 05:00–07:45 alle 15 Minuten, danach stündlich bis 22:00
  So    stündlich 05:00–22:00 (Plan für Montag)
Kurz vor dem 6-Stunden-Limit startet sich die Action selbst neu.
"""
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.request
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Berlin")
MAX_LAUFZEIT = dt.timedelta(hours=5, minutes=40)


def slots(tag):
    if tag.weekday() == 5:  # Samstag
        return []
    zeiten = []
    if tag.weekday() <= 4:
        zeiten += [dt.time(h, m) for h in (5, 6, 7) for m in (0, 15, 30, 45)]
        zeiten += [dt.time(h) for h in range(8, 23)]
    else:
        zeiten += [dt.time(h) for h in range(5, 23)]
    return [dt.datetime.combine(tag, t, TZ) for t in zeiten]


def naechster_slot(jetzt, erledigt=None):
    for s in slots(jetzt.date()):
        if s >= jetzt - dt.timedelta(seconds=30) and (erledigt is None or s > erledigt):
            return s
    return None


def sich_neu_starten():
    repo, token = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
    url = f"https://api.github.com/repos/{repo}/actions/workflows/loop.yml/dispatches"
    req = urllib.request.Request(url, method="POST", data=json.dumps({"ref": "main"}).encode(), headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    urllib.request.urlopen(req, timeout=30)
    print("Neustart ausgelöst.")


def abrufen():
    # neuesten Stand von main holen (Skripte/Seite können sich geändert haben)
    subprocess.run(["git", "pull", "-q", "--ff-only"], check=False)
    subprocess.run([sys.executable, "scripts/fetch.py"], check=False)
    subprocess.run(["bash", "scripts/publish.sh"], check=False)


def main():
    start = dt.datetime.now(TZ)
    erledigt = None
    while True:
        jetzt = dt.datetime.now(TZ)
        slot = naechster_slot(jetzt, erledigt)
        if slot is None:
            print("Für heute keine Abrufe mehr – Ende.")
            return
        if slot > start + MAX_LAUFZEIT:
            sich_neu_starten()
            return
        warten = (slot - jetzt).total_seconds()
        if warten > 0:
            print(f"Warte bis {slot:%H:%M} …", flush=True)
            time.sleep(warten)
        print(f"Abruf {dt.datetime.now(TZ):%H:%M:%S}", flush=True)
        abrufen()
        erledigt = slot


if __name__ == "__main__":
    main()
