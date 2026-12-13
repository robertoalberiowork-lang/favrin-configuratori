# -*- coding: utf-8 -*-
"""Prova a ritroso del configuratore COC sulle offerte coclea 2024-2026 e sulle stampe Onda delle coclee.

    py -3 -I prove\\prova_coc.py

1. Prezzo: per ogni voce coclea (quantita' 1) letta dall'archivio del volume 48 si rifa' la configurazione con i dati
   del testo e si confronta il prezzo dell'offerta con il listino 2026 lordo e con il netto del foglio (-30%).
   Due giri: A = kW, supporti e tronconi presi dal testo; B = tutto automatico: kW, supporti e tronconi dalle regole
   ricavate SOLO dalle offerte prima del 2024 (06_potenze_supporti.py), quindi una prova su offerte non usate.
2. Regole automatiche: quante volte kW, supporti e tronconi del giro B coincidono con quelli scritti nell'offerta.
3. Distinta: per le stampe Onda di sole coclee (volume 90) si confrontano i codici della stampa con quelli generati.
Uscite in prove\\risultati\\.
"""
import csv
import math
import os
import re
import statistics
import sys
import time

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
ARCH = os.path.dirname(VOL)
sys.path.insert(0, VOL)
sys.path.insert(0, QUI)

from favrin_config import coc  # noqa: E402
from leggi_offerte_coc import classe_prodotto, offerte  # noqa: E402

OUT = os.path.join(QUI, "risultati")


