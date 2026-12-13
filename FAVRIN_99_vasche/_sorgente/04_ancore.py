# -*- coding: utf-8 -*-
"""Base delle offerte di vasca a coclea con prezzo (ancore per il prezzo da offerta simile).

Dalle righe d'offerta del volume 89: righe di vasca (testo_vs.e_vasca), una vasca sola (N°01), con prezzo in euro,
ultima revisione dell'offerta, 2018-2026. Destinatario dalle testate del volume 89.
Uscita: dati\\ancore_vs.csv (parametri letti dal testo, prezzo, cliente). Il costo lo ricalcola il configuratore.
Uso: py -3 -I 04_ancore.py
"""
import csv
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
FAV = os.path.dirname(BASE)
sys.path.insert(0, QUI)
import testo_vs  # noqa: E402

B89 = os.path.join(FAV, "FAVRIN_89_base_offerte", "base")
OUT = os.path.join(BASE, "dati", "ancore_vs.csv")


def f(x):
    try:
        return float(str(x).replace(",", ".")) if x not in (None, "") else None
    except ValueError:
        return None


def main():
    csv.field_size_limit(10 ** 8)
    test = {}
    with open(os.path.join(B89, "offerte_testate.csv"), encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            test[r["percorso"]] = r
    out = []
    with open(os.path.join(B89, "righe_offerte.csv"), encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if int(r["anno"] or 0) < 2018 or r["opzione"] not in ("0", ""):
                continue
            t = test.get(r["percorso"])
            if not t or t.get("e_ultima_revisione") != "1" or (t.get("valuta") or "EUR") != "EUR":
                continue
            d = r["descrizione"]
            if not testo_vs.e_vasca(d):
                continue
            m = re.match(r"\s*n°\s*0?(\d+)", d, re.I)
            if m and int(m.group(1)) != 1:
                continue
            pz = f(r["prezzo_eur"])
            if not pz or pz < 3000:
                continue
            p = testo_vs.leggi(d)
            if not p["L"] or not p["W"] or not p.get("H_opp") or p["n_coclee"] > 2:
                continue
            out.append({"anno": r["anno"], "numero_offerta": r["numero_offerta"], "riga_n": r["riga_n"], "percorso": r["percorso"],
                        "cliente": (t.get("destinatario_nome") or "").strip(), "prezzo": pz, "tipo_prezzo": r["tipo_prezzo"],
                        "L": p["L"], "W": p["W"], "H_opp": p["H_opp"], "H_sc": p["H_sc"], "n_coclee": p["n_coclee"],
                        "parametri": json.dumps(p, ensure_ascii=False)})
    with open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), delimiter=";")
        w.writeheader()
        w.writerows(out)
    print("ancore:", len(out), "->", OUT)


if __name__ == "__main__":
    main()
