# -*- coding: utf-8 -*-
"""Regole in Excel: un foglio per tabella, prima riga = intestazioni.

Foglio "Distinta": gruppo, codice, descrizione, um, quantita, condizione, fonte, stato.
  - condizione: espressione Python sulle variabili del modulo (es. W == 500 and I <= 4500); vuota = sempre.
  - quantita: numero o formula (es. 2 * math.ceil(LC / 1000)).
  - descrizione e codice possono contenere {variabile} o {espressione}: vengono sostituiti.
Foglio "Testo": ordine, condizione, testo (le righe del testo d'offerta, con {variabili}).
Altri fogli: tabelle libere lette come liste di dizionari.

Le formule sono valutate senza builtins: solo le variabili date, math, round, min, max, int, abs.
"""
import math
import os
import re

_SICURI = {"math": math, "round": round, "min": min, "max": max, "int": int, "abs": abs, "float": float,
           "str": str, "len": len, "True": True, "False": False}
_cache = {}


def leggi(xlsx):
    """{nome foglio: [ {colonna: valore} ]}. Rilegge il file solo se e' cambiato."""
    import openpyxl
    mt = os.path.getmtime(xlsx)
    if xlsx in _cache and _cache[xlsx][0] == mt:
        return _cache[xlsx][1]
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    out = {}
    for ws in wb.worksheets:
        righe = list(ws.iter_rows(values_only=True))
        if not righe:
            out[ws.title] = []
            continue
        testa = [str(h).strip() if h is not None else "" for h in righe[0]]
        lista = []
        for r in righe[1:]:
            if r is None or all(v in (None, "") for v in r):
                continue
            lista.append({testa[i]: r[i] for i in range(min(len(testa), len(r))) if testa[i]})
        out[ws.title] = lista
    _cache[xlsx] = (mt, out)
    return out


def valuta(espr, amb, predefinito=None):
    if espr is None or (isinstance(espr, str) and not espr.strip()):
        return predefinito
    if isinstance(espr, (int, float)):
        return espr
    return eval(str(espr), {"__builtins__": {}}, {**_SICURI, **amb})


_GRAFFE = re.compile(r"\{([^{}]+)\}")


def sostituisci(testo, amb):
    if testo is None:
        return ""

    def f(m):
        try:
            v = valuta(m.group(1), amb)
        except Exception:  # noqa: BLE001
            return m.group(0)
        if isinstance(v, float):
            return ("%g" % v).replace(".", ",")
        return str(v)
    return _GRAFFE.sub(f, str(testo))


def applica_distinta(regole, amb, prezzo_di=None):
    """Righe di distinta dalle regole che valgono per l'ambiente. prezzo_di(codice) -> (prezzo, fonte) o (None, '')."""
    from .base import riga
    out, errori = [], []
    for r in regole:
        try:
            if not valuta(r.get("condizione"), amb, True):
                continue
            q = valuta(r.get("quantita"), amb, 1)
        except Exception as e:  # noqa: BLE001
            errori.append("regola '%s %s': %s" % (r.get("codice") or "", r.get("descrizione") or "", e))
            continue
        if not q:
            continue
        if isinstance(q, float):
            q = round(q, 2)
        cod = sostituisci(r.get("codice"), amb).strip()
        des = sostituisci(r.get("descrizione"), amb)
        stato = sostituisci(r.get("stato") or "dedotto", amb).strip()
        if not cod and stato != "stima":
            stato = "da trovare"
        prezzo, fp = (None, "")
        if r.get("prezzo") not in (None, ""):          # prezzo scritto nella regola (per righe senza codice)
            try:
                prezzo, fp = float(valuta(r.get("prezzo"), amb)), "regola Excel"
            except Exception:  # noqa: BLE001
                pass
        elif cod and prezzo_di:
            prezzo, fp = prezzo_di(cod)
        out.append(riga(sostituisci(r.get("gruppo"), amb), cod, des, q, um=(r.get("um") or "PZ"), prezzo=prezzo,
                        fonte=r.get("fonte") or "", stato=stato, fonte_prezzo=fp))
    return out, errori


def applica_testo(righe_testo, amb):
    out = []
    for r in sorted(righe_testo, key=lambda x: float(x.get("ordine") or 0)):
        try:
            if not valuta(r.get("condizione"), amb, True):
                continue
        except Exception as e:  # noqa: BLE001
            out.append("[errore nella riga di testo %s: %s]" % (r.get("ordine"), e))
            continue
        out.append(sostituisci(r.get("testo"), amb))
    return out


def scegli(tabella, amb, chiave_ok="condizione"):
    """Prima riga della tabella la cui condizione vale."""
    for r in tabella:
        try:
            if valuta(r.get(chiave_ok), amb, True):
                return r
        except Exception:  # noqa: BLE001
            continue
    return None
