# -*- coding: utf-8 -*-
"""Famiglia COC: coclee (trasportatori ed elevatori a coclea, canala a U, a V, bicoclea).

Regole in regole\\regole_COC.xlsx (canale, potenze, motori, distinta, voci di listino, testo, ore).
Prezzo di vendita dal foglio COC del listino 2026 (canala al metro piu' le voci scelte), acquisti dall'anagrafica Onda.
Disegno: foglio 1 = vista laterale quotata e sezione della canala, poi la distinta.
"""
import json
import math
import os
import re

from . import anagrafica, listino, regole
from .base import DATI, REGOLE, USCITE, campo, chiudi_distinta, nome_file, normalizza_parametri, per_canale, risultato
from .foglio import Disegno, Vista, assicura_cartella, oggi
from .comuni import csv_distinta as _csv, fogli_distinta as _foglio_distinta, prezzo_anagrafica as _prezzo

SIGLA = "COC"
NOME = "Coclea COC (trasportatore o elevatore)"
FILE_REGOLE = os.path.join(REGOLE, "regole_COC.xlsx")
KW_LISTINO = [2.2, 3.0, 4.0, 5.5, 7.5, 11.0, 15.0, 18.5, 22.0]
PRODOTTI = ["vinaccia esausta", "vinaccia fermentata", "raspi", "uva", "uva pigiata", "scarti di filtrazione", "altro"]


def classe_prodotto(testo):
    """Classe del prodotto usata dalle regole di potenza (stessa funzione della prova, prove\\leggi_offerte_coc.py)."""
    t = (testo or "").lower()
    if "vinacc" in t:
        return "vinaccia"
    if "rasp" in t:
        return "raspi"
    if re.search(r"\buva\b|pigiat|mosto", t):
        return "uva"
    if "filtr" in t or "fecc" in t:
        return "scarti di filtrazione"
    return "altro" if t.strip() else ""

SEZIONI = [("U200", "U ø200 p200 albero 60"), ("U300_200", "U ø300 p200 albero 90"), ("U300", "U ø300 p300 albero 90"),
           ("U400_300", "U ø400 p300 albero 114"), ("U400", "U ø400 p400 albero 114"), ("U500", "U ø500 p400 albero 168"),
           ("U600", "U ø600 p400 albero 168"), ("V300", "V ø300 p300 albero 90"), ("V400", "V ø400 p400 albero 114"),
           ("V400G", "V grande ø400 p400 albero 114"), ("V500", "V ø500 p400 albero 168"),
           ("B400_300", "bicoclea ø400 p300 albero 114"), ("B400", "bicoclea ø400 p400 albero 114"), ("B500", "bicoclea ø500 p400 albero 168")]


