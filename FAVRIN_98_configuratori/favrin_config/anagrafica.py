# -*- coding: utf-8 -*-
"""Prezzi d'anagrafica per codice Onda, dalle stampe "Stampa Commesse" lette dai volumi 90 e 92.

Le stampe sono i conti di costo delle offerte 2020-2026 (commessa finta 3523 e poche commesse vere):
il prezzo e' quello d'anagrafica del momento, non una fattura. Si prende l'ultimo anno con un prezzo > 0
(mediana dell'anno). Onda stampa il codice in una colonna stretta: i codici lunghi escono tagliati o
attaccati alla descrizione, quindi la ricerca va per codice intero e poi per prefisso.

Il file dati\\anagrafica.csv si rifa' con ricostruisci() (o _sorgente\\01_prepara_dati.py).
"""
import csv
import os
import re
import statistics

from .base import ARCHIVIO, DATI

FILE = os.path.join(DATI, "anagrafica.csv")
FONTI = [
    (os.path.join(ARCHIVIO, "FAVRIN_92_redesign_materiali", "dati", "commesse_righe.csv"),
     {"anno": "anno", "codice": "codice", "descrizione": "descrizione", "um": "um", "prezzo": "prezzo_unit",
      "offerta": "offerta", "prov": "provenienza"}),
    (os.path.join(ARCHIVIO, "FAVRIN_90_ufficio_tecnico", "risultati", "onda_distinte_righe.csv"),
     {"anno": "anno_offerta", "codice": "codice", "descrizione": "descrizione", "um": "um", "prezzo": "v_unit",
      "offerta": "offerta", "prov": "provenienza"}),
]
_idx = None


def _num(s):
    try:
        return float(str(s).replace(".", "").replace(",", ".")) if "," in str(s) else float(s)
    except (TypeError, ValueError):
        return None


def ricostruisci():
    """Unisce le due fonti e scrive dati\\anagrafica.csv: codice, descrizione, um, prezzo, anno, n_righe, offerte, provenienza."""
    per = {}
    visti = set()
    for path, m in FONTI:
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f, delimiter=";"):
                cod = (r.get(m["codice"]) or "").strip().upper()
                if not cod or r.get("sezione", "articolo") != "articolo":
                    continue
                anno = (r.get(m["anno"]) or "").strip()
                anno = int(anno) if anno.isdigit() else 0
                p = _num(r.get(m["prezzo"]))
                chiave = (cod, anno, r.get(m["offerta"]), p, r.get(m["descrizione"]))
                if chiave in visti:          # la stessa riga sta in entrambe le fonti
                    continue
                visti.add(chiave)
                d = per.setdefault(cod, {"des": {}, "um": r.get(m["um"]) or "", "anni": {}, "off": set(), "prov": {}})
                des = (r.get(m["descrizione"]) or "").strip()
                d["des"][des] = d["des"].get(des, 0) + 1
                d["off"].add(r.get(m["offerta"]) or "")
                pr = (r.get(m["prov"]) or "").strip()
                d["prov"][pr] = d["prov"].get(pr, 0) + 1
                if p and p > 0:
                    d["anni"].setdefault(anno, []).append(p)
    os.makedirs(DATI, exist_ok=True)
    with open(FILE, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["codice", "descrizione", "um", "prezzo", "anno", "n_righe_anno", "n_offerte", "provenienza", "prezzo_min", "prezzo_max"])
        for cod in sorted(per):
            d = per[cod]
            des = max(d["des"].items(), key=lambda kv: kv[1])[0]
            prov = max(d["prov"].items(), key=lambda kv: kv[1])[0] if d["prov"] else ""
            if d["anni"]:
                anno = max(d["anni"])
                vs = d["anni"][anno]
                tutti = [x for v in d["anni"].values() for x in v]
                w.writerow([cod, des, d["um"], round(statistics.median(vs), 2), anno, len(vs), len(d["off"]), prov,
                            round(min(tutti), 2), round(max(tutti), 2)])
            else:
                w.writerow([cod, des, d["um"], "", "", 0, len(d["off"]), prov, "", ""])
    global _idx
    _idx = None
    return FILE


def _carica():
    global _idx
    if _idx is None:
        if not os.path.exists(FILE):
            ricostruisci()
        _idx = {}
        with open(FILE, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f, delimiter=";"):
                _idx[r["codice"]] = r
    return _idx


def _norm(c):
    return re.sub(r"\s+", "", (c or "").upper())


def cerca(codice):
    """Riga d'anagrafica per un codice: intero, poi prefisso (codice tagliato da Onda), poi senza revisione."""
    idx = _carica()
    c = _norm(codice)
    if not c:
        return None
    if c in idx:
        return idx[c]
    migliore, lmax = None, 0
    for k, r in idx.items():
        if len(k) >= 9 and (c.startswith(k) or k.startswith(c)):
            lcp = min(len(k), len(c))
            if lcp > lmax and r.get("prezzo"):
                migliore, lmax = r, lcp
    if migliore:
        return migliore
    base = re.sub(r"-R\d+$", "", c)
    if base != c:
        for k, r in idx.items():
            if re.sub(r"-R\d*$", "", k) == base and r.get("prezzo"):
                return r
    return None


def esiste(codice):
    """La riga d'anagrafica anche senza prezzo (i kit in conto lavoro hanno il prezzo nei componenti)."""
    r = cerca(codice)
    if r:
        return r
    c = _norm(codice)
    if not c:
        return None
    idx = _carica()
    if c in idx:
        return idx[c]
    for k, r in idx.items():
        if len(k) >= 9 and (c.startswith(k) or k.startswith(c)):
            return r
    return None


def prezzo(codice):
    """(prezzo, fonte) oppure (None, '')."""
    r = cerca(codice)
    if not r or not r.get("prezzo"):
        return None, ""
    return float(r["prezzo"]), "anagrafica Onda %s (%s righe)" % (r["anno"], r["n_righe_anno"])


def descrizione(codice):
    r = cerca(codice)
    return r["descrizione"] if r else ""
