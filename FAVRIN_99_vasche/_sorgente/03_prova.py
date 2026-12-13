# -*- coding: utf-8 -*-
"""Prova a ritroso del configuratore vasche (FAVRIN_99).

A. Distinta: regole ricavate dalle stampe Onda fino al 2024, provate sulle stampe 2025-2026 (e, per confronto, su quelle da cui
   sono ricavate). Copertura dei codici e del valore, errore sul totale dei commerciali.
B. Costo: storico vasche (consuntivi ondaiQ, volume 82): ore d'officina tarate sul 2022-2024, provate sul 2025-2026.
   Il risultato della taratura si scrive nel foglio Lavoro di regole_VS.xlsx (colonna formula), se si lancia con --scrivi.
C. Prezzo: offerte VSS 2025-2026 della misura del volume 89 (120 righe): configuratore dal testo d'offerta contro prezzo vero
   e contro lo stimatore 48/89.

Uscite: dati\\prova_distinta.csv, dati\\prova_costo.csv, dati\\prova_prezzo.csv, dati\\prova_riepilogo.txt
Uso: py -3 -I 03_prova.py [--scrivi]
"""
import csv
import os
import re
import statistics as st
import sys
from collections import defaultdict

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
FAV = os.path.dirname(BASE)
sys.path.insert(0, QUI)
sys.path.insert(0, BASE)
import testo_vs  # noqa: E402
from vs_config import vs, comune  # noqa: E402

DATI = os.path.join(BASE, "dati")
STORICO = os.path.join(FAV, "FAVRIN_82_stime_per_Alessandro", "03_puleo_bicoclea_consuntivi", "_sorgente", "vasche_consuntivi.csv")
MISURA89 = os.path.join(FAV, "FAVRIN_89_base_offerte", "lavoro", "misura_base89_canale3.csv")
RIGHE_OFF = os.path.join(FAV, "FAVRIN_89_base_offerte", "base", "righe_offerte.csv")
TEST_DA = 2025
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.append(s)


def f(x):
    try:
        return float(str(x).replace(",", ".")) if x not in (None, "") else None
    except ValueError:
        return None


def b(x):
    return str(x).strip().lower() in ("true", "1", "si")


def da_testo(p):
    """Campi letti dal testo d'offerta -> parametri del configuratore (senza disegno e senza ancore, per la velocita')."""
    q = vs.parametri_da_testo(p)
    q["_senza_ancore"] = True
    return q


def imposta(ws, nome, valore, fonte, unita=""):
    for row in ws.iter_rows(min_row=2):
        if row[0].value == nome:
            row[1].value = str(valore)
            row[3].value = fonte
            row[4].value = "dedotto"
            return
    ws.append([nome, str(valore), unita, fonte, "dedotto"])


def err(a, b_):
    return (a - b_) / b_ * 100 if b_ else None


def med(xs):
    xs = [x for x in xs if x is not None]
    return st.median(xs) if xs else None


def quota(xs, soglia):
    xs = [x for x in xs if x is not None]
    return sum(1 for x in xs if abs(x) <= soglia) / len(xs) * 100 if xs else None


