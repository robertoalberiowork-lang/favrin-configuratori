# -*- coding: utf-8 -*-
"""Cerca nell'indice testi del volume 88 (testi.sqlite) i codici NU e le tavole NU-MAC.

    py -3 -I _sorgente\\02_cerca_testi_nu.py

Uscita: dati\\testi_nu_codici.csv (codice, contesto, file) e dati\\testi_nu_mac.csv (file con 'NU-MAC').
"""
import csv
import os
import re
import sqlite3

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
ARCH = os.path.dirname(VOL)
DB = os.path.join(ARCH, "FAVRIN_88_indice_archivio", "dati", "testi.sqlite")
OUT = os.path.join(VOL, "dati")

RX = re.compile(r"\bNU\s?-\s?0\s?\d{3}(?:\s?-\s?R\s?\d)?\b|\bNU\s?-\s?MAC\s?-\s?0\s?\d{3}\b|\b9003[A-Z]{1,2}\b|\bTFV9003[A-Z]\b")


def main():
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    cur = con.cursor()
    cols = [r[1] for r in cur.execute("PRAGMA table_info(doc)")]
    print("colonne doc:", cols)
    righe, mac = [], []
    for did, perc, testo in cur.execute("SELECT d.id, d.percorso, t.testo FROM doc d JOIN testi t ON t.rowid = d.id"):
        if not testo:
            continue
        if "NU" not in testo and "9003" not in testo:
            continue
        trov = list(RX.finditer(testo))
        if not trov:
            continue
        if any("MAC" in m.group(0) for m in trov):
            mac.append([perc, " ".join(sorted({re.sub(r"\s", "", m.group(0)) for m in trov if "MAC" in m.group(0)}))])
        for m in trov:
            a, b = max(0, m.start() - 60), min(len(testo), m.end() + 90)
            righe.append([re.sub(r"\s", "", m.group(0)), re.sub(r"\s+", " ", testo[a:b]), perc])
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "testi_nu_codici.csv"), "w", encoding="utf-8-sig", newline="") as h:
        w = csv.writer(h, delimiter=";")
        w.writerow(["codice", "contesto", "file"])
        w.writerows(righe)
    with open(os.path.join(OUT, "testi_nu_mac.csv"), "w", encoding="utf-8-sig", newline="") as h:
        w = csv.writer(h, delimiter=";")
        w.writerow(["file", "tavole"])
        w.writerows(mac)
    cod = {}
    for c, _x, p in righe:
        cod.setdefault(c, set()).add(p)
    print(len(righe), "citazioni,", len(cod), "codici,", len(mac), "file con NU-MAC")
    for c in sorted(cod):
        print(c, len(cod[c]), sorted(cod[c])[:3])


if __name__ == "__main__":
    main()