def parametri():
    auto = ["auto"] + [str(k) for k in range(0, 7)]
    return [
        campo("TIPO", "Tipo", "scelta", "elevatore", [("elevatore", "elevatore (90 g/min)"), ("trasportatore", "trasportatore (30 g/min)")]),
        campo("SEZIONE", "Canala e coclea", "scelta", "U400", SEZIONI, aiuto="canala a U, a V o bicoclea; diametro, passo, albero"),
        campo("L", "Lunghezza utile", "intero", 7000, minimo=1000, massimo=30000, passo=100, unita="mm"),
        campo("LARG_T", "Larghezza max canala nel testo", "intero", 0, minimo=0, massimo=4000, unita="mm",
              aiuto="0 = misura piu' frequente nelle offerte (foglio Canale); per canale larghe o a disegno scrivere la misura"),
        campo("ALT_T", "Altezza max canala nel testo", "intero", 0, minimo=0, massimo=4000, unita="mm", aiuto="0 = dal foglio Canale"),
        campo("INCL", "Inclinazione di lavoro", "intero", 35, minimo=0, massimo=60, unita="°", aiuto="solo elevatore; 0 = non scritta"),
        campo("KW", "Potenza per motore", "scelta", "auto", ["auto"] + ["%g" % k for k in (1.5, 2.2, 3.0, 4.0, 5.5, 7.5, 9.2, 11.0, 15.0, 18.5, 22.0)],
              unita="kW", aiuto="auto = potenza piu' frequente nelle offerte passate per tipo, canala, diametro, prodotto e lunghezza (foglio Potenze)",
              gruppo="Motore"),
        campo("COFANO", "Cofano motorizzazione", "si_no", False, gruppo="Motore"),
        campo("MAT", "Materiale", "scelta", "AISI304", ["AISI304", "AISI316"], gruppo="Costruzione"),
        campo("SUPPORTI", "Supporti intermedi", "scelta", "auto", auto, aiuto="auto = dalla lunghezza, per canala e diametro (foglio Supporti)",
              gruppo="Costruzione"),
        campo("TRONCONI", "Tronconi", "scelta", "auto", ["auto", "1", "2", "3", "4"], gruppo="Costruzione"),
        campo("PROFILO", "Profilo antiusura in polietilene", "si_no", False, gruppo="Costruzione"),
        campo("COPERTURA", "Copertura", "scelta", "lamiera", ["nessuna", "lamiera", "grigliato", "rete", "policarbonato"], gruppo="Costruzione"),
        campo("CARICO", "Carico", "scelta", "tramoggia", [("nessuno", "nessuno"), ("tramoggia", "tramoggia 600x600"),
                                                         ("tramoggia_grande", "tramoggia 1200x1200"), ("flangiato", "ingresso flangiato"),
                                                         ("tunnel", "tunnel di carico flangiato")], gruppo="Carico e scarico"),
        campo("SCARICO", "Scarico", "scelta", "basso", [("basso", "verso il basso"), ("assiale", "assiale con flangia")], gruppo="Carico e scarico"),
        campo("SCIVOLO", "Scivolo di scarico", "scelta", "nessuno", ["nessuno", "manuale", "motorizzato"], gruppo="Carico e scarico"),
        campo("CAVALLETTO", "Cavalletto", "scelta", "auto", [("auto", "auto (si per elevatore)"), ("si", "si"), ("no", "no")], gruppo="Appoggi"),
        campo("RUOTE", "Ruote girevoli", "si_no", False, gruppo="Appoggi"),
        campo("LAVAGGIO", "Sistema di lavaggio", "si_no", False, gruppo="Accessori"),
        campo("PORTE", "Porte d'ispezione", "intero", 0, minimo=0, massimo=6, gruppo="Accessori"),
        campo("SGRONDO", "Sgrondo acqua con vasca", "si_no", False, gruppo="Accessori"),
        campo("QTA", "Quantita'", "intero", 1, minimo=1, massimo=20, gruppo="Offerta"),
        campo("PRODOTTO", "Prodotto", "scelta", "vinaccia esausta", PRODOTTI, aiuto="entra nel testo e nella scelta della potenza", gruppo="Offerta"),
        campo("PRODOTTO_ALTRO", "Prodotto, se altro", "testo", "", aiuto="es. scarti di pomodoro", gruppo="Offerta"),
        campo("OFFERTA", "Numero offerta", "testo", "", gruppo="Offerta"),
        campo("CLIENTE", "Cliente", "testo", "", gruppo="Offerta"),
    ]


