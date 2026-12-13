# -*- coding: utf-8 -*-
"""Famiglia NU: nastro elevatore per uva (larghezza 300, 500, 700; interasse 2500-7500, oltre a offerta).

Seconda versione: volume FAVRIN_101 (15/11/2026). Prima versione (chat 98) in FAVRIN_101_configuratore_nu\\prima_versione\\nu_98.py.
Regole in regole\\regole_NU.xlsx (distinta, potenze, motori e quadri, cavalletti, tavole NU-MAC, misure delle schede 2024, testo, ore),
generate da FAVRIN_101_configuratore_nu\\_sorgente\\10_regole_nu.py.
Prezzi d'acquisto dall'anagrafica Onda, prezzo di vendita dal foglio NU del listino 2026.
Disegno: foglio 1 = viste SolidWorks NU-MAC della taglia (o della piu' vicina con la stessa larghezza),
foglio 2 = vista laterale e dall'alto con le quote della configurazione, foglio 3 = distinta.
"""
import csv
import json
import math
import os

from . import anagrafica, listino, regole
from .base import DATI, REGOLE, USCITE, campo, chiudi_distinta, nome_file, normalizza_parametri, per_canale, risultato
from .foglio import Disegno, Vista, assicura_cartella, oggi

SIGLA = "NU"
NOME = "Nastro elevatore NU"
FILE_REGOLE = os.path.join(REGOLE, "regole_NU.xlsx")

TRAMOGGE = [("standard", "Tramoggia standard"), ("maggiorata", "Tramoggia maggiorata"),
            ("ribaltamento", "Tramoggia apribile a ribaltamento 1500x1300 mm"),
            ("cernita", "Tramoggia apribile per carico da tavolo cernita"), ("enoveneta", "Tramoggia ENOVENETA 1800x1800"),
            ("cma", "Tramoggia CMA")]
CAVALLETTI = [("idraulico", "Cavalletto con ruote e cilindro idraulico"), ("fisso_ruote", "Cavalletto fisso con ruote"),
              ("fisso_piedini", "Cavalletto fisso con piedini registrabili")]
# voce del foglio NU del listino 2026 (inizio della descrizione, minuscolo) per ogni scelta
VOCI = {"tram": {"standard": "tramoggia standard", "maggiorata": "tramoggia maggiorata", "ribaltamento": "tramoggia apribile a ribaltamento",
                 "cernita": "tramoggia apribile per carico", "enoveneta": "tramoggia enoveneta", "cma": "tramoggia cma"},
        "cav": {"idraulico": "cavalletto munito", "fisso_ruote": "cavalletto fisso con ruote", "fisso_piedini": "cavalletto fisso con piedini"},
        "quadro": {"onoff": "quadro elettrico on", "inverter": "quadro elettrico con inverter"},
        "scivolo": {"rotante": "scivolo rotante con regolazione", "rotante_catena": "scivolo rotante ad inclinazione"},
        "sgancio": "sgancio rapido", "fondo": "fondo nastro drenante", "proboscide": "proboscide", "tensione": "motore elettrico con tensione",
        "rull": "gruppo pigiante", "tamburi219": "tambui", "variatore": "variatore meccanico"}


