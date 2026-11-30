#!/usr/bin/env python3
"""Lädt den Vertretungsplan (Indiware mobil) von stundenplan24.de,
filtert auf die gewünschten Klassen und schreibt site/data.json.

Umgebungsvariablen (in GitHub als Secrets / Variables hinterlegt):
  SP24_SCHULNUMMER  8-stellige Schulnummer
  SP24_BENUTZER     Benutzername (meist "schueler")
  SP24_PASSWORT     Passwort
  KLASSEN           z. B. "7a,10b"  (leer = nur Klassenliste ausgeben)
"""
import base64
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Berlin")
BASE = "https://www.stundenplan24.de/{sn}/mobil/mobdaten/{file}"
OUT = Path(__file__).resolve().parent.parent / "site" / "data.json"
TAGE_VORAUS = 7  # wie viele Kalendertage ab heute geprüft werden


def text(el, tag):
    child = el.find(tag)
    return (child.text or "").strip() if child is not None and child.text else ""


def changed(el, tag):
    child = el.find(tag)
    return child is not None and any(k.endswith("Ae") for k in child.attrib)


def parse_plan(xml_bytes, klassen):
    root = ET.fromstring(xml_bytes)
    kopf = root.find("Kopf")
    plan = {
        "datum": text(kopf, "DatumPlan") if kopf is not None else "",
        "stand": text(kopf, "zeitstempel") if kopf is not None else "",
        "zusatzinfo": [z.text.strip() for z in root.iter("ZiZeile") if z.text and z.text.strip()],
        "klassen": {},
    }
    alle = []
    wanted = {k.lower() for k in klassen}
    for kl in root.iter("Kl"):
        kurz = text(kl, "Kurz")
        if not kurz:
            continue
        alle.append(kurz)
        if kurz.lower() not in wanted:
            continue
        stunden = []
        pl = kl.find("Pl")
        for std in (pl.iter("Std") if pl is not None else []):
            fach = text(std, "Fa")
            stunden.append({
                "stunde": text(std, "St"),
                "beginn": text(std, "Beginn"),
                "ende": text(std, "Ende"),
                "fach": fach,
                "lehrer": text(std, "Le"),
                "raum": text(std, "Ra"),
                "info": text(std, "If"),
                "fach_ae": changed(std, "Fa"),
                "lehrer_ae": changed(std, "Le"),
                "raum_ae": changed(std, "Ra"),
                "ausfall": fach == "---" or "fällt aus" in text(std, "If").lower(),
            })
        plan["klassen"][kurz] = stunden
    return plan, alle


def fetch(sn, user, pw, filename):
    url = BASE.format(sn=sn, file=filename)
    token = base64.b64encode(f"{user}:{pw}".encode()).decode()
    req = urllib.request.Request(url, headers={
        "Authorization": f"Basic {token}",
        "User-Agent": "vertretungsplan-github-pages",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        if e.code == 401:
            raise PermissionError("Login fehlgeschlagen (401) – Schulnummer, Benutzer oder Passwort prüfen.")
        raise


def fehler(msg):
    """Fehler in data.json schreiben, damit die Seite ihn anzeigt."""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"fehler": msg, "abgerufen": dt.datetime.now(TZ).isoformat(timespec="minutes"),
                               "gewaehlt": [], "alle_klassen": [], "tage": []}, ensure_ascii=False), encoding="utf-8")
    sys.exit(msg)


def main():
    sn = os.environ.get("SP24_SCHULNUMMER", "").strip()
    user = os.environ.get("SP24_BENUTZER", "schueler").strip() or "schueler"
    pw = os.environ.get("SP24_PASSWORT", "")
    klassen = [k.strip() for k in os.environ.get("KLASSEN", "").split(",") if k.strip()]
    if not sn or not pw:
        fehler("Zugangsdaten fehlen: Secrets SP24_SCHULNUMMER und SP24_PASSWORT im Repo eintragen.")

    heute = dt.datetime.now(TZ).date()
    tage, alle_klassen = [], set()
    for i in range(TAGE_VORAUS):
        d = heute + dt.timedelta(days=i)
        if d.weekday() >= 5:
            continue
        data = fetch(sn, user, pw, f"PlanKl{d:%Y%m%d}.xml")
        if data is None:
            continue
        plan, alle = parse_plan(data, klassen)
        plan["iso"] = d.isoformat()
        alle_klassen.update(alle)
        tage.append(plan)

    if not tage:  # Fallback: aktuellster Plan
        data = fetch(sn, user, pw, "Klassen.xml")
        if data:
            plan, alle = parse_plan(data, klassen)
            plan["iso"] = None
            alle_klassen.update(alle)
            tage.append(plan)

    out = {
        "abgerufen": dt.datetime.now(TZ).isoformat(timespec="minutes"),
        "gewaehlt": klassen,
        "alle_klassen": sorted(alle_klassen, key=lambda s: (len(s), s)),
        "tage": tage,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(tage)} Plan-Tag(e) gespeichert, Klassen: {klassen or '(keine gewählt)'}")


if __name__ == "__main__":
    try:
        main()
    except PermissionError as e:
        fehler(str(e))
    except Exception as e:  # Netzwerk, XML usw.
        fehler(f"Abruf fehlgeschlagen: {e}")