def _ambiente(p, R):
    can = next(r for r in R["Canale"] if r["chiave"] == p["SEZIONE"])
    o = {r["voce"]: float(r["valore"]) for r in R["Ore"]}
    L = int(p["L"])
    canala = can["canala"]
    D = int(can["D"])
    n_coc = 2 if canala == "bicoclea" else 1
    tipo = p["TIPO"]
    prodotto = (p.get("PRODOTTO_ALTRO") or "").strip() if p.get("PRODOTTO") == "altro" else (p.get("PRODOTTO") or "").strip()
    classe = classe_prodotto(prodotto)
    kw_regola = ""
    if p["KW"] == "auto":
        kw, kw_regola = _kw_auto(R, tipo, canala, D, classe, L)
    else:
        kw = float(p["KW"])
    albero = int(can["albero"])
    mot = next((r for r in R["Motori"] if albero <= float(r["albero_max"]) and kw <= float(r["kw_max"]) + 1e-6), None) or \
        {"riduttore": "", "braccio": "", "trasmissione": "", "stato": "da trovare", "fonte": ""}
    kwl = next((x for x in KW_LISTINO if x >= kw - 1e-6), KW_LISTINO[-1])
    k = KW_LISTINO.index(kwl)
    mnum = 2 * k + (1 if tipo == "trasportatore" else 2)
    mcod = "M%d" % mnum
    mdes = (listino.coc().get(mcod) or {}).get("descrizione", "").lower()
    rid = "ad assi ortogonali" if "ortogonal" in mdes else "epicicloidale" if "epicicl" in mdes else "a vite senza fine"
    sup_regola = ""
    if p["SUPPORTI"] == "auto":
        sup, sup_regola = _supporti_auto(R, canala, D, L, o)
    else:
        sup = int(p["SUPPORTI"])
    tro = max(1, math.ceil(L / o["mm_troncone"])) if p["TRONCONI"] == "auto" else int(p["TRONCONI"])
    giunz = max(0, math.ceil(L / o["mm_barra_tubo"]) - 1)
    cav = (tipo == "elevatore") if p["CAVALLETTO"] == "auto" else p["CAVALLETTO"] == "si"
    cvcod = "CV1" if tipo == "trasportatore" else "CV2" if L <= 2000 else "CV3" if L <= 4000 else "CV4" if L <= 7000 else "CV5"
    amb = {"TIPO": tipo, "CANALA": canala, "D": D, "P": int(can["P"]), "ALBERO": int(can["albero"]), "L": L, "N_COC": n_coc,
           "N_MOT": n_coc, "KW": kw, "KWT": ("%g" % kw).replace(".", ","), "SUPPORTI": sup, "GIUNZ_LIBERE": max(0, giunz - sup),
           "TRONCONI": tro, "SCARICO": p["SCARICO"], "CARICO": p["CARICO"], "COPERTURA": p["COPERTURA"], "CAVALLETTO": cav,
           "COFANO": bool(p["COFANO"]), "PROFILO": bool(p["PROFILO"]), "SCIVOLO": p["SCIVOLO"], "LAVAGGIO": bool(p["LAVAGGIO"]),
           "PORTE": int(p["PORTE"]), "SGRONDO": bool(p["SGRONDO"]), "RUOTE": bool(p["RUOTE"]), "INOX316": p["MAT"] == "AISI316",
           "MAT": p["MAT"], "SP": "2.0" if D < 500 else "2.5", "LARG": int(p.get("LARG_T") or 0) or int(can["testo_larg"]), "ALT": int(p.get("ALT_T") or 0) or int(can["testo_alt"]),
           "INCL": int(p["INCL"]) if tipo == "elevatore" else 0, "PRODOTTO": prodotto, "CLASSE": classe, "QTA": int(p["QTA"]),
           "KW_REGOLA": kw_regola, "SUP_REGOLA": sup_regola,
           "CAN": can, "MOT": mot, "MOTORE": "MMEIE3-%.1fKW" % kw, "KWL": kwl,
           "TRASM": "TR-0015-R4" if n_coc == 2 else mot["trasmissione"], "MCOD": mcod, "MNUM": mnum, "GIRI": 30 if tipo == "trasportatore" else 90, "RID_DES": rid,
           "GSUP": "G%d" % {200: 1, 300: 2, 400: 3, 500: 4, 600: 4}[D], "GLIB": "G%d" % {200: 5, 300: 5, 400: 6, 500: 7, 600: 7}[D],
           "LISTINO_GIUNZ_LIBERE": bool(o.get("listino_giunzioni_libere", 0)),
           "CAV_DES": (listino.coc().get(cvcod) or {}).get("descrizione", ""), "ORE": o}
    return amb


