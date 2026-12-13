# -*- coding: utf-8 -*-
"""Dati per la stima (parte 1 del volume 98): quante offerte NU e coclee, quante ordinate, quanti disegni,
quanto dura un disegno, quante revisioni, quanti conti Onda. Solo letture dei file dei volumi 89 e 90.

    py -3 -I _sorgente\\05_stima.py

Scrive stima\\stima_dati.json e stima\\stima_per_anno.csv.
"""
import csv
import json
import os
import statistics
from collections import defaultdict

import openpyxl

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
ARCH = os.path.dirname(VOL)
OUT = os.path.join(VOL, "stima")
BASE = os.path.join(ARCH, "FAVRIN_89_base_offerte", "uscite", "base_prezzi.csv")
XL90 = os.path.join(ARCH, "FAVRIN_90_ufficio_tecnico", "FAVRIN_90_ufficio_tecnico.xlsx")
RIGHE_ONDA = os.path.join(ARCH, "FAVRIN_90_ufficio_tecnico", "risultati", "onda_distinte_righe.csv")
FAM = ("NU", "COC")
ANNI = [str(a) for a in range(2020, 2027)]


def _f(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


def offerte():
    """Per famiglia e anno: offerte con almeno una voce, ordinate, macchine offerte, offerte con revisioni."""
    csv.field_size_limit(10 ** 9)
    off = defaultdict(lambda: {"rev": 0, "esito": "", "qta": 0.0, "fam": set(), "anno": ""})
    with open(BASE, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["sigla"] not in FAM or r["anno"] not in ANNI:
                continue
            k = r["numero_offerta"]
            o = off[k]
            o["anno"] = r["anno"]
            try:
                o["rev"] = max(o["rev"], int(r["revisione"] or 0))
            except ValueError:
                pass
            if r["e_ultima_revisione"] != "1":
                continue
            o["fam"].add(r["sigla"])
            o["esito"] = r["esito"] or o["esito"]
            if r["tipo_riga"] == "voce":
                o["qta"] += _f(r["quantita"]) or 1
    tab = {fa: {a: {"offerte": 0, "ordinate": 0, "macchine": 0, "con_revisione": 0, "rev_3_o_piu": 0} for a in ANNI} for fa in FAM}
    for o in off.values():
        for fa in o["fam"]:
            t = tab[fa][o["anno"]]
            t["offerte"] += 1
            t["ordinate"] += o["esito"] == "ordinata"
            t["macchine"] += round(o["qta"])
            t["con_revisione"] += o["rev"] >= 1
            t["rev_3_o_piu"] += o["rev"] >= 3
    return tab


def disegni():
    """Disegni NU e COC per anno (volume 90), offerte con disegno, durata della sessione di modifica (.bak contro .dwg)."""
    wb = openpyxl.load_workbook(XL90, read_only=True)
    ws = wb["Disegni"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    fam_di = {}
    tab = {fa: {a: {"disegni": 0, "offerte_con_disegno": set()} for a in ANNI} for fa in FAM}
    riuso = {fa: defaultdict(int) for fa in FAM}
    for r in it:
        d = dict(zip(h, r))
        fa = d.get("famiglia")
        if fa not in FAM or d.get("classe") not in ("favrin", "probabile favrin"):     # disegni di terzi fuori, come nel volume 90
            continue
        fam_di[(d.get("percorso") or "").lower()] = fa
        a = str(d.get("anno") or "")
        if a in ANNI:
            tab[fa][a]["disegni"] += 1
            tab[fa][a]["offerte_con_disegno"].add(d.get("offerta") or d.get("nome"))
        riuso[fa][d.get("grado_riuso") or "non classificato"] += 1
    ws = wb["Tempi"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    # Sessione per coppia .bak/.dwg (volume 90): tempo a file aperto (TDINDWG, conta anche il file aperto e fermo) fra il .bak e il .dwg.
    # Come nel volume 90 si tengono le sessioni fra 0 e 24 ore. "aggiunte" = stessa misura con il tetto a 8 ore (una giornata).
    ore = {fa: {"sessione": [], "aggiunte": []} for fa in FAM}
    tutte = {"sessione": [], "aggiunte": []}
    for r in it:
        d = dict(zip(h, r))
        fa = fam_di.get((d.get("dwg") or "").lower())
        s = _f(d.get("ore_sessione"))
        a = None
        if _f(d.get("ore_dwg")) is not None and _f(d.get("ore_bak")) is not None:
            a = _f(d.get("ore_dwg")) - _f(d.get("ore_bak"))
        for k, v in (("sessione", s), ("aggiunte", s if s is not None and s <= 8 else None)):
            if v is not None and 0 < v < 24:
                tutte[k].append(v)
                if fa:
                    ore[fa][k].append(v)
    ws = wb["Revisioni"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    rev = {fa: {"offerte": 0, "con_revisione": 0, "rev_3_o_piu": 0} for fa in FAM}
    for r in it:
        d = dict(zip(h, r))
        for fa in FAM:
            if fa in str(d.get("famiglie") or "").split(", ") or fa == str(d.get("famiglie") or ""):
                rev[fa]["offerte"] += 1
                rev[fa]["con_revisione"] += (d.get("rev_max") or 0) >= 1
                rev[fa]["rev_3_o_piu"] += (d.get("rev_max") or 0) >= 3

    def q(v):
        if not v:
            return None
        v = sorted(v)
        return {"n": len(v), "mediana": round(statistics.median(v), 2), "quartile_alto": round(v[int(len(v) * 0.75)], 2),
                "media": round(sum(v) / len(v), 2)}
    for fa in FAM:
        for a in ANNI:
            tab[fa][a]["offerte_con_disegno"] = len(tab[fa][a]["offerte_con_disegno"])
    return (tab, {fa: {k: q(v) for k, v in ore[fa].items()} for fa in FAM}, {k: q(v) for k, v in tutte.items()},
            rev, {fa: dict(riuso[fa]) for fa in FAM})


def conti_onda():
    """Stampe Onda d'offerta (commessa finta 3523) con un nastro NU o una coclea, per anno dell'offerta."""
    cod = defaultdict(set)
    with open(RIGHE_ONDA, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r.get("sezione", "articolo") != "articolo" or not (r["codice"] or "").strip():
                continue
            cod[(r["offerta"] or "").replace("-", "_")].add(r["codice"].strip().upper())
    tab = {fa: defaultdict(int) for fa in FAM}
    for off, cc in cod.items():
        anno = "20" + off[-2:] if off[-3:-2] == "_" and off[-2:].isdigit() else "?"
        vasca = any(c.startswith("VS") for c in cc)
        if any(c.startswith(("NU-0", "MC-T-")) for c in cc) and not vasca:
            tab["NU"][anno] += 1
        if any(c.startswith("C-") for c in cc) and not vasca:
            tab["COC"][anno] += 1
    return {fa: dict(sorted(tab[fa].items())) for fa in FAM}


def main():
    os.makedirs(OUT, exist_ok=True)
    off = offerte()
    dis, ore, ore_tutte, rev90, riuso = disegni()
    onda = conti_onda()
    righe = []
    for fa in FAM:
        for a in ANNI:
            righe.append(dict({"famiglia": fa, "anno": a}, **off[fa][a], **dis[fa][a], conti_onda=onda[fa].get(a, 0)))
    with open(os.path.join(OUT, "stima_per_anno.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(righe)
    ris = {"per_anno": righe, "ore_sessione_disegno": ore, "ore_sessione_tutti_i_disegni": ore_tutte,
           "revisioni_disegni_90": rev90, "riuso_disegni_90": riuso, "conti_onda": onda}
    with open(os.path.join(OUT, "stima_dati.json"), "w", encoding="utf-8") as f:
        json.dump(ris, f, ensure_ascii=False, indent=1)
    for r in righe:
        print(r)
    print(json.dumps({k: v for k, v in ris.items() if k != "per_anno"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
