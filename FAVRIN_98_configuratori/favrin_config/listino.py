# -*- coding: utf-8 -*-
"""Lettura del Listino Enologia 2026 (LISTINI\\Listino_2026\\Listino Enologia 2026.xlsx), solo lettura.

foglio(nome) -> righe grezze (liste di valori).
coc() -> {codice: {"descrizione", "um", "prezzo", "sezione"}} piu' "_sconto_pct" (la riga in fondo al foglio).
nu()  -> {"taglie": {interasse: {300: p, 500: p, 700: p, "h": "1162-1627"}}, "voci": {descrizione: {300: p, ...}}, "_sconto_pct"}
"""
import os
import re

from .base import LISTINO_2026

_cache = {}


def _wb():
    import openpyxl
    mt = os.path.getmtime(LISTINO_2026)
    if _cache.get("mt") != mt:
        _cache.clear()
        _cache["mt"] = mt
        _cache["wb"] = openpyxl.load_workbook(LISTINO_2026, data_only=True, read_only=True)
    return _cache["wb"]


def foglio(nome):
    k = "f_" + nome
    if k not in _cache:
        _cache[k] = [list(r) for r in _wb()[nome].iter_rows(values_only=True)]
    return _cache[k]


def coc():
    if "coc" in _cache:
        return _cache["coc"]
    out, sez = {}, ""
    sconto = None
    for r in foglio("COC"):
        a = str(r[0] or "").strip()
        b = str(r[1] or "").strip() if len(r) > 1 else ""
        p = r[4] if len(r) > 4 else None
        if b.upper().startswith("SCONTO") and isinstance(r[2], (int, float)):
            sconto = float(r[2])
            continue
        if isinstance(p, (int, float)) and b:
            cod = re.sub(r"\s+", "", a).upper()          # "CA 1" -> "CA1"
            if not cod:                                   # riga senza codice: canala V grande
                cod = "CA13G"
            su = sez.upper()                              # sigle ripetute in sezioni diverse: suffisso di sezione
            if "COPERTURE" in su and '"V"' in su:
                cod += "_V"
            elif "COFANI" in su:
                cod += "_COF"
            elif "LAVAGGIO" in su:
                cod += "_LAV"
            if cod in out:
                cod += "_2"
            out[cod] = {"descrizione": b, "um": str(r[2] or "").strip(), "prezzo": float(p), "sezione": sez}
        elif a and not b:
            sez = a
        elif a and b and not isinstance(p, (int, float)):
            sez = a
    out["_sconto_pct"] = sconto
    _cache["coc"] = out
    return out


def nu():
    if "nu" in _cache:
        return _cache["nu"]
    righe = foglio("NU")
    col = {}
    for j, v in enumerate(righe[0]):
        if v in (300, 500, 700) and v not in col:
            col[v] = j
    taglie, voci, sconto = {}, {}, None
    for r in righe[1:]:
        nome = str(r[0] or "").strip()
        if len(r) > 6 and str(r[5] or "").strip().upper().startswith("SCONTO") and isinstance(r[6], (int, float)):
            sconto = float(r[6])
        if not nome:
            continue
        if nome.startswith("Lunghezza interasse"):
            i = int(r[1])
            taglie[i] = {w: r[col[w]] for w in col}
            taglie[i]["h"] = str(r[9] or "")
        else:
            voci[nome] = {w: r[col[w]] for w in col}
    out = {"taglie": taglie, "voci": voci, "_sconto_pct": sconto}
    _cache["nu"] = out
    return out