def _kw_auto(R, tipo, canala, D, classe, L):
    """Foglio Potenze: prima tipo, canala, diametro e prodotto; poi lo stesso con prodotto "tutti"; per V e bicoclea senza righe, la canala a U."""
    righe = R["Potenze"]
    ordine = [(canala, classe), (canala, "tutti")]
    if canala != "U":
        ordine += [("U", classe), ("U", "tutti")]
    for can, cl in ordine:
        if not cl:
            continue
        cand = [r for r in righe if r["tipo"] == tipo and r["canala"] == can and int(r["D"]) == D and (r.get("prodotto") or "tutti") == cl]
        if cand:
            cand.sort(key=lambda r: float(r["L_max"]))
            r = next((r for r in cand if L <= float(r["L_max"])), cand[-1])
            return float(r["kw"]), "foglio Potenze, %s %s ø%d, prodotto %s, fino a L=%s (%s offerte nel gruppo)" % (
                tipo, can, D, cl, "oltre" if float(r["L_max"]) >= 99999 else "%d" % float(r["L_max"]), r.get("offerte_gruppo") or "?")
    return 5.5, "nessuna riga nel foglio Potenze: 5,5 kW di riserva, da scegliere a mano"


def _supporti_auto(R, canala, D, L, o):
    """Foglio Supporti: il primo dopo primo_dopo mm, poi uno ogni ogni mm; per canala e diametro, poi canala, poi tutte."""
    righe = R.get("Supporti") or []
    for can, d in ((canala, str(D)), (canala, "tutti"), ("tutte", "tutti")):
        r = next((r for r in righe if str(r["canala"]) == can and str(r["D"]) == d), None)
        if r:
            a, b = float(r["primo_dopo"]), float(r["ogni"])
            return max(0, math.ceil((L - a) / b)), "foglio Supporti %s ø%s, primo dopo %d mm poi ogni %d mm" % (can, d, a, b)
    return max(0, math.ceil((L - 5000) / o["mm_supporto"])), "riserva del foglio Ore (mm_supporto)"


def _listino(R, amb):
    lis = listino.coc()
    righe, note = [], []
    for r in R["Listino"]:
        try:
            if not regole.valuta(r.get("condizione"), amb, True):
                continue
            q = regole.valuta(r.get("quantita"), amb, 1)
        except Exception as e:  # noqa: BLE001
            note.append("riga di listino %s: %s" % (r.get("codice"), e))
            continue
        if not q:
            continue
        cod = regole.sostituisci(r.get("codice"), amb).strip()
        v = lis.get(cod)
        if not v:
            note.append("voce %s non trovata nel listino" % cod)
            continue
        righe.append({"voce": "%s - %s" % (cod, v["descrizione"]), "codice_listino": cod, "qta": round(q, 2), "um": v["um"],
                      "prezzo": v["prezzo"], "importo": round(q * v["prezzo"], 2), "fonte": "listino 2026, foglio COC"})
    if amb["KW"] not in KW_LISTINO:
        note.append("%s kW non e' nel listino: prezzo della voce %s (%s kW)" % (amb["KWT"], amb["MCOD"], ("%g" % amb["KWL"]).replace(".", ",")))
    if amb["INOX316"]:
        note.append("AISI316: il listino non ha un sovrapprezzo, da fare a parte")
    q = amb["QTA"]
    tot1 = round(sum(r["importo"] for r in righe), 2)
    sc = lis.get("_sconto_pct")
    return {"righe": righe, "totale_cad": tot1, "quantita": q, "totale": round(tot1 * q, 2), "sconto_foglio_pct": sc,
            "netto_foglio": round(tot1 * q * (1 - sc / 100.0), 2) if sc else None,
            "note": note + (["il foglio COC riporta in fondo uno sconto del %g%%: il netto e' quello del foglio, non una politica nuova" % sc] if sc else [])}


