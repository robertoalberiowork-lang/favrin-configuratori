# -*- coding: utf-8 -*-
"""Demo 17/11: lancia il configuratore vasche (vs_config, com'e') su casi veri e salva tutto in questa cartella.
Non cambia regole ne' codice: usa vs.configura. Ogni caso gira due volte:
  - "pagina": come la pagina 127.0.0.1:8799 (offerte simili di tutti gli anni, anche successive);
  - "cieca":  solo offerte simili precedenti a quella vera (come la prova a ritroso, _prima_di).
Uscite: una cartella a testa con DXF, PNG, distinta.csv, costo.txt, testo_offerta.txt, offerte_simili.csv, confronto_stampa.csv."""
import csv
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
sys.path.insert(0, BASE)
from vs_config import vs  # noqa: E402

DATI = os.path.join(BASE, "dati")


def ancora(numero, filtro=None):
    with open(os.path.join(DATI, "ancore_vs.csv"), encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if r["numero_offerta"] == numero:
                p = json.loads(r["parametri"])
                if filtro is None or all(p.get(k) == v for k, v in filtro.items()):
                    return r, p
    raise SystemExit("offerta %s non trovata" % numero)


def righe_stampa(offerta, file_sub):
    out = []
    with open(os.path.join(DATI, "righe_vs.csv"), encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if r["offerta"] == offerta and file_sub.lower() in r["file"].lower():
                out.append(r)
    return out


def num(x):
    try:
        return float(str(x).replace(".", "").replace(",", ".")) if "," in str(x) else float(x)
    except Exception:  # noqa: BLE001
        return 0.0


def e(x):
    return "{:,.0f}".format(x).replace(",", ".") if x is not None else "-"


CASI = [
    {"cartella": "1_VSS_S04_081_26", "offerta": "081_26", "anno": 2026, "num": 81, "extra": {"sezione": "S04"},
     "stampa": ("081_26", "081-26\\vss_70.pdf")},
    {"cartella": "2_VSS_bicoclea_610_26", "offerta": "610_26", "anno": 2026, "num": 610, "extra": {}, "stampa": None},
    {"cartella": "2b_VSS_bicoclea_603_24_Drusian", "offerta": "603_24", "anno": 2024, "num": 603,
     "extra": {}, "stampa": ("603_24", "603-24\\VSS80.pdf")},
    {"cartella": "3_VSB_L4000_132_25", "offerta": "132_25", "anno": 2025, "num": 132, "extra": {"serie": "VSB"},
     "stampa": None},
]


def salva(caso):
    d = os.path.join(QUI, caso["cartella"])
    os.makedirs(d, exist_ok=True)
    r0, testo_p = ancora(caso["offerta"])
    q = vs.parametri_da_testo(testo_p)
    q.update(caso["extra"])
    q["offerta"] = caso["offerta"] + "_demo"
    q["_disegno"] = True
    res = vs.configura(dict(q), uscite=d)
    qc = dict(q)
    qc["_disegno"] = False
    qc["_prima_di"] = (caso["anno"], caso["num"])
    cieca = vs.configura(qc)
    # distinta
    with open(os.path.join(d, "distinta.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["pos", "gruppo", "codice", "descrizione", "um", "qta", "prezzo", "importo", "stato", "fonte_prezzo"])
        for x in res["distinta"]:
            w.writerow([x["pos"], x["gruppo"], x["codice"], x["descrizione"], x["um"], x["qta"], x["prezzo"], x["importo"], x["stato"], x["fonte_prezzo"]])
    with open(os.path.join(d, "testo_offerta.txt"), "w", encoding="utf-8") as fh:
        fh.write("TESTO GENERATO DAL CONFIGURATORE, NON ANCORA RILETTO DA ROBERTO\n\n" + res["testo_offerta"] + "\n")
    ps = res["prezzo_stimato"]
    with open(os.path.join(d, "offerte_simili.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["modo", "offerta", "anno", "cliente", "misure", "prezzo", "costo_config", "rapporto_costi", "stesso_cliente"])
        for modo, rr in (("pagina", res), ("cieca", cieca)):
            for a in rr["prezzo_stimato"].get("ancore", []):
                w.writerow([modo, a["offerta"], a["anno"], a["cliente"], a["misure"], a["prezzo"], a["costo_config"], a["rapporto_costi"], a["stesso_cliente"]])
    c = res["carpenteria"]
    stati = {}
    for x in res["distinta"]:
        stati[x["stato"]] = stati.get(x["stato"], 0) + 1
    auto = [a for a in ps.get("ancore", []) if a["offerta"] == caso["offerta"]]
    L = []
    L.append("%s  %s" % (res["titolo"], res["codice_macchina"]))
    L.append("Parametri: " + json.dumps({k: res["parametri"][k] for k in ("serie", "sezione", "L", "W", "H_opp", "H_sc", "n_coclee", "n_motori", "kw", "regolazione",
                                                                      "antiponte", "chiusino", "sponda_idr", "protezione", "griglia", "quadro", "antionda", "sp")},
                                       ensure_ascii=False))
    L.append("Griglia: %s (%s)" % ("in griglia" if res["griglia"]["in_griglia"] else "fuori griglia", res["griglia"]["sezione"]))
    L.append("")
    L.append("COSTO")
    L.append("  commerciali (distinta Onda): %s euro, %d righe, %d con prezzo, stati %s" % (e(res["costo_acquisto"]), res["copertura"]["righe"],
                                                                                         res["copertura"]["con_prezzo"], stati))
    L.append("  carpenteria: %s kg x %s euro/kg = %s euro (fiancate %s, testate %s, telai %s, tunnel %s, bicoclea %s)" % (
        e(c["kg_totale"]), c["euro_kg"], e(res["costo_carpenteria"]), e(c["kg_fiancate"]), e(c["kg_teste"]),
        e(c["kg_telaio_50x50"] + c["kg_telaio_100x50"]), e(c["kg_tunnel"]), e(c.get("kg_bicoclea", 0))))
    L.append("  lavoro: %s ore (officina %s, disegno %s) = %s euro" % (res["ore_stimate"], res["ore_dettaglio"]["officina"], res["ore_dettaglio"]["disegno"],
                                                                     e(res["costo_lavoro"])))
    L.append("  TOTALE COSTO: %s euro" % e(res["costo_totale"]))
    L.append("  costo senza le ore di disegno (confrontabile col consuntivo, come la prova a ritroso): %s euro" % e(res["costo_totale"] - res["ore_dettaglio"]["disegno"] * 50))
    L.append("")
    L.append("PREZZO")
    L.append("  proposto dalla pagina: %s euro (%s)" % (e(res["prezzo"]["valore"]), res["prezzo"]["metodo"]))
    L.append("  da costo x ricarico: %s euro" % e(ps.get("da_costo")))
    if ps.get("ancore"):
        L.append("  offerte simili, modo pagina: %s euro" % e(ps["valore"]))
        L.append("  offerte simili, modo cieco (solo offerte precedenti): %s euro" % e(cieca["prezzo_stimato"].get("valore")))
        if auto:
            L.append("  ATTENZIONE: nel modo pagina tra le offerte simili c'e' l'offerta vera %s" % caso["offerta"])
    if res["listino"].get("righe"):
        L.append("  voci di listino 2026: " + "; ".join("%s %s" % (x["voce"][:60], e(x["importo"])) for x in res["listino"]["righe"]))
        if res["listino"].get("totale"):
            L.append("  listino 2026 lordo: %s euro" % e(res["listino"]["totale"]))
    L.append("")
    L.append("AVVISI")
    for a in res["avvisi"]:
        L.append("  - " + a)
    L.append("")
    L.append("FILE: %s, %s" % (os.path.basename(res["dxf"] or "-"), os.path.basename(res["png"] or "-")))
    # confronto con la stampa Onda 3523
    if caso["stampa"]:
        st = righe_stampa(*caso["stampa"])
        cod_st = {}
        for r in st:
            cod_st.setdefault(r["codice"], []).append(r)
        cod_cf = {x["codice"]: x for x in res["distinta"] if x["codice"]}
        tot_st = sum(num(r["totale"]) for r in st)
        with open(os.path.join(d, "confronto_stampa.csv"), "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerow(["codice", "descrizione", "in_stampa", "in_configuratore", "importo_stampa", "importo_configuratore", "stato_configuratore"])
            for k in sorted(set(cod_st) | set(cod_cf)):
                s_imp = sum(num(r["totale"]) for r in cod_st.get(k, []))
                cf = cod_cf.get(k)
                desc = (cod_st[k][0]["descrizione"] if k in cod_st else cf["descrizione"])
                w.writerow([k, desc, "si" if k in cod_st else "no", "si" if cf else "no", round(s_imp, 2), cf["importo"] if cf else 0,
                            cf["stato"] if cf else ""])
        comuni = set(cod_st) & set(cod_cf)
        L.append("")
        L.append("CONFRONTO CON LA STAMPA ONDA %s" % caso["stampa"][1])
        L.append("  codici: stampa %d, configuratore %d, in comune %d; solo in stampa %d, solo nel configuratore %d" % (
            len(cod_st), len(cod_cf), len(comuni), len(set(cod_st) - set(cod_cf)), len(set(cod_cf) - set(cod_st))))
        L.append("  totale stampa %s euro, commerciali del configuratore %s euro" % (e(tot_st), e(res["costo_acquisto"])))
        caso["_stampa"] = {"n_st": len(cod_st), "n_cf": len(cod_cf), "comuni": len(comuni), "tot_st": tot_st}
    with open(os.path.join(d, "costo.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    caso["_res"], caso["_cieca"] = res, cieca
    print("\n".join(L))
    print("-" * 100)


if __name__ == "__main__":
    for c in CASI:
        salva(c)
    riepilogo = {c["cartella"]: {"costo": c["_res"]["costo_totale"], "acquisti": c["_res"]["costo_acquisto"], "carpenteria": c["_res"]["costo_carpenteria"],
                                 "lavoro": c["_res"]["costo_lavoro"], "ore": c["_res"]["ore_stimate"], "kg": c["_res"]["carpenteria"]["kg_totale"],
                                 "prezzo_pagina": c["_res"]["prezzo"]["valore"], "da_costo": c["_res"]["prezzo_stimato"].get("da_costo"),
                                 "ancore_pagina": c["_res"]["prezzo_stimato"].get("valore") if c["_res"]["prezzo_stimato"].get("ancore") else None,
                                 "ancore_cieca": c["_cieca"]["prezzo_stimato"].get("valore") if c["_cieca"]["prezzo_stimato"].get("ancore") else None,
                                 "listino": c["_res"]["listino"].get("totale"), "stampa": c.get("_stampa"), "avvisi": c["_res"]["avvisi"]}
                  for c in CASI}
    with open(os.path.join(QUI, "riepilogo_casi.json"), "w", encoding="utf-8") as fh:
        json.dump(riepilogo, fh, ensure_ascii=False, indent=1)