# ------------------------------------------------------------------ A. distinta
def prova_distinta():
    S = list(csv.DictReader(open(os.path.join(DATI, "stampe_vs.csv"), encoding="utf-8-sig"), delimiter=";"))
    R = list(csv.DictReader(open(os.path.join(DATI, "righe_vs.csv"), encoding="utf-8-sig"), delimiter=";"))
    per = defaultdict(list)
    for r in R:
        per[r["file"]].append(r)
    righe = []
    for s in S:
        if not s.get("testo") or s.get("match_L") == "False":
            continue
        q = da_testo(s)
        res = vs.configura(q)
        pred, pred_costo = {}, {}
        for d in res["distinta"]:
            if d["codice"]:
                pred[comune.famiglia_codice(d["codice"])] = d
                # i pezzi elencati dentro un kit col suo prezzo non sono righe di costo: nelle stampe recenti non compaiono
                if not str(d["fonte_prezzo"]).startswith("dentro il kit"):
                    pred_costo[comune.famiglia_codice(d["codice"])] = d
        att = defaultdict(float)
        for r in per[s["file"]]:
            fc = comune.famiglia_codice(r["codice"])
            att[fc] += f(r["totale"]) or 0
        A, P = set(att), set(pred)
        A_no_v = {c for c in A if not c.startswith("V-")}
        P_no_v = {c for c in P if not c.startswith("V-")}
        PC_no_v = {c for c in pred_costo if not c.startswith("V-")}
        val_tot = sum(att.values())
        val_pres = sum(v for c, v in att.items() if c in P)
        righe.append({"offerta": s["offerta"], "anno": int(s["anno"]), "file": s["file"], "L": q.get("L"), "n_coclee": q["n_coclee"],
                      "codici_stampa": len(A_no_v), "codici_config": len(P_no_v), "in_comune": len(A_no_v & P_no_v),
                      "richiamo": round(len(A_no_v & P_no_v) / len(A_no_v), 3) if A_no_v else None,
                      "precisione": round(len(A_no_v & PC_no_v) / len(PC_no_v), 3) if PC_no_v else None,
                      "valore_stampa": round(val_tot, 2), "valore_coperto_pct": round(val_pres / val_tot * 100, 1) if val_tot else None,
                      "costo_acquisto_config": res["costo_acquisto"], "errore_pct": round(err(res["costo_acquisto"], val_tot), 1) if val_tot else None,
                      "da_trovare": res["copertura"]["da_trovare"]})
    with open(os.path.join(DATI, "prova_distinta.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(righe[0]), delimiter=";")
        w.writeheader()
        w.writerows(righe)
    say("A. DISTINTA (stampe Onda, viteria esclusa dal conteggio dei codici)")
    for nome, gr in (("ricavo <=2024", [r for r in righe if r["anno"] < TEST_DA]), ("prova 2025-2026", [r for r in righe if r["anno"] >= TEST_DA])):
        e = [r["errore_pct"] for r in gr]
        say("  %s: %d stampe | codici ritrovati %.0f%% | codici in piu' %.0f%% | valore coperto %.0f%% | errore sul totale commerciali: mediano %+.1f%%, "
            "assoluto mediano %.1f%%, entro 15%% %.0f%% | righe da trovare %d" % (
                nome, len(gr), 100 * med([r["richiamo"] for r in gr]), 100 - 100 * med([r["precisione"] for r in gr]),
                med([r["valore_coperto_pct"] for r in gr]), med(e), med([abs(x) for x in e if x is not None]), quota(e, 15),
                sum(r["da_trovare"] for r in gr)))
    return righe


# ------------------------------------------------------------------ B. costo
MAP_CH = {"STD": "idraulico_pompa", "FL": "idraulico_pompa", "SP": "idraulico_pompa", "GH": "idraulico_pompa", "CENT": "idraulico_centralina",
          "NO": "nessuno"}


def testi_offerte(serve):
    csv.field_size_limit(10 ** 8)
    voci = defaultdict(list)
    with open(RIGHE_OFF, encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if r["numero_offerta"] in serve and testo_vs.e_vasca(r["descrizione"]):
                voci[r["numero_offerta"]].append(r)
    return voci


def da_storico(r, voci):
    L, W = f(r["L"]), f(r["W"])
    for v in voci.get(r["offerta_onda"], []):
        p = testo_vs.leggi(v["descrizione"])
        if p["L"] and abs(p["L"] - L) <= 150 and (not p["W"] or abs(p["W"] - W) <= 300):
            q = da_testo(p)
            q.update({"L": L, "W": W})
            if f(r["h_scarico"]) and f(r["h_opp"]):
                q["H_sc"], q["H_opp"] = f(r["h_scarico"]), f(r["h_opp"])
            n_testo = q["n_coclee"]
            q["n_coclee"] = min(2, int(f(r["coclee"]) or 1))
            if f(r["sp"]):
                q["sp"] = f(r["sp"])
            fonte = "testo offerta " + r["offerta_onda"]
            if n_testo != q["n_coclee"]:
                fonte += " (coclee: testo %d, storico %d)" % (n_testo, q["n_coclee"])
            return q, fonte
    nco = min(2, int(f(r["coclee"]) or 1))
    q = {"serie": "VSS", "sezione": "libera", "_disegno": False, "_senza_ancore": True, "L": L, "W": W, "n_coclee": nco,
         "H_sc": f(r["h_scarico"]) or 1200, "H_opp": f(r["h_opp"]) or 2100, "d_coclea": int(f(r["coclea"]) or 400),
         "chiusino": MAP_CH.get(r["chiusino"], "idraulico_pompa"), "sponda_idr": "IDRAULICA" in r["sponda"],
         "antiponte": r["rompiponte"] == "SI", "quadro": r["qe"] in ("COC", "COC+RP"), "griglia": r["sgrondo"] == "SI",
         "protezione": "ribaltamento" if r["sponda"] == "RIBALTA" else "cancello_manuale", "regolazione": "variatore",
         "kw": 5.5 if (nco >= 2 or L > 6000) else (4.0 if L > 4000 else 3.0), "n_motori": 2 if nco >= 2 else 1}
    if f(r["sp"]):
        q["sp"] = f(r["sp"])
    return q, "solo storico"


def prova_costo(scrivi):
    S = [r for r in csv.DictReader(open(STORICO, encoding="utf-8-sig"), delimiter=";")
         if r["stato"] == "ok" and f(r["costo_pezzo"]) and f(r["L"]) and f(r["W"]) and (f(r["coclee"]) or 0) >= 1 and int(r["anno"]) >= 2022]
    voci = testi_offerte({r["offerta_onda"] for r in S if r["offerta_onda"]})
    casi = []
    for r in S:
        q, fonte = da_storico(r, voci)
        res = vs.configura(q)
        casi.append((r, q, fonte, res))
    # taratura ore d'officina sul 2022-2024, sulle monococlea: rapportini / tariffa contro kg di carpenteria
    lav = vs._regole()[2]
    tar = float(lav.get("tariffa_officina", 41.5))
    re_spec = re.compile(r"RULLI|COLEE INDIP|COCLEE INDIP|N.4 CO", re.I)

    def speciale(r):
        # rulli dosatori (anche dal campo 'rulli' dello storico, non solo dalle note) e coclee indipendenti
        return bool(re_spec.search(r["note"])) or r.get("rulli") == "SI"

    def dubbio(fonte):
        # testo d'offerta e storico non d'accordo sul numero di coclee: fuori dalla taratura, si chiede
        return "(coclee:" in fonte

    def kg_base(res):
        return res["carpenteria"]["kg_totale"] - res["carpenteria"].get("kg_bicoclea", 0) - res["carpenteria"].get("kg_extra", 0)
    tr = [(kg_base(c[3]), f(c[0]["rap_pezzo"]) / tar) for c in casi
          if int(c[0]["anno"]) < TEST_DA and f(c[0]["rap_pezzo"]) and c[1]["n_coclee"] == 1 and not speciale(c[0]) and not dubbio(c[2])]
    a_kg = st.median([h / kg for kg, h in tr])
    # minimi quadrati con intercetta, per confronto
    n = len(tr)
    mx, my = sum(k for k, _ in tr) / n, sum(h for _, h in tr) / n
    sl = sum((k - mx) * (h - my) for k, h in tr) / sum((k - mx) ** 2 for k, _ in tr)
    ic = my - sl * mx
    say("")
    say("B. COSTO contro consuntivi dello storico vasche (2022-2026, %d vasche con costo; %d con parametri dal testo d'offerta)" % (
        len(casi), sum(1 for c in casi if c[2].startswith("testo"))))
    say("  taratura ore officina su %d vasche 2022-2024: mediana %.3f ore/kg; retta %.3f ore/kg + %.0f ore" % (n, a_kg, sl, ic))
    usa_sl, usa_ic = (round(sl, 3), round(ic)) if ic > 0 else (round(a_kg, 3), 0)
    # bicoclea: carpenteria e ore in piu' rispetto al calcolo a peso della monococlea (vasche speciali escluse)
    eur = float(vs._regole()[1].get("costo_inox_kg", 3.0) or 3.0)
    kk, ko = [], []
    bic_usate = []
    for r, q, fonte, res in casi:
        if q["n_coclee"] >= 2 and int(r["anno"]) < TEST_DA and not speciale(r) and not dubbio(fonte) and f(r["mov_pezzo"]) and f(r["rap_pezzo"]):
            kgb = kg_base(res)
            mat = f(r["mov_pezzo"]) + (f(r["serv_pezzo"]) or 0)
            kk.append((mat - res["costo_acquisto"]) / (kgb * eur))
            ko.append((f(r["rap_pezzo"]) / tar) / (usa_sl * kgb + usa_ic))
            bic_usate.append(r["commessa"])
    k_kg = round(med(kk), 2) if kk else 1.0
    k_ore = round(med(ko), 2) if ko else 1.0
    say("  bicoclea (%d vasche 2022-2024, speciali e dubbie escluse: %s): carpenteria x %.2f, ore officina x %.2f rispetto al calcolo della monococlea" % (
        len(kk), " ".join(bic_usate), k_kg, k_ore))
    say("     dubbie (testo d'offerta e storico non d'accordo sulle coclee): %s" % (
        " ".join("%s %s (%s)" % (r["commessa"], r["cliente"], fonte.split("(")[-1].rstrip(")")) for r, q, fonte, res in casi if dubbio(fonte)) or "nessuna"))
    if scrivi:
        import openpyxl
        path = vs.REGOLE
        wb = openpyxl.load_workbook(path)
        ws = wb["Lavoro"]
        imposta(ws, "ore_kg_officina", usa_sl, "tarato da 03_prova.py su %d consuntivi monococlea 2022-2024 (rapportini / %.1f euro): ore = %.3f x kg + %d" % (
            n, tar, usa_sl, usa_ic), "ore per kg di carpenteria")
        imposta(ws, "ore_fisse_officina", usa_ic, "tarato da 03_prova.py (termine fisso della stessa retta)", "ore")
        imposta(ws, "fattore_bicoclea_ore", k_ore, "tarato da 03_prova.py su %d consuntivi bicoclea 2022-2024 (%s): ore vere / ore della retta sui kg della monococlea" % (
            len(ko), " ".join(bic_usate)), "")
        imposta(wb["Carpenteria"], "fattore_bicoclea_kg", k_kg,
                "tarato da 03_prova.py su %d consuntivi bicoclea 2022-2024 (%s): (materiali veri - commerciali) / carpenteria a peso" % (len(kk), " ".join(bic_usate)), "")
        wb.save(path)
        vs._cache.clear()
        say("  scritto in regole_VS.xlsx: ore_kg_officina %s, ore_fisse_officina %s, fattore_bicoclea_ore %s, fattore_bicoclea_kg %s" % (
            usa_sl, usa_ic, k_ore, k_kg))
    # controllo: i valori del foglio sono quelli appena tarati (altrimenti la prova sotto misura un'altra cosa)
    lav2, carp2 = vs._regole()[2], vs._regole()[1]
    diversi = [(k, a, b_) for k, a, b_ in (("ore_kg_officina", float(lav2.get("ore_kg_officina") or 0), usa_sl),
                                            ("ore_fisse_officina", float(lav2.get("ore_fisse_officina") or 0), usa_ic),
                                            ("fattore_bicoclea_ore", float(lav2.get("fattore_bicoclea_ore") or 1), k_ore),
                                            ("fattore_bicoclea_kg", float(carp2.get("fattore_bicoclea_kg") or 1), k_kg)) if abs(a - b_) > 0.005]
    if diversi:
        say("  ATTENZIONE: il foglio regole ha valori diversi dalla taratura (lanciare con --scrivi): %s" % diversi)
    # la prova usa il calcolo vero del configuratore (configura), non una formula rifatta qui
    righe = []
    for r, q, fonte, _res in casi:
        res = vs.configura(q)
        kg = res["carpenteria"]["kg_totale"]
        ore = res["ore_dettaglio"]["officina"]
        mat = res["costo_acquisto"] + res["costo_carpenteria"]
        costo = mat + ore * tar
        mov = f(r["mov_pezzo"])
        serv = f(r["serv_pezzo"])
        righe.append({"anno": int(r["anno"]), "commessa": r["commessa"], "vasca": r["vasca"], "cliente": r["cliente"], "offerta": r["offerta_onda"],
                      "fonte_parametri": fonte, "L": q["L"], "W": q["W"], "n_coclee": q["n_coclee"], "kg_config": kg,
                      "ore_config": round(ore), "ore_consuntivo": round(f(r["rap_pezzo"]) / tar) if f(r["rap_pezzo"]) else None,
                      "materiali_config": round(mat), "materiali_consuntivo": round(mov + (serv or 0)) if mov else None,
                      "costo_config": round(costo), "costo_consuntivo": f(r["costo_pezzo"]),
                      "errore_pct": round(err(costo, f(r["costo_pezzo"])), 1), "venduto_pezzo": f(r["venduto_pezzo"]),
                      "speciale": speciale(r), "dubbio": dubbio(fonte), "note": r["note"][:80]})
    with open(os.path.join(DATI, "prova_costo.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(righe[0]), delimiter=";")
        w.writeheader()
        w.writerows(righe)
    say("  (escluse dal confronto %d vasche speciali: rulli dosatori, quattro coclee indipendenti; %d dubbie)" % (
        sum(1 for r in righe if r["speciale"]), sum(1 for r in righe if r["dubbio"] and not r["speciale"])))
    for nome, gr in (("taratura 2022-2024", [r for r in righe if r["anno"] < TEST_DA and not r["speciale"] and not r["dubbio"]]),
                     ("prova 2025-2026", [r for r in righe if r["anno"] >= TEST_DA and not r["speciale"] and not r["dubbio"]])):
        e = [r["errore_pct"] for r in gr]
        em = [err(r["materiali_config"], r["materiali_consuntivo"]) for r in gr if r["materiali_consuntivo"]]
        eo = [err(r["ore_config"], r["ore_consuntivo"]) for r in gr if r["ore_consuntivo"]]
        say("  %s: %d vasche | costo: mediano %+.1f%%, assoluto mediano %.1f%%, entro 15%% %.0f%% | materiali+servizi mediano %+.1f%% | ore mediano %+.1f%%" % (
            nome, len(gr), med(e), med([abs(x) for x in e]), quota(e, 15), med(em), med(eo)))
        for c in (1, 2):
            g2 = [r["errore_pct"] for r in gr if r["n_coclee"] == c]
            if g2:
                say("     %s: %d vasche, assoluto mediano %.1f%%, mediano %+.1f%%" % ("monococlea" if c == 1 else "bicoclea", len(g2),
                                                                                       med([abs(x) for x in g2]), med(g2)))
    rv = [r["venduto_pezzo"] / r["costo_consuntivo"] for r in righe if r["venduto_pezzo"]]
    say("  venduto / costo a consuntivo, mediana %.2f su %d vasche (il configuratore usa 1,41 dei fogli a mano)" % (med(rv), len(rv)))
    for c in (1, 2):
        rc = [r["venduto_pezzo"] / r["costo_consuntivo"] for r in righe if r["venduto_pezzo"] and r["n_coclee"] == c and not r["speciale"] and not r["dubbio"]]
        rk = [r["venduto_pezzo"] / r["costo_config"] for r in righe if r["venduto_pezzo"] and r["n_coclee"] == c and not r["speciale"] and not r["dubbio"]]
        if rc:
            say("     %s: venduto / costo vero %.2f, venduto / costo del configuratore %.2f (%d vasche)" % (
                "monococlea" if c == 1 else "bicoclea", med(rc), med(rk), len(rc)))
    return righe


# ------------------------------------------------------------------ C. prezzo
def prova_prezzo():
    M = [r for r in csv.DictReader(open(MISURA89, encoding="utf-8-sig"), delimiter=";") if r["famiglia"] == "VSS"]
    voci = {}
    csv.field_size_limit(10 ** 8)
    serve = {(r["percorso"], r["riga_n"]) for r in M}
    with open(RIGHE_OFF, encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            k = (r["percorso"], r["riga_n"])
            if k in serve:
                voci[k] = r
    righe = []
    salt = defaultdict(int)
    for m in M:
        v = voci.get((m["percorso"], m["riga_n"]))
        if not v:
            salt["testo non trovato"] += 1
            continue
        t = v["descrizione"]
        mq = re.match(r"\s*n°\s*0?(\d+)", t, re.I)
        qn = int(mq.group(1)) if mq else 1
        p = testo_vs.leggi(t)
        if not p["L"] or not p["W"] or not p.get("H_opp"):
            salt["misure mancanti nel testo"] += 1
            continue
        q = vs.parametri_da_testo(p)
        q["cliente"] = m["cliente"]
        an, num = int(m["anno"]), int(re.sub(r"\D", "", m["numero_offerta"].split("_")[0]) or 0)
        q["_prima_di"] = (an, num)          # solo offerte precedenti come ancore
        res = vs.configura(q)
        vero = f(m["prezzo_vero"])
        ps = res["prezzo_stimato"]
        p_anc = ps["valore"] if ps.get("ancore") else None
        extra = bool(p.get("aisi316") or p.get("kit_montaggio") or (p.get("protezione") in ("motorizzata", "altra")) or p["n_coclee"] >= 3)
        righe.append({"offerta": m["numero_offerta"], "anno": m["anno"], "cliente": m["cliente"], "canale": m["canale"], "esito": m["esito"],
                      "quantita_testo": qn, "L": q["L"], "W": q["W"], "H": "%d/%d" % (q["H_opp"], q["H_sc"]), "n_coclee": q["n_coclee"],
                      "voci_fuori_regole": extra, "prezzo_vero": vero, "stima_89": f(m["stima"]), "errore_89_pct": f(m["errore_pct"]),
                      "costo_config": res["costo_totale"], "prezzo_da_costo": ps["da_costo"],
                      "errore_costo_pct": round(err(ps["da_costo"], vero), 1) if vero else None,
                      "prezzo_ancore": p_anc, "errore_ancore_pct": round(err(p_anc, vero), 1) if (vero and p_anc) else None,
                      "ancore_stesso_cliente": sum(1 for a in ps.get("ancore", []) if a["stesso_cliente"]),
                      "ancore": " ".join("%s(%s)" % (a["offerta"], round(a["prezzo"])) for a in ps.get("ancore", [])),
                      "prezzo_config": ps["valore"], "errore_config_pct": round(err(ps["valore"], vero), 1) if vero else None})
    with open(os.path.join(DATI, "prova_prezzo.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(righe[0]), delimiter=";")
        w.writeheader()
        w.writerows(righe)
    say("")
    say("C. PREZZO contro offerte VSS 2025-2026 della misura 89 (%d righe; scartate: %s)" % (len(righe), dict(salt)))

    def riga(nome, gr):
        if not gr:
            return
        e = [r["errore_costo_pct"] for r in gr]
        ea = [r["errore_ancore_pct"] for r in gr]
        e8 = [abs(r["errore_89_pct"]) for r in gr if r["errore_89_pct"] is not None]
        say("  %s: %d | da costo x1,41: ass. mediano %.1f%% (mediano %+.1f%%, entro 10%% %.0f%%) | offerte simili: ass. mediano %.1f%% (mediano %+.1f%%, entro 10%% %.0f%%, %d con ancore)"
            " | stimatore 89: ass. mediano %.1f%% (entro 10%% %.0f%%)" % (
                nome, len(gr), med([abs(x) for x in e]), med(e), quota(e, 10), med([abs(x) for x in ea if x is not None]) or 0, med(ea) or 0,
                quota(ea, 10) or 0, sum(1 for x in ea if x is not None), med(e8), quota(e8, 10)))
    base = [r for r in righe if r["quantita_testo"] == 1 and not r["voci_fuori_regole"]]
    riga("tutte", righe)
    riga("una vasca, senza voci fuori regole", base)
    for c in sorted({r["canale"] for r in base}):
        riga("  canale " + c, [r for r in base if r["canale"] == c])
    for n in (1, 2):
        riga("  " + ("monococlea" if n == 1 else "bicoclea"), [r for r in base if r["n_coclee"] == n])
    return righe


def prova_rapporti():
    """D. Prezzo offerto / costo del configuratore, per anno, monococlea e bicoclea (tutte le 891 offerte con prezzo)."""
    by = defaultdict(list)
    for a in vs._ancore():
        by[(a["anno"], a["NCO"])].append((a["prezzo"] - a["extra"]) / a["costo"])
    say("")
    say("D. PREZZO OFFERTO / COSTO DEL CONFIGURATORE (prezzi dell'anno, costi a regole di oggi)")
    for an in sorted({k[0] for k in by}):
        m, b_ = by.get((an, 1), []), by.get((an, 2), [])
        say("  %d: monococlea %s (%d) | bicoclea %s (%d)" % (an, "%.2f" % med(m) if m else "-", len(m), "%.2f" % med(b_) if b_ else "-", len(b_)))
    rec = lambda c: [x for (an, n), xs in by.items() if an >= 2022 and n == c for x in xs]  # noqa: E731
    say("  2022-2026: monococlea %.2f (%d), bicoclea %.2f (%d)" % (med(rec(1)), len(rec(1)), med(rec(2)), len(rec(2))))


def main():
    scrivi = "--scrivi" in sys.argv
    prova_distinta()
    prova_costo(scrivi)
    prova_prezzo()
    prova_rapporti()
    with open(os.path.join(DATI, "prova_riepilogo.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