def configura(param, uscite=None):
    p, avvisi = normalizza_parametri(parametri(), param)
    R = regole.leggi(FILE_REGOLE)
    amb = _ambiente(p, R)
    righe, err = regole.applica_distinta(R["Distinta"], amb, _prezzo)
    for r in righe:                                  # riga senza codice: dice perche' (carpenteria non in anagrafica, domanda C07)
        if not r.get("fonte") and r.get("stato") == "da trovare":
            r["fonte"] = "nessun codice in anagrafica Onda; da chiedere all'ufficio tecnico (domanda C07)"
    avvisi += err
    if p["KW"] == "auto":
        avvisi.append("potenza %s kW per motore: %s" % (amb["KWT"], amb["KW_REGOLA"]))
    if p["SUPPORTI"] == "auto":
        avvisi.append("%d supporti intermedi: %s; %d tronconi dalla lunghezza" % (amb["SUPPORTI"], amb["SUP_REGOLA"], amb["TRONCONI"]))
    if amb["MOT"]["stato"] in ("da trovare", "da confermare"):
        avvisi.append("motorizzazione %s kW: codici %s" % (amb["KWT"], amb["MOT"]["stato"]))
    tot, cop = chiudi_distinta(righe)
    o = amb["ORE"]
    f = o["fattore_bicoclea"] if amb["N_COC"] == 2 else o["fattore_V"] if amb["CANALA"] == "V" else 1.0
    ore = round((o["ore_base"] + o["ore_per_metro"] * amb["L"] / 1000.0) * f, 1)
    lis = _listino(R, amb)
    lis["per_canale"] = per_canale(R.get("Canali"), lis["totale"])
    tr = regole.applica_testo(R["Testo"], amb)
    testo = tr[0] + "\n" + "\n".join("- " + t for t in tr[1:]) if tr else ""
    codice = "COC-CFG-%s-%d" % (p["SEZIONE"], amb["L"])
    titolo = "%s a %s %s ø%d p%d L=%d" % (amb["TIPO"].capitalize(), "bicoclea" if amb["N_COC"] == 2 else "coclea", amb["CANALA"] if amb["CANALA"] != "bicoclea" else "",
                                          amb["D"], amb["P"], amb["L"])
    titolo = titolo.replace("  ", " ")
    extra = {"png_fogli": [], "csv": None, "kw": amb["KW"], "supporti": amb["SUPPORTI"], "tronconi": amb["TRONCONI"],
             "regola_kw": amb["KW_REGOLA"], "regola_supporti": amb["SUP_REGOLA"], "classe_prodotto": amb["CLASSE"],
             "giunzioni_senza_supporto": amb["GIUNZ_LIBERE"], "voce_motore": amb["MCOD"], "quantita": amb["QTA"]}
    cons = _consuntivi()
    if cons:
        extra["confronto_consuntivi"] = cons
    dxf = png = None
    if uscite is not False:
        cart = assicura_cartella(uscite or USCITE)
        base = os.path.join(cart, nome_file(codice, p.get("OFFERTA")))
        dis = disegna(p, amb, righe, codice)
        dxf = dis.salva_dxf(base + ".dxf")
        for k in range(len(dis.fogli)):
            extra["png_fogli"].append(dis.salva_png(base + "_f%d.png" % (k + 1), k, 2000))
        png = extra["png_fogli"][0]
        extra["csv"] = _csv(base + "_distinta.csv", righe)
    return risultato(SIGLA, codice, titolo, p, righe, tot, ore, o["tariffa_oraria"], lis, dxf, png, testo, avvisi, cop, extra)


def _consuntivi():
    f = os.path.join(DATI, "consuntivi.json")
    if not os.path.exists(f):
        return None
    with open(f, encoding="utf-8") as h:
        return json.load(h).get("COC")