def parametri():
    return [
        campo("W", "Larghezza palette", "scelta", 500, [300, 500, 700], unita="mm", aiuto="larghezza utile del tappeto"),
        campo("I", "Interasse tamburi", "intero", 4500, minimo=2500, massimo=7500, passo=500, unita="mm",
              aiuto="listino 2026 da 2500 a 7500; oltre si configura con tamburi D.219 e telaio rinforzato"),
        campo("KW", "Potenza motore", "scelta", "auto", ["auto", "1.1", "1.5", "2.2", "3.0"], unita="kW",
              aiuto="auto = dalle schede tecniche 2024 per larghezza e interasse", gruppo="Motore e quadro"),
        campo("QUADRO", "Quadro elettrico", "scelta", "onoff", [("onoff", "ON-OFF con fungo"), ("inverter", "con inverter"),
                                                                ("nessuno", "senza quadro (quasi macchina)")],
              aiuto="senza quadro: niente impianto elettrico, dichiarazione di incorporazione (come 365-26)", gruppo="Motore e quadro"),
        campo("TRAM", "Tramoggia di carico", "scelta", "standard", TRAMOGGE, gruppo="Carico e scarico"),
        campo("SCIVOLO", "Scarico", "scelta", "nessuno", [("nessuno", "tramoggia di scarico"), ("rotante", "scivolo rotante"),
                                                          ("rotante_catena", "scivolo rotante con catena")], gruppo="Carico e scarico"),
        campo("CAV", "Cavalletto", "scelta", "idraulico", CAVALLETTI, gruppo="Struttura"),
        campo("SGANCIO", "Sgancio rapido tamburo motore", "si_no", False, gruppo="Struttura"),
        campo("VARIATORE", "Variatore meccanico di velocità", "si_no", False, gruppo="Motore e quadro"),
        campo("FONDO", "Fondo drenante apribile 2000x1400", "si_no", False, gruppo="Accessori"),
        campo("PROBOSCIDE", "Proboscide di scarico in PVC", "si_no", False, gruppo="Accessori"),
        campo("TENSIONE", "Motore a tensione speciale", "si_no", False, gruppo="Accessori"),
        campo("RULL", "Gruppo pigiante RULL100", "si_no", False, gruppo="Accessori"),
        campo("PRODOTTO", "Prodotto (testo d'offerta)", "testo", "", aiuto="es. uva intera; vuoto = non scritto", gruppo="Offerta"),
        campo("OFFERTA", "Numero offerta", "testo", "", gruppo="Offerta"),
        campo("CLIENTE", "Cliente", "testo", "", gruppo="Offerta"),
    ]


