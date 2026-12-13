# -*- coding: utf-8 -*-
"""Censimento delle tavole NU-MAC (SolidWorks) nei CAD (volume 91) e nei PDF (volume 88), con i dati scritti sulla tavola.

    py -3 -I _sorgente\\03_tavole_nu_mac.py

Per ogni file: tavola, revisione, titolo "NASTRO UVA W x I", motore, riduttore, quadro, cilindro, pompa, angoli, data.
Uscite: dati\\tavole_nu_mac.csv (un file per riga) e dati\\tavole_nu_mac.json (una tavola per voce, il dato piu' recente).
"""
import csv
import glob
import json
import os
import re
import sqlite3

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
ARCH = os.path.dirname(VOL)
CAD = os.path.join(ARCH, "FAVRIN_91_componenti_acquisti", "cad_testi")
DB = os.path.join(ARCH, "FAVRIN_88_indice_archivio", "dati", "testi.sqlite")
OUT = os.path.join(VOL, "dati")

R_TAV = re.compile(r"NU\s?-\s?MAC\s?-\s?0\s?(\d{3})(?:\s?-\s?R\s?(\d+))?")
R_TIT = re.compile(r"NASTRO\s+UVA\s+(\d{3})\s*[xX]\s*(\d{3,5})")
R_MOT = re.compile(r"M?E\s?IE\s?\d\s?-\s?(\d[,.]\d)\s?KW\s?-\s?PAM\s?(\d+)")
R_RID = re.compile(r"RID\s+NMRV_?P\s?(\d{3})\s?-\s?I\s?=\s?(\d+)\s?-\s?D\s?=\s?(\d+)")
R_QUA = re.compile(r"KLINGER\s+BORN\s+(\d+)\s+AMPERE")
R_CIL = re.compile(r"ALES\.?\s*(\d+)\s+STELO\s+(\d+)\s+CORSA\s+(\d+)")
R_POM = re.compile(r"PAM\s?-\s?T\s?(\d+)")
R_ANG = re.compile(r"(\d{2}[,.]\d{1,2})\s?°")
R_DATA = re.compile(r"\b(\d{2}/\d{2}/20\d{2})\b")


def leggi(testo):
    t = testo.replace("°", "°")
    d = {}
    m = R_TIT.search(t)
    if m:
        d["W"], d["I_titolo"] = int(m.group(1)), int(m.group(2))
        if d["I_titolo"] < 1000:
            d["I_titolo"] *= 10        # "300 x 250" = 2500 in qualche estrazione
    m = R_MOT.search(t)
    if m:
        d["kw"], d["pam"] = float(m.group(1).replace(",", ".")), "PAM" + m.group(2)
    m = R_RID.search(t)
    if m:
        d["riduttore"] = "NMRV_P%s I=%s D=%s" % m.groups()
    m = R_QUA.search(t)
    if m:
        d["quadro_A"] = int(m.group(1))
    m = R_CIL.search(t)
    if m:
        d["cilindro"] = "ALES %s STELO %s CORSA %s" % m.groups()
    m = R_POM.search(t)
    if m:
        d["pompa"] = "PAM-T%s" % m.group(1)
    ang = sorted({float(a.replace(",", ".")) for a in R_ANG.findall(t)})
    if ang:
        d["angoli"] = " ".join("%g" % a for a in ang)
    dd = R_DATA.findall(t)
    if dd:
        d["data"] = dd[0]
    return d


def main():
    righe = []
    for f in glob.glob(os.path.join(CAD, "*.json")):
        with open(f, encoding="utf-8") as h:
            j = json.load(h)
        testo = "\n".join(j.get("testi") or []) + "\n" + "\n".join(str(a) for a in (j.get("attrib") or []))
        nome = os.path.basename(j["percorso"])
        m = R_TAV.search(nome.upper()) or R_TAV.search(testo)
        if not m:
            continue
        d = leggi(testo)
        d.update({"tavola": "NU-MAC-0" + m.group(1), "rev_file": m.group(2) or "", "file": j["percorso"], "fonte": "CAD"})
        righe.append(d)
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    for perc, testo in con.execute("SELECT d.percorso, t.testo FROM doc d JOIN testi t ON t.rowid = d.id WHERE d.percorso LIKE '%.pdf'"):
        if not testo or "NASTRO UVA" not in testo:
            continue
        m = R_TAV.search(testo)
        if not m:
            continue
        d = leggi(testo)
        mm = R_TAV.search(os.path.basename(perc).upper())
        d.update({"tavola": "NU-MAC-0" + m.group(1), "rev_file": (mm.group(2) if mm and mm.group(2) else ""), "file": perc, "fonte": "PDF"})
        righe.append(d)
    campi = ["tavola", "rev_file", "W", "I_titolo", "kw", "pam", "riduttore", "quadro_A", "cilindro", "pompa", "angoli", "data", "fonte", "file"]
    os.makedirs(OUT, exist_ok=True)
    righe.sort(key=lambda r: (r["tavola"], r["file"]))
    with open(os.path.join(OUT, "tavole_nu_mac.csv"), "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=campi, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(righe)
    per = {}
    for r in righe:
        e = per.setdefault(r["tavola"], {"tavola": r["tavola"], "file": []})
        e["file"].append(r["file"])
        for k in campi:
            if k in r and r[k] not in ("", None) and k not in ("file",):
                if k == "rev_file":
                    e[k] = max(e.get(k, ""), r[k])
                else:
                    e.setdefault(k, r[k])
    with open(os.path.join(OUT, "tavole_nu_mac.json"), "w", encoding="utf-8") as h:
        json.dump(sorted(per.values(), key=lambda e: e["tavola"]), h, ensure_ascii=False, indent=1)
    for e in sorted(per.values(), key=lambda e: e["tavola"]):
        print(e["tavola"], "R" + e.get("rev_file", "?"), e.get("W"), e.get("I_titolo"), e.get("kw"), e.get("pam"), e.get("riduttore"),
              e.get("quadro_A"), e.get("cilindro"), e.get("pompa"), e.get("angoli"), e.get("data"), len(e["file"]), "file")


if __name__ == "__main__":
    main()