# ------------------------------------------------------------------ disegno
def disegna(p, amb, righe, codice):
    dis = Disegno()
    campi = {"DENOMINAZIONE": "%s COCLEA %s D%d L=%d" % (amb["TIPO"].upper(), amb["CANALA"].upper(), amb["D"], amb["L"]),
             "CODICE": codice, "OFFERTA": p.get("OFFERTA") or "", "CLIENTE": p.get("CLIENTE") or "", "DATA": oggi(),
             "DISEGNO": "configuratore FAVRIN_98", "REVISIONE": "0"}
    _foglio_vista(dis, p, amb, campi)
    _foglio_distinta(dis, righe, campi)
    return dis


def _foglio_vista(dis, p, amb, campi):
    L, D, A = amb["L"], amb["D"], math.radians(amb["INCL"])
    larg, alt = float(amb["CAN"]["larg"]), float(amb["CAN"]["alt"])
    u, n = (math.cos(A), math.sin(A)), (-math.sin(A), math.cos(A))
    f = dis.foglio("Vista quotata", 420.0, 297.0)
    h0 = 300.0 if amb["TIPO"] == "elevatore" else 450.0          # altezza del fondo canala in coda

    def P(x, y):                                     # x lungo la canala, y sopra il fondo
        return (x * u[0] + y * n[0], h0 + x * u[1] + y * n[1])

    m0 = P(L, alt * 0.2)
    motore = [m0, P(L + 700, alt * 0.2), P(L + 700, alt * 0.2 + 380), P(L, alt * 0.2 + 380)]
    tramoggia = []
    if amb["CARICO"] != "nessuno":
        b = 1200.0 if amb["CARICO"] == "tramoggia_grande" else 600.0
        t0, t1 = P(150, alt), P(150 + b, alt)
        tramoggia = [t0, (t0[0] - 200, t0[1] + 500), (t1[0] + 200, t1[1] + 500), t1]
    top = P(L, alt)
    ingombri = [(-600, 0), (L * u[0] + 1300, 0), P(0, alt), top, P(L, alt + 60), *motore, *tramoggia]
    xmin = min(x for x, _ in ingombri)
    xmax = max(x for x, _ in ingombri)
    ymax = max(y for _, y in ingombri)
    dist_L = max(x * n[0] + (y - h0) * n[1] - alt for x, y in motore + tramoggia)
    scale = (5, 10, 15, 20, 25, 30, 35, 40, 50, 60, 75, 100, 125, 150, 200, 250)
    s = next(x for x in scale if (xmax - xmin) / x <= 270 and ymax / x <= 120)
    y_tabella = 104
    y_libero = y_tabella + 3 + 3.5  # bordo superiore del titolo della tabella
    y_mezzo = (y_libero + f.H - 10) / 2
    h_titolo = 3.8
    dist_quota = max(8, dist_L / s + 5.5)
    y_titolo = max(top[1] / s + n[1] * dist_quota, ymax / s + 5) + 10
    v = Vista(f, (153 - (xmin + xmax) / (2 * s), y_mezzo - (y_titolo + h_titolo) / 2), s)

    # La sezione usa lo spazio a destra della vista, compresa la sua quota verticale.
    xmot = max(x for x, _ in motore)
    xq = max(top[0], xmot) + 7 * s
    destra_vista = v.P((xmax, 0))[0]
    if amb["INCL"]:
        destra_vista = max(destra_vista, v.P((xq, 0))[0] + 4)
    sx_sezione, dx_sezione = max(260, destra_vista + 6), f.W - 26
    y_min_sezione = -8 - 1.2 - 2.5  # linea di quota, distacco e testo della larghezza
    y_titolo_sezione = 14
    altezza_libera = f.H - 10 - y_libero - 20  # 10 mm sopra e sotto la sezione quotata
    ss = next((x for x in scale if (larg + 20) / x <= dx_sezione - sx_sezione
               and alt / x + y_titolo_sezione + h_titolo - y_min_sezione <= altezza_libera), scale[-1])
    y_max_sezione = alt / ss + y_titolo_sezione + h_titolo
    w = Vista(f, ((sx_sezione + dx_sezione) / 2, y_mezzo - (y_min_sezione + y_max_sezione) / 2), ss)

    f.cornice(dict(campi, SCALA="1:%d / 1:%d" % (s, ss)))
    f.testo((153, v.o[1] + y_titolo), "VISTA LATERALE 1:%d" % s, h_titolo, allinea="centro", grassetto=True)
    f.testo((w.o[0], w.o[1] + alt / ss + y_titolo_sezione), "SEZIONE CANALA 1:%d" % ss, h_titolo,
            allinea="centro", grassetto=True, larghezza=dx_sezione - sx_sezione)

    v.poli([P(0, 0), P(L, 0), P(L, alt), P(0, alt)], True, "MACCHINA")
    r = D / 2.0
    v.linea(P(-150, r + 40), P(L + 150, r + 40), "2ASSI")
    passo = float(amb["P"])
    k = 0.0
    nmax = 160
    step = max(passo, L / nmax)
    while k < L:                                       # spire accennate
        v.linea(P(k, 40), P(min(L, k + step / 2), 40 + 2 * r), "4NASCOSTA")
        k += step
    # supporti e flange
    for i in range(1, amb["SUPPORTI"] + 1):
        x = L * i / (amb["SUPPORTI"] + 1)
        v.linea(P(x, 0), P(x, alt + 60), "5SEZIONE")
    for i in range(1, amb["TRONCONI"]):
        x = L * i / amb["TRONCONI"]
        v.poli([P(x - 15, -40), P(x + 15, -40), P(x + 15, alt + 40), P(x - 15, alt + 40)], True, "MACCHINA")
    # motore in testa, carico in coda, scarico
    v.poli(motore, True, "MACCHINA")
    mx = (min(x for x, _ in motore) + max(x for x, _ in motore)) / 2
    my = max(y for _, y in motore)
    f.testo(v.P((mx, my + 3 * s)), "%s kW" % amb["KWT"], allinea="centro")
    if tramoggia:
        v.poli(tramoggia, layer="MACCHINA")
    if amb["SCARICO"] == "basso":
        s0, s1 = P(L - 400, 0), P(L - 50, 0)
        v.poli([s0, (s0[0], s0[1] - 300), (s1[0], s1[1] - 300), s1], False, "MACCHINA")
    else:
        e = P(L, 0)
        v.rett(e[0], e[1], e[0] + 60, e[1] + alt, "MACCHINA")
    # appoggi
    v.linea((-600, 0), (L * u[0] + 1300, 0), "2ASSI")
    if amb["TIPO"] == "elevatore" and amb["INCL"] > 0:
        for frac in (0.45, 0.8):
            a = P(L * frac, 0)
            v.linea(a, (a[0], 0), "MACCHINA")
            v.linea((a[0] - 25, 0), (a[0] - 25, a[1]), "MACCHINA")
        v.linea(P(0, 0), (P(0, 0)[0], 0), "MACCHINA")
    else:
        npied = 2 + amb["TRONCONI"]
        for i in range(npied):
            x = L * i / (npied - 1)
            a = P(x, 0)
            v.linea(a, (a[0], 0), "MACCHINA")
    # quote
    v.quota(P(0, alt), top, dist_quota, "L = %d" % L)
    if amb["INCL"]:
        # L'estremità del motore può intercettare il richiamo orizzontale alla testa.
        xrichiamo = xmot if min(y for _, y in motore) < top[1] < my else top[0]
        v.quota((xq, 0), (xq, top[1]), 0, "%d" % round(top[1]),
                riferimenti=((min(L * u[0] + 1300, xq - 3 * s), 0), (xrichiamo, top[1])), lato_testo=-1)
        f.quota_angolare(v.P(P(0, 0)), min(20, L / (3 * s)), 0, amb["INCL"], "%d°" % amb["INCL"])
    # sezione della canala
    _sezione(w, amb, larg, alt)
    w.quota((-larg / 2, 0), (larg / 2, 0), -8, "%d" % larg, lato_testo=-1)
    w.quota((larg / 2, 0), (larg / 2, alt), -8, "%d" % alt, lato_testo=-1)
    dati = [["Tipo", "%s, %s" % (amb["TIPO"], "%d g/min" % amb["GIRI"])], ["Canala", "%s %dx%d" % (amb["CANALA"], larg, alt)],
            ["Coclea", "ø%d p%d albero ø%d%s" % (amb["D"], amb["P"], amb["ALBERO"], " x2" if amb["N_COC"] == 2 else "")],
            ["Lunghezza utile", "%d mm" % L], ["Inclinazione", "%d°" % amb["INCL"] if amb["INCL"] else "-"],
            ["Motore", "%s kW%s (voce %s)" % (amb["KWT"], " x2" if amb["N_MOT"] == 2 else "", amb["MCOD"])],
            ["Supporti intermedi", "%d" % amb["SUPPORTI"]], ["Tronconi", "%d" % amb["TRONCONI"]], ["Materiale", amb["MAT"]],
            ["Copertura", amb["COPERTURA"]], ["Carico / scarico", "%s / %s" % (amb["CARICO"].replace("_", " "), amb["SCARICO"])]]
    f.tabella(16, y_tabella, [("Dato", 49), ("Valore", 122)], dati, h=5.1, titolo="DATI DELLA CONFIGURAZIONE",
              intestazione=False, valori_misti=(1,))
    f.nota()
    return f


