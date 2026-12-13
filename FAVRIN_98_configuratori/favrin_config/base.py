# -*- coding: utf-8 -*-
"""Strutture comuni: percorsi, campi, righe di distinta, risultato."""
import os
import re
import time

QUI = os.path.dirname(os.path.abspath(__file__))
VOLUME = os.path.dirname(QUI)                                  # ...\FAVRIN_98_configuratori
ARCHIVIO = os.environ.get("FAVRIN_ARCHIVIO") or os.path.dirname(VOLUME)   # ...\favrin
DATI = os.path.join(QUI, "dati")
REGOLE = os.path.join(QUI, "regole")
USCITE = os.environ.get("FAVRIN_CONFIG_USCITE") or os.path.join(VOLUME, "uscite")
LISTINO_2026 = os.path.join(ARCHIVIO, "LISTINI", "Listino_2026", "Listino Enologia 2026.xlsx")

STATI = ("confermato", "dedotto", "da confermare", "da trovare", "stima")


def campo(nome, etichetta, tipo, predefinito, ammessi=None, minimo=None, massimo=None, passo=None,
          unita="", aiuto="", gruppo="Misure"):
    """Descrizione di un parametro. tipo: intero, decimale, scelta, si_no, testo.
    ammessi: per 'scelta' una lista di valori oppure di coppie [valore, etichetta]."""
    return {"nome": nome, "etichetta": etichetta, "tipo": tipo, "predefinito": predefinito, "ammessi": ammessi,
            "minimo": minimo, "massimo": massimo, "passo": passo, "unita": unita, "aiuto": aiuto, "gruppo": gruppo}


def normalizza_parametri(campi, param):
    """Applica predefiniti e conversioni di tipo; restituisce (valori, avvisi)."""
    out, avvisi = {}, []
    param = dict(param or {})
    for c in campi:
        n = c["nome"]
        v = param.get(n, c["predefinito"])
        if v in (None, ""):
            v = c["predefinito"]
        try:
            if c["tipo"] == "intero":
                v = int(round(float(str(v).replace(",", "."))))
            elif c["tipo"] == "decimale":
                v = float(str(v).replace(",", "."))
            elif c["tipo"] == "si_no":
                v = v if isinstance(v, bool) else str(v).strip().lower() in ("1", "si", "sì", "true", "on", "s", "y", "yes")
            else:
                v = str(v)
        except ValueError:
            avvisi.append("%s: valore '%s' non valido, uso %s" % (c["etichetta"], v, c["predefinito"]))
            v = c["predefinito"]
        if c["tipo"] == "scelta" and c["ammessi"]:
            ok = [a[0] if isinstance(a, (list, tuple)) else a for a in c["ammessi"]]
            if v not in ok and str(v) in [str(x) for x in ok]:
                v = ok[[str(x) for x in ok].index(str(v))]
            if v not in ok:
                avvisi.append("%s: '%s' non ammesso, uso %s" % (c["etichetta"], v, c["predefinito"]))
                v = c["predefinito"]
        if c["tipo"] in ("intero", "decimale"):
            if c["minimo"] is not None and v < c["minimo"]:
                avvisi.append("%s: %s sotto il minimo %s" % (c["etichetta"], v, c["minimo"]))
            if c["massimo"] is not None and v > c["massimo"]:
                avvisi.append("%s: %s sopra il massimo %s (fuori taglia)" % (c["etichetta"], v, c["massimo"]))
        out[n] = v
    for k, v in param.items():          # parametri liberi (offerta, cliente...) passano tali e quali
        out.setdefault(k, v)
    return out, avvisi


def riga(gruppo, codice, descrizione, qta, um="PZ", prezzo=None, fonte="", stato="dedotto", fonte_prezzo=""):
    return {"pos": 0, "gruppo": gruppo, "codice": codice or "", "descrizione": descrizione, "um": um,
            "qta": qta, "prezzo": prezzo, "importo": None, "fonte_prezzo": fonte_prezzo, "fonte": fonte, "stato": stato}


def chiudi_distinta(righe):
    """Numera, calcola gli importi e la copertura."""
    tot = 0.0
    for k, r in enumerate(righe, 1):
        r["pos"] = k
        q = r["qta"] if isinstance(r["qta"], (int, float)) else 0
        r["importo"] = round(q * r["prezzo"], 2) if isinstance(r["prezzo"], (int, float)) else None
        tot += r["importo"] or 0
    cop = {"righe": len(righe),
           "con_codice": sum(1 for r in righe if r["codice"]),
           "con_prezzo": sum(1 for r in righe if isinstance(r["prezzo"], (int, float)) and r["prezzo"] > 0),
           "da_trovare": sum(1 for r in righe if r["stato"] == "da trovare"),
           "per_stato": {}}
    for r in righe:
        cop["per_stato"][r["stato"]] = cop["per_stato"].get(r["stato"], 0) + 1
    return round(tot, 2), cop


def risultato(famiglia, codice_macchina, titolo, parametri, distinta, costo_acquisto, ore, tariffa, listino,
              dxf, png, testo, avvisi, copertura, extra=None):
    costo_lavoro = round((ore or 0) * (tariffa or 0), 2)
    r = {"famiglia": famiglia, "codice_macchina": codice_macchina, "titolo": titolo, "parametri": parametri,
         "distinta": distinta, "costo_acquisto": costo_acquisto, "ore_stimate": ore, "tariffa_oraria": tariffa,
         "costo_lavoro": costo_lavoro, "costo_totale": round(costo_acquisto + costo_lavoro, 2), "listino": listino,
         "dxf": dxf, "png": png, "testo_offerta": testo, "avvisi": avvisi, "copertura": copertura,
         "creato": time.strftime("%Y-%m-%d %H:%M:%S")}
    if extra:
        r.update(extra)
    return r


def per_canale(righe_canali, lordo):
    """Prezzo come nelle offerte passate: lordo x rapporto mediano offerta/listino per canale (foglio Canali delle regole)."""
    out = []
    for r in righe_canali or []:
        try:
            k = float(r["rapporto"])
        except (TypeError, ValueError, KeyError):
            continue
        out.append({"canale": r.get("canale"), "rapporto": k, "prezzo": round(lordo * k, -1), "voci": r.get("voci"), "nota": r.get("nota") or ""})
    return out


def nome_file(*parti):
    s = "_".join(str(p) for p in parti if p not in (None, ""))
    return re.sub(r"[^\w.-]+", "_", s)


def fmt_euro(v):
    if v is None:
        return ""
    return ("%.2f" % v).replace(".", ",") if abs(v) < 100 else "{:,.0f}".format(v).replace(",", ".")