def moduli(lc):
    """Scompone il tratto centrale nei moduli di fondo che esistono (3000, 2000, 1500): resto minimo, poi meno pezzi."""
    best = None
    for a in range(0, lc // 3000 + 1):
        for b in range(0, lc // 2000 + 1):
            for c in range(0, lc // 1500 + 1):
                s = 3000 * a + 2000 * b + 1500 * c
                if s > lc:
                    continue
                key = (lc - s, a + b + c)
                if best is None or key < best[0]:
                    best = (key, {3000: a, 2000: b, 1500: c})
    return best[1], best[0][0]


def _prezzo(cod):
    p, f = anagrafica.prezzo(cod)
    if p is None:
        r = anagrafica.esiste(cod)
        if r:
            return None, "in anagrafica senza prezzo (kit: prezzo nei componenti)"
        return None, "codice non trovato nelle stampe Onda"
    return p, f


def _voce(voci, chiave, W):
    for k, v in voci.items():
        if k.lower().startswith(chiave):
            return k, v.get(W)
    return None, None


def _ambiente(p, R):
    W, I = p["W"], p["I"]
    lc = I - 1000
    mod, resto = moduli(lc)
    if p["KW"] == "auto":
        kw = next(r["kw"] for r in R["Potenze"] if int(r["W"]) == W and I <= float(r["I_max"]))
    else:
        kw = float(p["KW"])
    # cavalletto: prima riga del foglio Cavalletti con I <= I_max (cilindro, pompa e taglia del kit)
    cavr = next((dict(r) for r in sorted(R.get("Cavalletti") or [], key=lambda r: float(r["I_max"])) if I <= float(r["I_max"])), {})
    for k in list(cavr):
        if cavr[k] is None:
            cavr[k] = ""
    cavl = int(cavr.get("CAVL") or 0) if cavr else (3500 if I <= 3500 else 5500 if I <= 5000 else 7000 if I <= 7500 else 0)
    tav = next((r for r in R.get("Tavole") or [] if int(r["W"]) == W and int(r["I"]) == I), None)
    amb = {"W": W, "I": I, "LC": lc, "MOD": mod, "RESTO": resto, "TRAM": p["TRAM"], "CAV": p["CAV"], "CAVL": cavl, "CAVR": cavr,
           "QUADRO": p["QUADRO"], "SGANCIO": bool(p["SGANCIO"]), "SCIVOLO": p["SCIVOLO"], "KW": float(kw),
           "VARIATORE": bool(p.get("VARIATORE")), "PROBOSCIDE": bool(p.get("PROBOSCIDE")), "TAVOLA": tav, "PRODOTTO": (p.get("PRODOTTO") or "").strip()}
    amb["MOT"] = {k: ("" if v is None else v) for k, v in (regole.scegli(R["Motori"], amb) or {}).items()}
    sch = [r for r in R["Schede"] if int(r["W"]) == W]
    vicina = min(sch, key=lambda r: abs(int(r["I"]) - I))
    amb["SCHEDA"] = vicina
    taglie = listino.nu()["taglie"]
    t = taglie.get(I) or taglie.get(str(I))
    h = (t or {}).get("h") or vicina["D_h_scarico"]
    hmin, hmax = [int(round(float(x))) for x in str(h).split("-")]
    if I not in taglie and str(I) not in taglie:      # fuori dalle taglie: scala l'altezza con l'interasse
        f = I / float(vicina["I"])
        hmin, hmax = int(round(hmin * f)), int(round(hmax * f))
    amb.update({"HMIN": hmin, "HMAX": hmax, "KWT": ("%g" % kw).replace(".", ","),
                "TRAM_G": vicina["tramoggia_G"], "PORT": "%d÷%d" % (int(vicina["portata_m3h"]), int(vicina["portata_var_m3h"]))})
    amb["TRAM_DES"] = dict(TRAMOGGE)[p["TRAM"]]
    return amb


def _listino(p, amb):
    L = listino.nu()
    W, I = p["W"], p["I"]
    taglie, voci = L["taglie"], L["voci"]
    righe, note = [], []
    t = taglie.get(I) or taglie.get(str(I))
    if t:
        righe.append({"voce": "Nastro NU %dx%d" % (W, I), "qta": 1, "prezzo": t[W] if W in t else t[str(W)], "fonte": "listino 2026, foglio NU"})
    else:
        ii = sorted(int(k) for k in taglie)
        su = [x for x in ii if x >= I]
        if su:
            x = su[0]
            righe.append({"voce": "Nastro NU %dx%d (prezzo della taglia %d)" % (W, I, x), "qta": 1, "prezzo": taglie[x][W],
                          "fonte": "listino 2026, taglia superiore"})
            note.append("interasse %d non in listino: prezzo della taglia %d" % (I, x))
        else:
            a, b = ii[-2], ii[-1]
            passo = (taglie[b][W] - taglie[a][W]) / (b - a)
            v = round(taglie[b][W] + passo * (I - b), -1)
            righe.append({"voce": "Nastro NU %dx%d (oltre il listino)" % (W, I), "qta": 1, "prezzo": v,
                          "fonte": "listino 2026 prolungato con il passo 7000-7500: da confermare"})
            note.append("interasse oltre 7500: prezzo prolungato dal listino, da confermare")
            k, v2 = _voce(voci, VOCI["tamburi219"], W)
            if k:
                righe.append({"voce": "Tamburi D.219 per NU L > 7500", "qta": 1, "prezzo": v2, "fonte": "listino 2026, foglio NU"})
    sel = [(VOCI["tram"][p["TRAM"]], True), (VOCI["cav"][p["CAV"]], True), (VOCI["quadro"].get(p["QUADRO"], ""), p["QUADRO"] != "nessuno"),
           (VOCI["scivolo"].get(p["SCIVOLO"], ""), p["SCIVOLO"] != "nessuno"), (VOCI["sgancio"], p["SGANCIO"]),
           (VOCI["fondo"], p["FONDO"]), (VOCI["proboscide"], p["PROBOSCIDE"]), (VOCI["tensione"], p["TENSIONE"]),
           (VOCI["rull"], p["RULL"]), (VOCI["variatore"], p.get("VARIATORE"))]
    for chiave, si in sel:
        if not si or not chiave:
            continue
        k, v = _voce(voci, chiave, W)
        if k:
            righe.append({"voce": k, "qta": 1, "prezzo": v, "fonte": "listino 2026, foglio NU"})
    for r in righe:
        r["importo"] = r["prezzo"] * r["qta"] if isinstance(r["prezzo"], (int, float)) else None
    tot = round(sum(r["importo"] or 0 for r in righe), 2)
    sc = L.get("_sconto_pct")
    return {"righe": righe, "totale": tot, "sconto_foglio_pct": sc,
            "netto_foglio": round(tot * (1 - sc / 100.0), 2) if sc else None,
            "note": note + (["il foglio NU riporta in fondo uno sconto del %g%%: il netto e' quello del foglio, non una politica nuova" % sc] if sc else [])}


def _ore(p, amb, R):
    o = {r["voce"]: float(r["valore"]) for r in R["Ore"]}
    ore = o["ore_base"] + o["ore_per_metro"] * (p["I"] - 4500) / 1000.0
    if p["SGANCIO"]:
        ore += o["ore_sgancio"]
    if p["QUADRO"] == "inverter":
        ore += o["ore_inverter"]
    if p["CAV"] == "idraulico":
        ore += 0
    return round(max(ore, 6.0), 1), o["tariffa_oraria"]


def configura(param, uscite=None):
    campi = parametri()
    p, avvisi = normalizza_parametri(campi, param)
    p["W"] = int(p["W"])
    R = regole.leggi(FILE_REGOLE)
    amb = _ambiente(p, R)
    righe, err = regole.applica_distinta(R["Distinta"], amb, _prezzo)
    for r in righe:                                   # la fonte puo' contenere {..} (righe dei fogli Motori e Cavalletti)
        if "{" in (r.get("fonte") or ""):
            r["fonte"] = regole.sostituisci(r["fonte"], amb)
    avvisi += err
    if amb["RESTO"]:
        avvisi.append("il tratto centrale di %d mm non si compone con i moduli 1500/2000/3000: mancano %d mm (domanda D02)" % (amb["LC"], amb["RESTO"]))
    if p["W"] != 500:
        avvisi.append("NU %d: i codici dei kit di carpenteria, tamburi e telaio esistono solo per il 500; le righe del %d sono 'da trovare' (domanda D01)"
                      % (p["W"], p["W"]))
    elif p["I"] != 4500:
        avvisi.append("interasse %d: kit centrale, telaio, kit quadro e tubo passacavi hanno il codice solo per il 4500 (domanda D03)" % p["I"])
    if p["QUADRO"] == "nessuno":
        avvisi.append("senza quadro: tolti quadro, kit quadro, staffa, passacavi e tubo D.20 (dedotto dalla 365-26, quasi macchina senza impianto elettrico; da confermare)")
    if amb["CAVL"] == 0 and p["CAV"] == "idraulico":
        avvisi.append("interasse oltre 7500: cavalletto rinforzato da disegnare")
    if p["KW"] == "auto":
        avvisi.append("potenza %s kW dalle schede tecniche 2024 (uguale alle tavole NU-MAC)" % amb["KWT"])
    tav = amb["TAVOLA"]
    if tav:
        avvisi.append("tavola SolidWorks della taglia: %s (%s)" % (tav["tavola"], tav["stato"]))
    else:
        avvisi.append("nessuna tavola NU-MAC nota per %dx%d (domanda D06)" % (p["W"], p["I"]))
    tot, cop = chiudi_distinta(righe)
    ore, tariffa = _ore(p, amb, R)
    lis = _listino(p, amb)
    lis["per_canale"] = per_canale(R.get("Canali"), lis["totale"])
    testo_righe = regole.applica_testo(R["Testo"], amb)
    testo = testo_righe[0] + "\n" + "\n".join("- " + t for t in testo_righe[1:]) if testo_righe else ""
    codice = "NU-CFG-%dx%d" % (p["W"], p["I"])
    titolo = "Nastro elevatore NU %dx%d" % (p["W"], p["I"])
    dxf = png = None
    extra = {"png_fogli": [], "csv": None, "vista_solidworks": None, "h_scarico": [amb["HMIN"], amb["HMAX"]], "kw": amb["KW"],
             "moduli_fondo": {str(k): v for k, v in amb["MOD"].items()}, "cavalletto_L": amb["CAVL"],
             "tavola_nu_mac": (amb["TAVOLA"] or {}).get("tavola"), "quadro_onoff": (amb["MOT"] or {}).get("quadro"),
             "cilindro": (amb["CAVR"] or {}).get("des_cilindro"), "pompa": (amb["CAVR"] or {}).get("des_pompa")}
    cons = _consuntivi()
    if cons:
        extra["confronto_consuntivi"] = cons
    if uscite is not False:
        cart = assicura_cartella(uscite or USCITE)
        base = os.path.join(cart, nome_file(codice, p.get("OFFERTA")))
        dis, info = disegna(p, amb, righe, codice)
        extra["vista_solidworks"] = info
        dxf = dis.salva_dxf(base + ".dxf")
        for k in range(len(dis.fogli)):
            extra["png_fogli"].append(dis.salva_png(base + "_f%d.png" % (k + 1), k, 2000))
        png = extra["png_fogli"][0]
        extra["csv"] = _csv(base + "_distinta.csv", righe)
    return risultato(SIGLA, codice, titolo, p, righe, tot, ore, tariffa, lis, dxf, png, testo, avvisi, cop, extra)


def _consuntivi():
    f = os.path.join(DATI, "consuntivi.json")
    if not os.path.exists(f):
        return None
    with open(f, encoding="utf-8") as h:
        return json.load(h).get("NU")


def _csv(path, righe):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["pos", "gruppo", "codice", "descrizione", "um", "qta", "prezzo", "importo", "stato", "fonte", "fonte_prezzo"])
        for r in righe:
            w.writerow([r["pos"], r["gruppo"], r["codice"], r["descrizione"], r["um"], str(r["qta"]).replace(".", ","),
                        "" if r["prezzo"] is None else ("%.2f" % r["prezzo"]).replace(".", ","),
                        "" if r["importo"] is None else ("%.2f" % r["importo"]).replace(".", ","), r["stato"], r["fonte"], r["fonte_prezzo"]])
    return path


# ------------------------------------------------------------------ disegno
def _vista_nu(W, I):
    """Vista NU-MAC con la stessa larghezza: quella esatta, altrimenti la piu' vicina per interasse."""
    f = os.path.join(DATI, "viste_nu.json")
    if not os.path.exists(f):
        return None
    with open(f, encoding="utf-8") as h:
        meta = [m for m in json.load(h) if m["W"] == W]
    if not meta:
        return None
    m = min(meta, key=lambda m: (abs(m["I"] - I), -m["I"]))
    return dict(m, esatta=(m["I"] == I))


def _foglio_solidworks(dis, m, campi):
    import numpy as np
    righe = [["Configurazione", campi["DENOMINAZIONE"]], ["Offerta / cliente", "%s / %s" % (campi["OFFERTA"] or "-", campi["CLIENTE"] or "-")],
             ["Vista", "%s R%d, %dx%d, scala %s" % (m["codice"], m["revisione"], m["W"], m["I"], m["scala"])]]
    if not m["esatta"]:
        righe.append(["Attenzione", "vista della taglia piu' vicina: quote vere al foglio 2"])
    x0, y0, x1, y1 = m["estensione"]
    W = max(420.0, math.ceil(x1 - x0 + 32))
    h = 5.3
    y_tabella = 16 + (y1 - y0) + 6 + len(righe) * h
    H = max(297.0, math.ceil(y_tabella + 22))
    dx, dy = (W - (x1 - x0)) / 2 - x0, 16 - y0
    f = dis.foglio("Viste SolidWorks %s" % m["codice"], W, H)
    with np.load(os.path.join(DATI, "viste_nu", m["codice"] + ".npz")) as d:
        f.importa_segmenti(d["seg"], d["col"], origine=(dx, dy), layer="SOLIDWORKS")
    with open(os.path.join(DATI, "viste_nu", m["codice"] + "_testi.json"), encoding="utf-8") as file:
        for x, y, hh, ang, s, ci in json.load(file):
            f.testo((x + dx, y + dy), s, hh, "SOLIDWORKS", rot=math.degrees(ang), colore=ci if 0 < ci < 256 else 256)
    f.rett(10, 10, W - 10, H - 10, "6CORNICE")
    f.tabella(16, y_tabella, [("", 49), ("", W - 81)], righe, h=h,
              titolo="TAVOLA SOLIDWORKS", intestazione=False)
    return f


def disegna(p, amb, righe, codice):
    W, I = p["W"], p["I"]
    dis = Disegno()
    campi = {"DENOMINAZIONE": "NASTRO ELEVATORE NU %dx%d" % (W, I), "CODICE": codice, "OFFERTA": p.get("OFFERTA") or "",
             "CLIENTE": p.get("CLIENTE") or "", "DATA": oggi(), "DISEGNO": "configuratore FAVRIN_98", "REVISIONE": "0"}
    m = _vista_nu(W, I)
    info = None
    if m:
        _foglio_solidworks(dis, m, campi)
        info = {"codice": m["codice"], "revisione": m["revisione"], "W": m["W"], "I": m["I"], "esatta": m["esatta"]}
    _foglio_quotato(dis, p, amb, campi)
    _foglio_distinta(dis, righe, campi)
    return dis, info


def _foglio_quotato(dis, p, amb, campi):
    W, I = p["W"], p["I"]
    hmin, hmax = amb["HMIN"], amb["HMAX"]
    amin = math.degrees(math.asin(min(1, (hmin + 50) / I)))      # H = I sin(a) - 50 (viste NU-MAC)
    amax = math.degrees(math.asin(min(1, (hmax + 50) / I)))
    minimo, massimo = math.radians(amin), math.radians(amax)
    Lp = I * math.cos(minimo)
    sch = amb["SCHEDA"]
    wt = W + 70
    tw = float(amb["TRAM_G"]) if p["TRAM"] == "standard" else {"maggiorata": 1500, "ribaltamento": 1300, "cernita": 1200, "enoveneta": 1800, "cma": 1500}[p["TRAM"]]
    carr = float(sch["I_ingombro_largo"]) - 75 if p["CAV"] != "fisso_piedini" else W + 600
    ht, rt, hf, rr = 374.0, 72.0, 220.0, 75.0
    semilarghezza_pianta = max(wt / 2, tw / 2, carr / 2 + rr / 2)
    tl = {"standard": 1000, "maggiorata": 1300, "ribaltamento": 1500, "cernita": 1100, "enoveneta": 1800, "cma": 1500}[p["TRAM"]]
    T = (0.0, ht)
    u, n = (math.cos(minimo), math.sin(minimo)), (-math.sin(minimo), math.cos(minimo))
    a0 = (-150 * u[0] + rt * n[0], ht - 150 * u[1] + rt * n[1])
    a1 = (a0[0] + tl * u[0], a0[1] + tl * u[1])
    tramoggia = [a0, (a0[0] - 250, a0[1] + 550), (a1[0] - 50, a1[1] + 550), a1]
    alta = max(rt, max(-x * math.sin(massimo) + (y - ht) * math.cos(massimo) for x, y in tramoggia))
    quota_alta = ht + I * math.sin(massimo)
    ingombro_laterale = max(quota_alta + rt + 120, ht + I * math.sin(minimo) + 400)
    base_l = 0.72 * Lp
    k = 0.55 * I
    attacco_puntone = (k * u[0] - (rt + hf) * n[0], ht + k * u[1] - (rt + hf) * n[1])
    # I testi degli angoli stanno sopra l'orizzontale, oltre il cavalletto e il puntone.
    fine_appoggi = max(base_l, attacco_puntone[0])
    scale = (10, 15, 20, 25, 30, 35, 40, 50, 60, 70, 80, 100, 125, 150, 200, 250)
    for s in scale:
        dist_I = max(8, alta / s + 5)
        sinistra = max(900 / s, dist_I * math.sin(massimo) + 3)
        x_base = 21 + sinistra
        r_bassa = fine_appoggi / s + 3
        r_alta = r_bassa + 16
        alto = max(ingombro_laterale / s, quota_alta / s + dist_I * math.cos(massimo) + 5,
                   ht / s + r_alta * math.sin(massimo))
        destra = max((Lp + 900) / s + 26, r_alta + 13)
        y_laterale = 52 + 2 * semilarghezza_pianta / s + 27
        if y_laterale + alto <= 276 and x_base + destra <= 248:
            break
    f = dis.foglio("Vista quotata", 420.0, 297.0)
    f.cornice(dict(campi, SCALA="1:%d" % s))
    f.testo((19, 276), "VISTA LATERALE 1:%d" % s, 3.8, grassetto=True)
    f.testo((19, y_laterale - 13), "VISTA DALL'ALTO 1:%d" % s, 3.8, grassetto=True)
    v = Vista(f, (x_base, y_laterale), s)

    def nastro(a_deg, layer):
        a = math.radians(a_deg)
        u, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        Hd = (I * u[0], ht + I * u[1])
        e = 120.0
        pts = [(T[0] - e * u[0] + rt * n[0], T[1] - e * u[1] + rt * n[1]), (Hd[0] + e * u[0] + rt * n[0], Hd[1] + e * u[1] + rt * n[1]),
               (Hd[0] + e * u[0] - (rt + hf) * n[0], Hd[1] + e * u[1] - (rt + hf) * n[1]),
               (T[0] - e * u[0] - (rt + hf) * n[0], T[1] - e * u[1] - (rt + hf) * n[1])]
        v.poli(pts, True, layer)
        v.cerchio(T, rt, layer)
        v.cerchio(Hd, rt, layer)
        v.linea(T, Hd, "2ASSI" if layer == "MACCHINA" else layer)
        return Hd, pts

    Hd, posizione_bassa = nastro(amin, "MACCHINA")
    H2, posizione_alta = nastro(amax, "4NASCOSTA")
    v.poli(tramoggia)
    c = (Hd[0] + 60 * u[0] + (rt + 40) * n[0], Hd[1] + 60 * u[1] + (rt + 40) * n[1])
    v.rett(c[0] - 250, c[1] - 120, c[0] + 200, c[1] + 260, "MACCHINA")
    sc = (Hd[0] + rt, Hd[1] - 50)
    scivolo = [sc, (sc[0] + 350, sc[1] - 450), (sc[0] + 520, sc[1] - 380), (sc[0] + 170, sc[1] + 60)]
    v.poli(scivolo, True)
    if p["CAV"] == "fisso_piedini":
        v.rett(-300, 60, base_l, 140, "MACCHINA")
        for xr in (-200.0, base_l - 100):
            v.rett(xr - 40, 0, xr + 40, 60, "MACCHINA")
        yb = 140
    else:
        v.rett(-300, 2 * rr, base_l, 2 * rr + 80, "MACCHINA")
        for xr in (-200.0, base_l - 100):
            v.cerchio((xr, rr), rr, "MACCHINA")
        yb = 2 * rr + 80
    v.linea((0.55 * base_l, yb), attacco_puntone, "MACCHINA")
    if p["CAV"] == "idraulico":
        v.linea((0.25 * base_l, yb), (0.32 * I * u[0] - (rt + hf) * n[0], ht + 0.32 * I * u[1] - (rt + hf) * n[1]), "5SEZIONE")
    suolo = max(H2[0] + 900, sc[0] + 520)
    v.linea((-900, 0), (suolo, 0), "2ASSI")

    def bordo(livello, *profili):
        incroci = []
        for profilo in profili:
            for (x0, y0), (x1, y1) in zip(profilo, profilo[1:] + profilo[:1]):
                if y0 != y1 and min(y0, y1) <= livello <= max(y0, y1):
                    incroci.append(x0 + (x1 - x0) * (livello - y0) / (y1 - y0))
        return max(incroci, default=Hd[0])

    limite = max(suolo, max(x for x, _ in posizione_bassa + posizione_alta))
    for i, (altezza, profili) in enumerate(((hmin, (scivolo, posizione_bassa)), (hmax, (posizione_alta, scivolo, posizione_bassa)))):
        xq = limite + (6 + i * 10) * s
        v.quota((xq, 0), (xq, altezza), 0, "%d" % altezza,
                riferimenti=((suolo, 0), (bordo(altezza, *profili), altezza)), lato_testo=-1)
    # L'interasse è comune alle due posizioni degli stessi tamburi.
    v.quota(T, H2, dist_I, "INTERASSE %d" % I)

    # Gli assi dei due nastri sono già tracciati. Gli archi condividono il richiamo orizzontale.
    cx, cy = v.P(T)
    f.linea((cx + rt / s + 1.3, cy), (cx + r_alta + 1.3, cy), "1QUOTE")
    for angolo, rad, raggio in ((amin, minimo, r_bassa), (amax, massimo, r_alta)):
        if rad > 0:
            coseno, seno = math.cos(rad), math.sin(rad)
            f.arco((cx, cy), raggio, 0, angolo, "1QUOTE")
            freccia = min(2.2, raggio * rad / 3)
            x_freccia, y_freccia = cx + raggio * coseno, cy + raggio * seno
            f.linea((x_freccia - 1.3 * coseno, y_freccia - 1.3 * seno),
                    (x_freccia + 1.3 * coseno, y_freccia + 1.3 * seno), "1QUOTE")
            f._freccia((cx + raggio, cy), (0, 1), "1QUOTE", freccia)
            f._freccia((x_freccia, y_freccia), (seno, -coseno), "1QUOTE", freccia)
        f.testo((cx + raggio + 3, cy + 3), "%.1f°" % angolo, layer="1QUOTE", larghezza=10)
    # vista dall'alto
    vt = Vista(f, (x_base, 52 + semilarghezza_pianta / s), s)
    vt.rett(-120, -wt / 2, Lp + 120, wt / 2, "MACCHINA")
    vt.linea((-120, -W / 2), (Lp + 120, -W / 2), "4NASCOSTA")
    vt.linea((-120, W / 2), (Lp + 120, W / 2), "4NASCOSTA")
    tlp = tl * math.cos(minimo)
    vt.rett(-400, -tw / 2, tlp, tw / 2, "MACCHINA")
    for xr in (-200.0, base_l - 100):
        for sg in (-1, 1):
            vt.cerchio((xr, sg * carr / 2), rr / 2, "MACCHINA")
    vt.quota((-120, wt / 2), (Lp + 120, wt / 2), (semilarghezza_pianta - wt / 2) / s + 5, "%d" % round(Lp + 240),
             riferimenti=((-120, max(tw, wt) / 2), (Lp + 120, wt / 2)))
    vt.quota((Lp + 120, -wt / 2), (Lp + 120, wt / 2), -6, "%d" % wt, lato_testo=-1)
    vt.quota((-400, -tw / 2), (-400, tw / 2), 7, "%d" % tw)
    rx = base_l - 100
    if tw >= carr:
        rx = max(rx, tlp)
    vt.quota((Lp + 120, -carr / 2), (Lp + 120, carr / 2), -17, "%d" % carr,
             riferimenti=((rx, -carr / 2), (rx, carr / 2)), lato_testo=-1)
    # tabella dati a destra
    dati = [["Larghezza palette", "%d mm" % W], ["Larghezza telaio", "%d mm" % (W + 70)], ["Interasse", "%d mm" % I],
            ["H scarico", "%d - %d mm" % (hmin, hmax)], ["Inclinazione", "%.1f° - %.1f°" % (amin, amax)],
            ["Motore", "%s kW %s" % (amb["KWT"], amb["MOT"].get("riduttore", ""))], ["Tramoggia", dict(TRAMOGGE)[p["TRAM"]]],
            ["Cavalletto", dict(CAVALLETTI)[p["CAV"]]], ["Quadro", {"inverter": "inverter", "nessuno": "senza quadro"}.get(p["QUADRO"], "ON-OFF")],
            ["Sgancio rapido", "si" if p["SGANCIO"] else "no"],
            ["Moduli fondo", " + ".join("%dx%d" % (v_, k_) for k_, v_ in sorted(amb["MOD"].items(), reverse=True) if v_) +
             (" (mancano %d)" % amb["RESTO"] if amb["RESTO"] else "")],
            ["Ingombro in larghezza", "%s mm (scheda 2024)" % sch["I_ingombro_largo"]], ["Peso scheda 2024", "%s kg (taglia %s)" % (sch["peso_kg"], sch["I"])], ["Portata", "%s m3/h" % amb["PORT"]]]
    f.tabella(258, 270, [("Dato", 49), ("Valore", 97)], dati, h=5.4, titolo="DATI DELLA CONFIGURAZIONE",
              intestazione=False, valori_misti=(1,))
    f.nota()
    return f


def _foglio_distinta(dis, righe, campi):
    return dis.distinta(righe, campi)