def _sezione(w, amb, larg, alt):
    r = amb["D"] / 2.0
    ra = amb["ALBERO"] / 2.0
    if amb["CANALA"] == "U":
        g = r + 15
        yc = g + 5
        w.poli([(-g, alt), (-g, yc)], False, "MACCHINA")
        w.arco((0, yc), g, 180, 360, "MACCHINA")
        w.poli([(g, yc), (g, alt)], False, "MACCHINA")
        w.rett(-larg / 2, 0, -larg / 2 + 50, alt, "MACCHINA")
        w.rett(larg / 2 - 50, 0, larg / 2, alt, "MACCHINA")
        w.linea((-larg / 2, alt), (larg / 2, alt), "MACCHINA")
        centri = [(0, yc)]
    elif amb["CANALA"] == "V":
        g = r + 15
        yc = g + 5
        w.linea((-larg / 2, alt), (-g, yc))
        w.arco((0, yc), g, 180, 360, "MACCHINA")
        w.poli([(g, yc), (larg / 2, alt)], False, "MACCHINA")
        w.linea((-larg / 2, alt), (larg / 2, alt), "MACCHINA")
        w.linea((-larg / 2, 0), (larg / 2, 0), "MACCHINA")
        centri = [(0, yc)]
    else:
        g = r + 15
        yc = g + 5
        dx = r + 30
        w.poli([(-dx - g, alt), (-dx - g, yc)], False, "MACCHINA")
        w.arco((-dx, yc), g, 180, 360, "MACCHINA")
        w.arco((dx, yc), g, 180, 360, "MACCHINA")
        w.poli([(dx + g, yc), (dx + g, alt)], False, "MACCHINA")
        w.linea((-larg / 2, alt), (larg / 2, alt), "MACCHINA")
        w.rett(-larg / 2, 0, larg / 2, 50, "MACCHINA")
        centri = [(-dx, yc), (dx, yc)]
    for c in centri:
        w.cerchio(c, r, "4NASCOSTA")
        w.cerchio(c, ra, "MACCHINA")
        w.linea((c[0] - r - 30, c[1]), (c[0] + r + 30, c[1]), "2ASSI")
        w.linea((c[0], c[1] - r - 30), (c[0], c[1] + r + 30), "2ASSI")
    if amb["COPERTURA"] != "nessuna":
        w.rett(-larg / 2 - 10, alt, larg / 2 + 10, alt + 15, "5SEZIONE")
