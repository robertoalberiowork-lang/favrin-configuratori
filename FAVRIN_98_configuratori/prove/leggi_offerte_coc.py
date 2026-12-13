# -*- coding: utf-8 -*-
"""Legge le voci coclea (COC) delle offerte 2024-2026 dall'archivio del volume 48 e ne ricava i parametri
del configuratore: tipo, diametro, passo, albero, lunghezza, canala, kW, supporti, tronconi, scarico, carico,
copertura, cavalletto, cofano, profilo, scivolo, griglia, materiale, prodotto, inclinazione.

Usato da prova_coc.py (prova a ritroso) e per tarare le tabelle di regole_COC.xlsx.
"""
import csv
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
ARCH = os.path.dirname(os.path.dirname(QUI))
FILE = os.path.join(ARCH, "FAVRIN_48_stimatore_prezzi", "uscite", "archivio_righe.csv")

NUM = {"unico": 1, "un": 1, "uno": 1, "due": 2, "tre": 3, "quattro": 4}


def _n(s):
    s = s.lower()
    return NUM.get(s) or int(s)


def supporti(tl):
    """Supporti intermedi scritti nel testo; None se il testo non li dice (non vuol dire zero)."""
    m = re.search(r"n.?\s?0?(\d+)\s+support[oi]\s+intermed", tl) or re.search(r"con (un|uno|due|tre|quattro)\s+support[oi]\s+intermed", tl)
    if m:
        return _n(m.group(1))
    if re.search(r"(priva|privo|senza)\s+(di\s+)?support[oi]\s+intermed", tl):
        return 0
    if re.search(r"con\s+support[oi]\s+intermed", tl):
        return 1
    if re.search(r"support[oi]\s+terminal", tl) and "intermed" not in tl:
        return 0                                    # scrive il supporto terminale e nessun intermedio
    return None


def classe_prodotto(testo):
    """Classe del prodotto trasportato, dal testo dell'offerta o dal campo del configuratore."""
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


