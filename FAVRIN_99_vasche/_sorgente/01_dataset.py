# -*- coding: utf-8 -*-
"""FAVRIN_99 passo 1: una riga per stampa Onda di vasca (commessa finta 3523) con le misure lette dal testo d'offerta.

    py -3 -I 01_dataset.py

Legge:  FAVRIN_92_redesign_materiali\\dati\\commesse_testate.csv e commesse_righe.csv (stampe Onda),
        FAVRIN_89_base_offerte\\base\\righe_offerte.csv (testi d'offerta).
Scrive: dati\\stampe_vs.csv (una stampa per riga) e dati\\righe_vs.csv (righe articolo delle stesse stampe).
"""
import csv
import os
import re
import sys
from collections import defaultdict

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
FAV = os.path.dirname(BASE)
sys.path.insert(0, QUI)
import testo_vs  # noqa: E402

D92 = os.path.join(FAV, "FAVRIN_92_redesign_materiali", "dati")
RIGHE_OFF = os.path.join(FAV, "FAVRIN_89_base_offerte", "base", "righe_offerte.csv")
DATI = os.path.join(BASE, "dati")


def f(x):
    try:
        return float(str(x).replace(".", "").replace(",", ".")) if re.search(r"\d\.\d{3},", str(x)) else float(str(x).replace(",", "."))
    except Exception:  # noqa: BLE001
        return None


def main():
    csv.field_size_limit(10 ** 8)
    T = list(csv.DictReader(open(os.path.join(D92, "commesse_testate.csv"), encoding="utf-8-sig"), delimiter=";"))
    R = list(csv.DictReader(open(os.path.join(D92, "commesse_righe.csv"), encoding="utf-8-sig"), delimiter=";"))
    per_file = defaultdict(list)
    for r in R:
        per_file[r["file"]].append(r)
    esclusi = re.compile(r"MOSTO|RIPARAZ|AGGIUNTA|SERVIZI|PIEGHEVOLE|INCLINATA|NO RULLI", re.I)
    stampe = []
    for t in T:
        c = t["commento"].upper()
        if not re.search(r"\bVS|VASC", c) or not t["offerta"]:
            continue
        if esclusi.search(c) or esclusi.search(os.path.basename(t["file"])):
            continue
        rr = [r for r in per_file[t["file"]] if r["codice"]]
        if len(rr) < 8:
            continue
        tot = sum(f(r["totale"]) or 0 for r in rr)
        m = re.search(r"VS[S_\- ]*(\d{2,3})", c)
        num = int(m.group(1)) if m else None
        stampe.append({"offerta": t["offerta"], "anno": t["anno"], "file": t["file"], "commento": t["commento"], "vss_num": num,
                       "bicoclea_commento": "BIC" in c, "tot_stampa": round(tot, 2), "n_righe": len(rr),
                       "servizi": round(sum(f(r["totale"]) or 0 for r in rr if r["codice"] == "SERVIZIO"), 2)})
    # testi d'offerta
    voci = defaultdict(list)
    serve = {s["offerta"] for s in stampe}
    with open(RIGHE_OFF, encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if r["numero_offerta"] in serve and r["opzione"] in ("0", "") and testo_vs.e_vasca(r["descrizione"]):
                voci[r["numero_offerta"]].append(r)
    out = []
    for s in stampe:
        cand = voci.get(s["offerta"], [])
        m = re.search(r"\\R(\d)\\", s["file"], re.I)
        rev = m.group(1) if m else None
        best, score_b = None, None
        for v in cand:
            p = testo_vs.leggi(v["descrizione"])
            sc = 0
            if s["vss_num"] and p["L"]:
                sc -= abs(p["L"] / 100 - s["vss_num"]) * 10
            if rev is not None:
                sc += 5 if (v["revisione"] or "0") == rev else 0
            else:
                sc += 2 if (v["revisione"] or "0") in ("0", "") else 0
            if s["bicoclea_commento"] and p["n_coclee"] == 2:
                sc += 3
            if score_b is None or sc > score_b:
                best, score_b = (v, p), sc
        row = dict(s)
        if best:
            v, p = best
            row.update({k: p[k] for k in p})
            row["prezzo_offerta"] = f(v["prezzo_eur"])
            row["tipo_prezzo"] = v["tipo_prezzo"]
            row["rev_offerta"] = v["revisione"]
            row["percorso_offerta"] = v["percorso"]
            row["testo"] = v["descrizione"][:3000]
            row["match_L"] = (abs(p["L"] / 100 - s["vss_num"]) <= 2) if (p["L"] and s["vss_num"]) else None
            if s["bicoclea_commento"]:
                row["n_coclee"] = 2
        out.append(row)
    campi = []
    for r in out:
        for k in r:
            if k not in campi:
                campi.append(k)
    os.makedirs(DATI, exist_ok=True)
    with open(os.path.join(DATI, "stampe_vs.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campi, delimiter=";")
        w.writeheader()
        w.writerows(out)
    files = {s["file"] for s in out}
    with open(os.path.join(DATI, "righe_vs.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["file", "offerta", "anno", "codice", "descrizione", "um", "qta", "prezzo_unit", "totale", "provenienza"])
        for s in out:
            for r in per_file[s["file"]]:
                if r["codice"]:
                    w.writerow([s["file"], s["offerta"], s["anno"], r["codice"], r["descrizione"], r["um"], r["qta"], r["prezzo_unit"], r["totale"], r["provenienza"]])
    con = [r for r in out if r.get("L")]
    print("stampe vasca:", len(out), "con testo d'offerta:", len(con), "con L coerente alla sigla:", sum(1 for r in con if r.get("match_L")),
          "con prezzo:", sum(1 for r in con if r.get("prezzo_offerta")))


if __name__ == "__main__":
    main()
