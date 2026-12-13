# -*- coding: utf-8 -*-
"""Prova a ritroso del configuratore NU sulle offerte NU 2024-2026 e sulle stampe Onda dei nastri.

    py -3 -I prove\\prova_nu.py

1. Prezzo: voci NU (quantita' 1) dell'archivio del volume 48: listino 2026 lordo e netto del foglio (-15%) contro il prezzo d'offerta.
2. Distinta: codici delle stampe Onda dei nastri NU (7556 = 325_23 e le altre con un tappeto o un kit NU) contro la distinta generata.
Uscite in prove\\risultati\\.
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
sys.path.insert(0, QUI)

from favrin_config import nu  # noqa: E402
from prova_coc import riassumi, _norm  # noqa: E402

OUT = os.path.join(QUI, "risultati")
FILE = os.path.join(ARCH, "FAVRIN_48_stimatore_prezzi", "uscite", "archivio_righe.csv")


def parse(testo):
    t = testo.replace("�", "°").lower()
    p = {}
    m = re.search(r"interasse[^:|]*:?\s*(\d{4,5})", t) or re.search(r"lunghezza utile[^:|]*:?\s*(\d{4,5})", t)
    p["I"] = int(m.group(1)) if m else None
    m = re.search(r"larghezza utile palette[^:|]*:?\s*(\d{3})", t)
    if m:
        p["W"] = int(m.group(1))
    else:
        m = re.search(r"larghezza (?:trasportatore|tappeto|nastro)[^:|]*:?\s*(\d{3})", t)
        p["W"] = (int(m.group(1)) - 70 if m and int(m.group(1)) in (370, 570, 770) else int(m.group(1)) if m else None)
    p["QUADRO"] = "inverter" if "inverter" in t else "onoff"
    p["SGANCIO"] = "sgancio" in t
    p["SCIVOLO"] = "rotante_catena" if "catena" in t else "rotante" if "scivolo rotante" in t else "nessuno"
    p["TRAM"] = ("ribaltamento" if "ribaltamento" in t else "enoveneta" if "1800x1800" in t else "maggiorata" if "maggiorata" in t
                 else "cernita" if "cernita" in t else "standard")
    p["CAV"] = "idraulico" if ("idraulic" in t or "martinetto" in t) else "fisso_piedini" if "piedini" in t else "fisso_ruote" if "ruote" in t else "idraulico"
    p["FONDO"] = "fondo nastro drenante" in t or "drenante ed apribile" in t
    p["PROBOSCIDE"] = "proboscide" in t
    p["RULL"] = "rull100" in t or "gruppo pigiante" in t
    m = re.search(r"(\d+[.,]\d+|\d+)\s*kw", t)
    p["KWO"] = float(m.group(1).replace(",", ".")) if m else None
    return p


def offerte():
    csv.field_size_limit(10 ** 9)
    out = []
    with open(FILE, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["sigla"] != "NU" or r["e_ultima_revisione"] != "1" or r["tipo_riga"] != "voce" or not r["prezzo_eur"]:
                continue
            p = parse(r["testo"])
            out.append({"offerta": r["numero_offerta"], "anno": r["anno"], "canale": r["canale_46"] or "non indicato", "cliente": r["cliente_norm"],
                        "quantita": r["quantita"], "prezzo": float(r["prezzo_eur"]), "parametri": p})
    return out


def prova_prezzi():
    righe = []
    for o in offerte():
        p = o["parametri"]
        if o["anno"] not in ("2024", "2025", "2026") or p.get("W") not in (300, 500, 700) or not p.get("I") or not 2000 <= p["I"] <= 12000:
            continue
        try:
            if int(float(o["quantita"] or 1)) != 1:
                continue
        except ValueError:
            continue
        x = nu.configura({k: v for k, v in p.items() if k != "KWO"}, uscite=False)
        l = x["listino"]
        righe.append({"offerta": o["offerta"], "anno": o["anno"], "canale": o["canale"], "cliente": o["cliente"], "W": p["W"], "I": p["I"],
                      "quadro": p["QUADRO"], "sgancio": p["SGANCIO"], "tramoggia": p["TRAM"], "cavalletto": p["CAV"], "kw_offerta": p["KWO"],
                      "kw_config": x["kw"], "prezzo_offerta": o["prezzo"], "lordo": l["totale"], "netto_foglio": l["netto_foglio"],
                      "err_lordo": round((l["totale"] - o["prezzo"]) / o["prezzo"] * 100, 1),
                      "err_netto": round((l["netto_foglio"] - o["prezzo"]) / o["prezzo"] * 100, 1),
                      "err_canale": round((next((c["prezzo"] for c in l["per_canale"] if c["canale"] == o["canale"]), l["totale"]) - o["prezzo"])
                                          / o["prezzo"] * 100, 1),
                      "acquisti": x["costo_acquisto"],
                      "righe": x["copertura"]["righe"], "da_trovare": x["copertura"]["da_trovare"]})
    os.makedirs(OUT, exist_ok=True)
    if righe:
        with open(os.path.join(OUT, "prova_nu_prezzi.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(righe[0].keys()), delimiter=";")
            w.writeheader()
            for r in righe:
                w.writerow({k: (str(v).replace(".", ",") if isinstance(v, float) else v) for k, v in r.items()})
    ris = {"voci": len(righe), "offerte": len({r["offerta"] for r in righe}),
           "lordo": riassumi([r["err_lordo"] for r in righe]), "netto_foglio": riassumi([r["err_netto"] for r in righe]),
           "prezzo_del_canale": riassumi([r["err_canale"] for r in righe])}
    for canale in sorted({r["canale"] for r in righe}):
        rr = [r for r in righe if r["canale"] == canale]
        ris["lordo_" + canale] = riassumi([r["err_lordo"] for r in rr])
        ris["netto_" + canale] = riassumi([r["err_netto"] for r in rr])
    kw = [r for r in righe if r["kw_offerta"]]
    ris["kw_uguali"] = "%d su %d" % (sum(1 for r in kw if abs(r["kw_offerta"] - r["kw_config"]) < 0.01), len(kw))
    ris["per_larghezza"] = {str(w): len([r for r in righe if r["W"] == w]) for w in (300, 500, 700)}
    return ris


STAMPE = {  # offerta della stampa -> parametri (dal testo dell'offerta o dalla stampa stessa)
    "325_23": {"W": 500, "I": 4500, "SGANCIO": True},
    "403_24": {"W": 300, "I": 3000, "SCIVOLO": "rotante"},       # la stampa e' il solo scivolo rotante di un NU 300
    "593_24": {"W": 500, "I": 6000, "KW": "1.5"},                 # stampa parziale: tamburi, testa senza sgancio, cavalletto L=7000; interasse dedotto
    "024_20": {"W": 500, "I": 3500, "KW": "1.1"},                 # stampa parziale: tamburi e testa senza sgancio; interasse dedotto
}


def dalla_stampa(righe):
    """Misure dalla stampa stessa: tappeto WxSVILUPPO (interasse = (sviluppo - 456) / 2), sgancio, inverter, scivolo rotante."""
    par = {}
    for cod, des in righe:
        m = re.search(r"(\d{3})\s*X\s*(\d{4,5})", des.upper())
        if cod.startswith("MC-T-") and m and int(m.group(1)) in (300, 500, 700):
            par["W"] = int(m.group(1))
            par["I"] = int(round((int(m.group(2)) - 456) / 2 / 500.0) * 500)
    if not par:
        return None
    cod = [c for c, _d in righe]
    par["SGANCIO"] = any(c.startswith("NU-0052") for c in cod)
    par["QUADRO"] = "inverter" if any(c.startswith("ME-INV") for c in cod) else "onoff"
    par["SCIVOLO"] = "rotante" if any(c.startswith("NU-0034") for c in cod) else "nessuno"
    return par


def prova_distinte():
    descr = {}
    stampe = {}
    with open(os.path.join(ARCH, "FAVRIN_90_ufficio_tecnico", "risultati", "onda_distinte_righe.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r.get("sezione", "articolo") != "articolo" or not (r["codice"] or "").strip():
                continue
            stampe.setdefault(r["offerta"].replace("-", "_"), []).append(r["codice"].strip().upper())
            descr.setdefault(r["offerta"].replace("-", "_"), []).append((r["codice"].strip().upper(), r["descrizione"] or ""))
    per_off = {}
    for o in offerte():
        per_off.setdefault(o["offerta"].replace("-", "_"), []).append(o)
    out = []
    for off, cod in sorted(stampe.items()):
        if not any(c.startswith(("NU-0", "MC-T-")) for c in cod) or any(c.startswith("VS") for c in cod):
            continue
        if off in STAMPE:
            par = dict(STAMPE[off])
        elif dalla_stampa(descr.get(off, [])):
            par = dalla_stampa(descr[off])
        else:
            oo = [o for o in per_off.get(off, []) if o["parametri"].get("W") in (300, 500, 700) and o["parametri"].get("I")]
            if not oo:
                continue
            par = {k: v for k, v in oo[0]["parametri"].items() if k != "KWO"}
        x = nu.configura(par, uscite=False)
        gen = [_norm(r["codice"]) for r in x["distinta"] if r["codice"]]
        sta = sorted({_norm(c) for c in cod})

        def trovato(c):
            return any(g == c or (len(g) >= 9 and (g.startswith(c) or c.startswith(g))) or (len(c) >= 9 and g.startswith(c)) for g in gen)
        presi = [c for c in sta if trovato(c)]
        out.append({"offerta": off, "W": par.get("W"), "I": par.get("I"), "codici_stampa": len(sta), "ritrovati": len(presi),
                    "copertura_pct": round(100.0 * len(presi) / len(sta)) if sta else 0, "mancanti": " ".join(c for c in sta if not trovato(c)),
                    "righe_generate": x["copertura"]["righe"], "generate_con_codice": x["copertura"]["con_codice"]})
    if out:
        with open(os.path.join(OUT, "prova_nu_distinte.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter=";")
            w.writeheader()
            w.writerows(out)
    ts = sum(r["codici_stampa"] for r in out)
    tp = sum(r["ritrovati"] for r in out)
    s7556 = next((r for r in out if r["offerta"] == "325_23"), None)
    return {"stampe": len(out), "codici_stampa": ts, "ritrovati": tp, "copertura_pct": round(100.0 * tp / ts) if ts else 0,
            "copertura_7556_pct": s7556["copertura_pct"] if s7556 else None,
            "copertura_senza_7556_pct": round(100.0 * sum(r["ritrovati"] for r in out if r["offerta"] != "325_23") /
                                              max(1, sum(r["codici_stampa"] for r in out if r["offerta"] != "325_23"))),
            "per_stampa": {r["offerta"]: "%d/%d" % (r["ritrovati"], r["codici_stampa"]) for r in out}}


if __name__ == "__main__":
    ris = {"prezzi": prova_prezzi(), "distinte": prova_distinte()}
    with open(os.path.join(OUT, "prova_nu_riepilogo.json"), "w", encoding="utf-8") as f:
        json.dump(ris, f, ensure_ascii=False, indent=1)
    print(json.dumps(ris, ensure_ascii=False, indent=1))
