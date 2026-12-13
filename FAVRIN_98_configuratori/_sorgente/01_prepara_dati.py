# -*- coding: utf-8 -*-
"""Prepara i dati che il pacchetto usa a runtime (si rilancia quando arrivano stampe o disegni nuovi).

    py -3 -I _sorgente\\01_prepara_dati.py

1. favrin_config\\dati\\anagrafica.csv: prezzi d'anagrafica per codice (stampe Onda dei volumi 90 e 92).
2. favrin_config\\dati\\viste_nu\\NU-MAC-00nn.npz + viste_nu.json: le viste SolidWorks dei nastri NU
   (DWG NU-MAC in _server_favrin) lette col lettore DWG del volume 81 e salvate come segmenti e testi.
3. favrin_config\\dati\\consuntivi.json: costi di commessa NU e coclee 2021-2026 (materiali, rapportini, servizi)
   dal volume 46, per le ore e per il confronto degli acquisti.
_server_favrin e i volumi sono letti e mai scritti.
"""
import csv
import json
import os
import re
import statistics
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
ARCH = os.path.dirname(VOL)
sys.path.insert(0, VOL)
sys.path.insert(0, os.path.join(ARCH, "FAVRIN_81_analisi_cad"))

from favrin_config import anagrafica  # noqa: E402

DATI = os.path.join(VOL, "favrin_config", "dati")


def viste_nu():
    import numpy as np
    import dwg_leggi as D
    import dwg_oggetti as O
    import disegna as G
    base = os.path.join(ARCH, "_server_favrin")
    trovati = {}
    for root, _ds, files in os.walk(base):
        for f in files:
            m = re.match(r"(NU-MAC-\d{4})-R(\d+)\.dwg$", f, re.I)
            if m:
                p = os.path.join(root, f)
                cod, rev = m.group(1).upper(), int(m.group(2))
                ver = open(p, "rb").read(6).decode("latin-1")
                chiave = (rev, ver)               # revisione piu' alta, poi formato piu' recente
                if cod not in trovati or chiave > trovati[cod][0]:
                    trovati[cod] = (chiave, p)
    out_dir = os.path.join(DATI, "viste_nu")
    os.makedirs(out_dir, exist_ok=True)
    meta = []
    for cod, ((rev, ver), p) in sorted(trovati.items()):
        dati = open(p, "rb").read()
        sez = D.sezioni_2004(dati) if ver in ("AC1018", "AC1024", "AC1027", "AC1032") else None
        mod = O.costruisci(dati, ver, sez)
        S, C, T = G.appiattisci(mod, "model")
        testi = [t for t in T if t[4]]
        den = next((t[4] for t in testi if re.match(r"NASTRO UVA \d+x\d+", t[4])), "")
        m = re.search(r"(\d{3})x(\d{4})", den)
        scala = next((re.search(r"1:\d+", t[4]).group(0) for t in testi if re.search(r"(^|SCALA\s*)1:\d+\s*$", t[4].strip())), "")
        if m:
            W, I = int(m.group(1)), int(m.group(2))
        else:                                     # senza denominazione: larghezza dalla quota W+11, interasse dalla coppia I-1000 / I
            q = {t[4].strip() for t in testi}
            W = next((w for w in (300, 500, 700) if str(w + 11) in q), None)
            I = next((i for i in range(7500, 2000, -500) if str(i) in q and str(i - 1000) in q), None)
            if not (W and I):
                print("salto", cod, "senza denominazione")
                continue
            print(cod, "misure dalle quote")
        np.savez_compressed(os.path.join(out_dir, cod + ".npz"), seg=np.asarray(S, dtype=np.float32),
                            col=np.asarray(C, dtype=np.int16))
        with open(os.path.join(out_dir, cod + "_testi.json"), "w", encoding="utf-8") as f:
            json.dump([[float(t[0]), float(t[1]), float(t[2]), float(t[3]), t[4], int(t[5])] for t in testi], f, ensure_ascii=False)
        ex = [float(S[:, [0, 2]].min()), float(S[:, [1, 3]].min()), float(S[:, [0, 2]].max()), float(S[:, [1, 3]].max())]
        meta.append({"codice": cod, "revisione": rev, "W": W, "I": I, "scala": scala, "file": os.path.relpath(p, ARCH),
                     "segmenti": int(len(S)), "estensione": ex})
        print(cod, "R%d" % rev, W, I, scala, len(S))
    with open(os.path.join(DATI, "viste_nu.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)


def consuntivi():
    path = os.path.join(ARCH, "FAVRIN_46_motore_analisi", "uscite", "vendite_ondaiq", "commesse.csv")
    pat = {"NU": re.compile(r"^\s*NU[ _-]?\d", re.I), "COC": re.compile(r"^\s*COC[ _-]?\d|COCLEA", re.I)}
    out = {}
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    for fam, p in pat.items():
        sel = [r for r in rows if int(r["anno"]) >= 2021 and p.search(r["descrizione"] or "") and float(r["venduto_eur"] or 0) > 0
               and "_" not in re.sub(r"^\s*\w+[ _-]?\d+", "", r["descrizione"] or "")[:1]]
        def med(k):
            v = [float(r[k] or 0) for r in sel if float(r[k] or 0) > 0]
            v.sort()
            if not v:
                return None
            return {"mediana": round(statistics.median(v), 1), "p25": round(v[len(v) // 4], 1), "p75": round(v[3 * len(v) // 4], 1), "n": len(v)}
        out[fam] = {"commesse": len(sel), "anni": "2021-2026", "materiali": med("costo_mov_eur"), "rapportini": med("costo_rap_eur"),
                    "servizi": med("costo_serv_eur"), "venduto": med("venduto_eur"),
                    "nota": "commesse ondaiQ con descrizione %s; costo_rap = lavoro registrato a rapportino" % fam}
        print(fam, out[fam])
    with open(os.path.join(DATI, "consuntivi.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    os.makedirs(DATI, exist_ok=True)
    print("anagrafica:", anagrafica.ricostruisci())
    consuntivi()
    viste_nu()
