# -*- coding: utf-8 -*-
"""Raccoglie dai testi CAD del volume 91 tutte le tabelle SolidWorks che parlano di NU (distinte di kit e di macchina).

    py -3 -I _sorgente\\01_tabelle_cad_nu.py

Uscite in dati\\:
  tabelle_cad_nu.json   tabelle distinte (per contenuto), con file e offerte in cui compaiono e se sono visibili
  codici_cad_nu.csv     coppie codice-descrizione trovate nelle tabelle (per cercare i kit 300 e 700)
"""
import csv
import glob
import hashlib
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
ARCH = os.path.dirname(VOL)
CAD = os.path.join(ARCH, "FAVRIN_91_componenti_acquisti", "cad_testi")
OUT = os.path.join(VOL, "dati")

RX_OFF = re.compile(r"(\d{3})[-_](\d{2})")


def offerta(percorso):
    m = None
    for m in RX_OFF.finditer(percorso):
        pass
    return "%s-%s" % (m.group(1), m.group(2)) if m else ""


def main():
    tab = {}
    coppie = {}
    for f in glob.glob(os.path.join(CAD, "*.json")):
        with open(f, encoding="utf-8") as h:
            j = json.load(h)
        for t in j.get("tabelle") or []:
            righe = t.get("righe") or []
            testo = json.dumps(righe, ensure_ascii=False)
            if "NU" not in testo.upper():
                continue
            k = hashlib.md5(testo.encode("utf-8")).hexdigest()[:12]
            e = tab.setdefault(k, {"id": k, "intestazione": righe[0] if righe else [], "righe": righe, "file": [], "offerte": set(),
                                   "visibile_in": []})
            e["file"].append(j["percorso"])
            e["offerte"].add(offerta(j["percorso"]))
            if t.get("visibile"):
                e["visibile_in"].append(j["percorso"])
            for r in righe[1:]:
                if len(r) >= 3 and r[0]:
                    c = r[0].strip().upper()
                    d = (r[2] if len(r) > 2 else "").strip()
                    cp = coppie.setdefault((c, d), {"codice": c, "descrizione": d, "rev": set(), "tabelle": set(), "file": 0})
                    if len(r) > 1:
                        cp["rev"].add(r[1])
                    cp["tabelle"].add(k)
                    cp["file"] += 1
    os.makedirs(OUT, exist_ok=True)
    lista = sorted(tab.values(), key=lambda e: -len(e["file"]))
    for e in lista:
        e["offerte"] = sorted(x for x in e["offerte"] if x)
        e["n_file"] = len(e["file"])
    with open(os.path.join(OUT, "tabelle_cad_nu.json"), "w", encoding="utf-8") as h:
        json.dump(lista, h, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "codici_cad_nu.csv"), "w", encoding="utf-8-sig", newline="") as h:
        w = csv.writer(h, delimiter=";")
        w.writerow(["codice", "descrizione", "revisioni", "n_tabelle", "n_file"])
        for cp in sorted(coppie.values(), key=lambda c: c["codice"]):
            w.writerow([cp["codice"], cp["descrizione"], " ".join(sorted(cp["rev"])), len(cp["tabelle"]), cp["file"]])
    print(len(lista), "tabelle NU distinte;", len(coppie), "coppie codice-descrizione")
    for e in lista:
        print(e["id"], e["n_file"], "file,", len(e["visibile_in"]), "visibili,", len(e["righe"]), "righe |", " | ".join(e["intestazione"])[:120],
              "| offerte:", ", ".join(e["offerte"][:6]))


if __name__ == "__main__":
    main()