def _regole_prima_del_2024():
    """Tabelle di potenza, supporti e tronconi ricavate solo dalle offerte fino al 2023, con le opzioni scelte da 06."""
    import importlib.util
    import json
    sp = importlib.util.spec_from_file_location("ps06", os.path.join(VOL, "_sorgente", "06_potenze_supporti.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    with open(m.OUT_JSON, encoding="utf-8") as f:
        opz = json.load(f)["prova"]["scelta_su_2022_2023"]
    dati = [r for r in m.righe(m.ANNI_REGOLE) if int(r["anno"]) >= opz["inizio"]]
    return {"m": m, "kw": m.impara_kw(dati, **m._opz_kw(opz)), "sup": m.impara_supporti(m.righe(m.ANNI_REGOLE)),
            "tro": m.impara_tronconi(m.righe(m.ANNI_REGOLE)), "opz": opz}

def sezione(p):
    c, d, pa = p["CANALA"], p.get("D"), p.get("P")
    if c == "U":
        return {200: "U200", 500: "U500", 600: "U600"}.get(d) or {(300, 200): "U300_200", (300, 300): "U300", (400, 300): "U400_300",
                                                             (400, 400): "U400"}.get((d, pa)) or {300: "U300", 400: "U400"}.get(d)
    if c == "V":
        if d == 400:
            return "V400G" if (p.get("LARG") or 0) > 1600 else "V400"
        return {300: "V300", 500: "V500"}.get(d)
    if c == "bicoclea":
        return {(400, 300): "B400_300", (400, 400): "B400", (500, 400): "B500"}.get((d, pa)) or {400: "B400", 500: "B500"}.get(d)
    return None


def parametri(p, auto=False):
    q = {"TIPO": p["TIPO"], "SEZIONE": sezione(p), "L": p["L"], "INCL": p.get("INCL") or 0, "COPERTURA": p["COPERTURA"],
         "CARICO": p["CARICO"], "SCARICO": p["SCARICO"], "CAVALLETTO": "si" if p["CAVALLETTO"] else "no", "COFANO": p["COFANO"],
         "PROFILO": p["PROFILO"], "SCIVOLO": p["SCIVOLO"], "LAVAGGIO": p["LAVAGGIO"], "RUOTE": p["RUOTE"],
         "MAT": "AISI316" if p["INOX316"] else "AISI304"}
    q.update(_prodotto(p))
    if not auto:
        if p.get("KW"):
            q["KW"] = "%g" % p["KW"] if p["KW"] in (1.5, 2.2, 3.0, 4.0, 5.5, 7.5, 9.2, 11.0, 15.0, 18.5, 22.0) else "auto"
        if p.get("SUPPORTI") is not None and p["SUPPORTI"] <= 6:
            q["SUPPORTI"] = str(p["SUPPORTI"])
        elif p.get("SUPPORTI") is None:
            q["SUPPORTI"] = "0"          # testo senza supporti: il prezzo torna con zero supporti (201 voci: 10,8% contro 15,5%)
        if p.get("TRONCONI"):
            q["TRONCONI"] = str(min(4, p["TRONCONI"]))
    return q


def _prodotto(p):
    """Prodotto dell'offerta nei campi del configuratore (scelta, oppure altro con il testo)."""
    t = (p.get("PRODOTTO") or "").strip()
    if t in coc.PRODOTTI:
        return {"PRODOTTO": t}
    cl = p.get("CLASSE") or classe_prodotto(t)
    tipico = {"vinaccia": "vinaccia esausta", "raspi": "raspi", "uva": "uva", "scarti di filtrazione": "scarti di filtrazione"}.get(cl)
    if tipico and not t:
        return {"PRODOTTO": tipico}
    return {"PRODOTTO": "altro", "PRODOTTO_ALTRO": t or (cl if cl != "altro" else "")}


def automatici(p, RB):
    """kW, supporti e tronconi del giro B, dalle regole ricavate prima del 2024."""
    m = RB["m"]
    can, D = p["CANALA"], int(p["D"])
    kw, _k = m.prevedi_kw(RB["kw"], p["TIPO"], can, D, p.get("CLASSE") or "", p["L"])
    sup, _s = m.prevedi_supporti(RB["sup"], can, D, p["L"])
    tro = max(1, math.ceil(p["L"] / float(RB["tro"]["ogni"])))
    return kw, sup, tro


def err(a, b):
    return (a - b) / b * 100.0


def riassumi(valori):
    v = [x for x in valori if x is not None]
    if not v:
        return {}
    a = sorted(abs(x) for x in v)
    return {"n": len(v), "mediana_errore_pct": round(statistics.median(v), 1), "mediana_errore_assoluto_pct": round(statistics.median(a), 1),
            "entro_10pct": round(100.0 * sum(1 for x in a if x <= 10) / len(a)), "entro_15pct": round(100.0 * sum(1 for x in a if x <= 15) / len(a)),
            "entro_25pct": round(100.0 * sum(1 for x in a if x <= 25) / len(a))}


def prova_prezzi():
    righe, tempi = [], []
    RB = _regole_prima_del_2024()
    regole_ok = {"kw": [0, 0], "supporti": [0, 0], "tronconi": [0, 0]}
    for o in offerte():
        p = o["parametri"]
        if o["quantita"] != 1 or not sezione(p) or o["prezzo"] < 1500:
            continue
        r = {"offerta": o["offerta"], "anno": o["anno"], "cliente": o["cliente"], "canale": o["canale"], "tipo": p["TIPO"],
             "sezione": sezione(p), "L": p["L"], "kw_offerta": p.get("KW"), "supporti_offerta": p.get("SUPPORTI"),
             "tronconi_offerta": p.get("TRONCONI"), "prezzo_offerta": o["prezzo"]}
        for giro, auto in (("A", False), ("B", True)):
            t0 = time.time()
            q = parametri(p, auto)
            if auto:
                kw_b, sup_b, tro_b = automatici(p, RB)
                if kw_b is not None:
                    q["KW"] = "%g" % kw_b
                q["SUPPORTI"] = str(min(6, sup_b))
                q["TRONCONI"] = str(min(4, tro_b))
            x = coc.configura(q, uscite=False)
            tempi.append(time.time() - t0)
            r["lordo_" + giro] = x["listino"]["totale"]
            r["netto_" + giro] = x["listino"]["netto_foglio"]
            r["err_lordo_" + giro] = round(err(x["listino"]["totale"], o["prezzo"]), 1)
            r["err_netto_" + giro] = round(err(x["listino"]["netto_foglio"], o["prezzo"]), 1)
            r["acquisti_" + giro] = x["costo_acquisto"]
            r["err_canale_" + giro] = round(err(next((c["prezzo"] for c in x["listino"]["per_canale"] if c["canale"] == o["canale"]), x["listino"]["totale"]), o["prezzo"]), 1)
            if auto:
                r.update({"kw_auto": x["kw"], "supporti_auto": x["supporti"], "tronconi_auto": x["tronconi"]})
                for k, a, b in (("kw", x["kw"], p.get("KW")), ("supporti", x["supporti"], p.get("SUPPORTI")), ("tronconi", x["tronconi"], p.get("TRONCONI"))):
                    if b is not None:
                        regole_ok[k][1] += 1
                        regole_ok[k][0] += int(abs(a - b) < 0.01)
        righe.append(r)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "prova_coc_prezzi.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()), delimiter=";")
        w.writeheader()
        for r in righe:
            w.writerow({k: (str(v).replace(".", ",") if isinstance(v, float) else v) for k, v in r.items()})
    ris = {"voci": len(righe), "offerte": len({r["offerta"] for r in righe}), "secondi_medi": round(statistics.mean(tempi), 2)}
    for giro in ("A", "B"):
        ris["netto_" + giro] = riassumi([r["err_netto_" + giro] for r in righe])
        ris["lordo_" + giro] = riassumi([r["err_lordo_" + giro] for r in righe])
    ris["prezzo_del_canale_A"] = riassumi([r["err_canale_A"] for r in righe])
    ris["prezzo_del_canale_B"] = riassumi([r["err_canale_B"] for r in righe])
    inter = [r for r in righe if r["canale"] == "intermediario"]
    ris["netto_A_intermediari"] = riassumi([r["err_netto_A"] for r in inter])
    altri = [r for r in righe if r["canale"] != "intermediario"]
    ris["lordo_A_altri_canali"] = riassumi([r["err_lordo_A"] for r in altri])
    ris["netto_A_altri_canali"] = riassumi([r["err_netto_A"] for r in altri])
    std = [r for r in righe if r["sezione"].startswith("U")]
    ris["netto_A_canala_U"] = riassumi([r["err_netto_A"] for r in std])
    ris["netto_A_V_e_bicoclea"] = riassumi([r["err_netto_A"] for r in righe if not r["sezione"].startswith("U")])
    for anno in ("2024", "2025", "2026"):
        ris["netto_A_" + anno] = riassumi([r["err_netto_A"] for r in righe if r["anno"] == anno])
    ris["regole_automatiche"] = {k: "%d su %d uguali all'offerta (%d%%)" % (v[0], v[1], round(100.0 * v[0] / v[1]) if v[1] else 0)
                                 for k, v in regole_ok.items()}
    ris["regole_automatiche_nota"] = "giro B: regole ricavate dalle offerte %s-2023, provate sulle 2024-2026" % RB["opz"]["inizio"]
    return ris, righe


PRINCIPALI = ("MMEIE", "MR-", "C-", "TI3", "GU-", "TR-", "COC-", "MP-0001")


def _norm(c):
    c = (c or "").upper().strip().rstrip("-")
    c = re.sub(r"-R\d+$", "", c)
    m = re.match(r"(MMEIE\d-[\d.,]+KW)", c)            # motore: il codice Onda esce attaccato alla descrizione
    if m:
        c = m.group(1).replace(",", ".")
    m = re.match(r"(C-\d{4}-\d{3})-(SX|DX)", c)          # spira: il senso SX/DX si sceglie in disegno
    if m:
        c = m.group(1)
    return c


def prova_distinte():
    """Codici delle stampe di sole coclee contro la distinta generata con i dati della stessa offerta."""
    stampe = {}
    with open(os.path.join(ARCH, "FAVRIN_90_ufficio_tecnico", "risultati", "onda_distinte_righe.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r.get("sezione", "articolo") != "articolo" or not (r["codice"] or "").strip():
                continue
            stampe.setdefault(r["offerta"].replace("-", "_"), []).append(r)
    per_off = {}
    for o in offerte(("2020", "2021", "2022", "2023", "2024", "2025", "2026")):
        per_off.setdefault(o["offerta"].replace("-", "_"), []).append(o)
    out = []
    for off, righe in sorted(stampe.items()):
        cod = [r["codice"] for r in righe]
        if not any(c.startswith("C-") for c in cod):          # solo stampe con una spira
            continue
        if any(c.startswith(("VS", "NU-", "9003", "TRA-LM")) for c in cod):  # stampe di vasche o nastri: fuori
            continue
        oo = [o for o in per_off.get(off, []) if sezione(o["parametri"])]
        if not oo:
            continue
        o = oo[0]
        x = coc.configura(parametri(o["parametri"]), uscite=False)
        gen = [_norm(r["codice"]) for r in x["distinta"] if r["codice"]]
        sta = sorted({_norm(c) for c in cod})

        def trovato(c):
            return any(g == c or (len(g) >= 9 and (g.startswith(c) or c.startswith(g))) for g in gen)
        presi = [c for c in sta if trovato(c)]
        pri = [c for c in sta if c.startswith(PRINCIPALI)]
        pri_presi = [c for c in pri if trovato(c)]
        viteria = [c for c in sta if c.startswith("V-")]
        out.append({"offerta": off, "sezione": sezione(o["parametri"]), "L": o["parametri"]["L"], "kw": o["parametri"].get("KW"),
                    "codici_stampa": len(sta), "ritrovati": len(presi), "principali_stampa": len(pri), "principali_ritrovati": len(pri_presi), "copertura_pct": round(100.0 * len(presi) / len(sta)) if sta else 0,
                    "senza_viteria_pct": round(100.0 * len([c for c in presi if not c.startswith("V-")]) / max(1, len(sta) - len(viteria))),
                    "mancanti": " ".join(c for c in sta if not trovato(c)), "righe_generate": len(x["distinta"]),
                    "con_codice_generate": sum(1 for r in x["distinta"] if r["codice"])})
    if out:
        with open(os.path.join(OUT, "prova_coc_distinte.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter=";")
            w.writeheader()
            w.writerows(out)
    ps = sum(r["principali_stampa"] for r in out)
    pp = sum(r["principali_ritrovati"] for r in out)
    tot_s = sum(r["codici_stampa"] for r in out)
    tot_p = sum(r["ritrovati"] for r in out)
    return {"stampe": len(out), "codici_stampa": tot_s, "ritrovati": tot_p, "copertura_pct": round(100.0 * tot_p / tot_s) if tot_s else 0,
            "mediana_copertura_pct": statistics.median([r["copertura_pct"] for r in out]) if out else None,
            "principali_stampa": ps, "principali_ritrovati": pp, "principali_pct": round(100.0 * pp / ps) if ps else 0,
            "principali_pct_2023_2026": (lambda rr: round(100.0 * sum(r["principali_ritrovati"] for r in rr) / max(1, sum(r["principali_stampa"] for r in rr))))(
                [r for r in out if int(r["offerta"][-2:]) >= 23]),
            "stampe_2023_2026": len([r for r in out if int(r["offerta"][-2:]) >= 23]),
            "nota": "principali = motore, riduttore, spira, tubo albero, giunzioni, trasmissioni, kit supporto, profilo PE; senso SX/DX della spira non contato"}, out


if __name__ == "__main__":
    import json
    a, _ = prova_prezzi()
    b, _ = prova_distinte()
    ris = {"prezzi": a, "distinte": b}
    with open(os.path.join(OUT, "prova_coc_riepilogo.json"), "w", encoding="utf-8") as f:
        json.dump(ris, f, ensure_ascii=False, indent=1)
    print(json.dumps(ris, ensure_ascii=False, indent=1))