def parse(testo):
    t = testo.replace("ï¿½", "Â°")
    tl = t.lower()
    p = {}
    m = re.search(r"(elevatore|trasportatore|estrattore|coclea)\s+a?\s*(?:coclea|bicoclea)?", tl)
    p["TIPO"] = "elevatore" if "elevatore" in tl[:200] else "trasportatore"
    m = re.search(r"lunghezza (?:utile|canala|totale)?\s*:?\s*(\d{3,5})", tl)
    p["L"] = int(m.group(1)) if m else None
    m = re.search(r"coclea\s*.?(\d{3})\s*p\.?\s*(\d{3})\s*(?:mm\.?)?\s*con albero\s*.?(\d{2,3})", tl)
    if m:
        p["D"], p["P"], p["ALBERO"] = int(m.group(1)), int(m.group(2)), int(m.group(3))
    m = re.search(r"n.?\s?0?(\d)\s+coclea", tl)
    p["N_COCLEE"] = int(m.group(1)) if m else 1
    # 13/12: prima "larg[h]?" non leggeva "Larghezza max. interno canala" (solo "Largh. Max."): le V finivano tra le U
    m = re.search(r"larg(?:hezza|h)?\.?\s*max\.?\s*(?:interno\s*)?(?:canala\s*)?:?\s*(\d{3,4})", tl)
    p["LARG"] = int(m.group(1)) if m else None
    m = re.search(r"altezza\s*max\.?\s*(?:interno\s*)?(?:canala\s*)?:?\s*(\d{3,4})", tl)
    p["ALT"] = int(m.group(1)) if m else None
    if "bicoclea" in tl or p["N_COCLEE"] == 2:
        p["CANALA"] = "bicoclea"
    elif re.search(r"canal[ai]\w* a\s*.?v\b", tl) or (p.get("LARG") and p.get("D") and p["LARG"] > 2.5 * p["D"]):
        p["CANALA"] = "V"
    else:
        p["CANALA"] = "U"
    m = re.search(r"motore\s*(?:380|400|230)\s*v\.?\s*(\d+(?:[.,]\d)?)\s*kw", tl)
    p["KW"] = float(m.group(1).replace(",", ".")) if m else None
    p["SUPPORTI"] = supporti(tl)
    m = re.search(r"n.?\s?0?(\d)\s+tronconi", tl)
    p["TRONCONI"] = int(m.group(1)) if m else (1 if "unico troncone" in tl else None)
    p["SCARICO"] = "basso" if "verso il basso" in tl else ("assiale" if "assiale" in tl or "scarico frontale" in tl else "basso")
    p["CARICO"] = ("flangiato" if "ingresso flangiato" in tl else "tramoggia_grande" if re.search(r"tramoggia[^|]*1200", tl)
                   else "tramoggia" if "tramoggia di carico" in tl else "tunnel" if "tunnel di carico" in tl else "nessuno")
    p["COPERTURA"] = ("policarbonato" if "policarbonato" in tl else "grigliato" if "grigliato" in tl else "rete" if re.search(r"copertura[^|]*rete", tl)
                      else "lamiera" if ("copertura" in tl and "lamiera" in tl) or "pannelli di copertura" in tl else "nessuna")
    p["CAVALLETTO"] = "cavalletto" in tl
    p["COFANO"] = "cofano" in tl
    p["PROFILO"] = "polietilene" in tl or "antiusura" in tl or "anti usura" in tl
    p["SCIVOLO"] = "motorizzato" if re.search(r"scivolo[^|]*motorizzat", tl) else ("manuale" if "scivolo" in tl else "nessuno")
    p["GRIGLIA"] = "griglia di drenaggio" in tl
    p["LAVAGGIO"] = "lavaggio" in tl
    p["RUOTE"] = "ruote" in tl
    p["INOX316"] = "aisi316" in tl.replace(" ", "")
    m = re.search(r"inclinazione di lavoro:?\s*(?:max\.?\s*)?(\d{1,2})", tl)
    p["INCL"] = int(m.group(1)) if m else None
    m = re.search(r"(?:elevatore|trasportatore)\s+a\s+(?:bi)?coclea\s+(?:per\s+)?([a-z ]+?)\s+interamente", tl)
    p["PRODOTTO"] = m.group(1).strip() if m else ""
    p["CLASSE"] = classe_prodotto(p["PRODOTTO"]) or classe_prodotto(tl[:300])
    return p


def offerte(anni=("2024", "2025", "2026")):
    csv.field_size_limit(10 ** 9)
    out = []
    with open(FILE, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["sigla"] != "COC" or r["anno"] not in anni or r["e_ultima_revisione"] != "1" or r["tipo_riga"] != "voce":
                continue
            if not r["prezzo_eur"] or not r["lunghezza"]:
                continue
            p = parse(r["testo"])
            if not p.get("D") or not p.get("L"):
                continue
            try:
                q = max(1, int(float(r["quantita"] or 1)))
            except ValueError:
                q = 1
            out.append({"offerta": r["numero_offerta"], "anno": r["anno"], "cliente": r["cliente_norm"], "canale": r["canale_46"] or "non indicato",
                        "prezzo": float(r["prezzo_eur"]), "quantita": q, "tipo_prezzo": r["tipo_prezzo"], "parametri": p, "testo": r["testo"]})
    return out


if __name__ == "__main__":
    import collections
    o = offerte()
    print(len(o), "voci")
    st = collections.defaultdict(list)
    for x in o:
        p = x["parametri"]
        st[(p["TIPO"], p["CANALA"], p["D"])].append((p["L"], p["KW"], p["SUPPORTI"], p["TRONCONI"], x["prezzo"]))
    for k in sorted(st, key=str):
        v = sorted(st[k], key=lambda r: (r[0], r[1] or 0))
        print(k, len(v))
        for r in v:
            print("    ", r)

