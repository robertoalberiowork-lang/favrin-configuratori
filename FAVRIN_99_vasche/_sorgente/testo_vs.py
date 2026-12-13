# -*- coding: utf-8 -*-
"""Lettura delle misure e delle dotazioni di una vasca a coclea dal testo d'offerta Favrin (Word estratto, volume 44/89).

Usato da 01_dataset.py (prova a ritroso) e da 05_griglia.py. Ogni campo che non si trova resta None.
"""
import re

def _n(s):
    try:
        return float(str(s).replace(".", "").replace(",", ".")) if re.fullmatch(r"\d{1,2}\.\d{3}", str(s)) else float(str(s).replace(",", "."))
    except Exception:  # noqa: BLE001
        return None


def e_vasca(testo):
    t = testo.lower()
    if not re.search(r"convogliatore a coclea per uv|vasca a coclea|tramoggia a coclea|vasca di ricevimento|vasca per uv|convogliatore a coclea", t):
        return False
    return bool(re.search(r"lunghezza utile|lunghezza vasca|lunghezza:", t)) and "sponde" in t


def leggi(testo):
    t = " " + testo.replace("ø", "ø").replace("Ø", "ø") + " "
    tl = t.lower()
    p = {}
    m = re.search(r"lunghezza (?:utile|vasca)[^0-9]{0,15}(\d[\d\.]*)", tl)
    p["L"] = _n(m.group(1)) if m else None
    m = re.search(r"larghezza[^0-9|]{0,25}(\d[\d\.]*)", tl)
    p["W"] = _n(m.group(1)) if m else None
    m = re.search(r"altezza sponde?[^0-9|]{0,20}(\d[\d\.]*)\s*(?:mm\.?)?\s*/\s*(\d[\d\.]*)", tl)
    if m:
        a, b = _n(m.group(1)), _n(m.group(2))
        p["H_opp"], p["H_sc"] = max(a, b), min(a, b)
    else:
        m = re.search(r"altezza sponde?[^0-9|]{0,20}(\d[\d\.]*)", tl)
        p["H_opp"] = p["H_sc"] = _n(m.group(1)) if m else None
    m = re.search(r"volume utile[^0-9|]{0,10}(\d+(?:[\.,]\d+)?)", tl)
    p["volume"] = float(m.group(1).replace(",", ".")) if m else None
    m = re.search(r"lam(?:iera|\.)?\s*sp\.?\s*(\d(?:[\.,]\d)?)", tl)
    p["sp"] = float(m.group(1).replace(",", ".")) if m else None
    # coclee
    nco = 1
    if re.search(r"bicoclea|n°\s*0?2\s*cocle[ae]|n\.\s*2\s*cocle[ae]|due coclee|2 coclee|coclee? (?:principali )?ø\s*\d+\s*p\s*\d+\s*\(n°\s*2|doppia coclea", tl):
        nco = 2
    elif re.search(r"n°\s*0?3\s*cocle[ae]", tl):
        nco = 3
    m = re.search(r"coclea (?:principale )?ø\s*(\d{3})", tl) or re.search(r"coclee ø\s*(\d{3})", tl)
    p["d_coclea"] = int(m.group(1)) if m else None
    p["n_coclee"] = nco
    m = re.search(r"coclea[^|]{0,40}ø\s*\d{3}\s*p\.?\s*(\d{3})", tl)
    p["passo"] = int(m.group(1)) if m else None
    # motorizzazione: primo kW nella riga del motovariatore/motoriduttore della coclea principale
    kw = None
    for seg in t.split("|"):
        s = seg.lower()
        if ("motovaria" in s or "motoridut" in s or "motorizzazione" in s or "motore" in s) and "antiponte" not in s and "rompiponte" not in s and "centralina" not in s:
            m = re.search(r"(\d+(?:[\.,]\d)?)\s*k\s*w", s)
            if m:
                kw = float(m.group(1).replace(",", "."))
                break
    p["kw"] = kw
    m = re.search(r"n°\s*0?(\d)\s*moto(?:vari)?(?:a)?riduttor", tl)
    p["n_motori"] = int(m.group(1)) if m else 1
    p["scarico"] = "testa" if re.search(r"scarico (?:su |in )?testa|scarico frontale|scarico in coda", tl) else "lato"
    p["variatore"] = bool(re.search(r"variatore di velocit[aà] meccanico|motovariariduttore|motovariatore", tl)) and "senza variatore" not in tl
    p["inverter"] = "inverter" in tl
    # antiponte
    m = re.search(r"(?:antiponte|rompiponte|rompi ponte)[^|]{0,160}", tl)
    p["antiponte"] = bool(m)
    p["kw_antiponte"] = None
    if m:
        m2 = re.search(r"(\d+(?:[\.,]\d)?)\s*k\s*w", m.group(0))
        p["kw_antiponte"] = float(m2.group(1).replace(",", ".")) if m2 else None
    # chiusino
    ch = "nessuno"
    if "chiusino" in tl or "portella" in tl or "porta idraulica" in tl or "ghigliottina" in tl:
        if re.search(r"(chiusino|portella|porta)[^|]{0,80}(pompa (?:a comando )?manuale|pompa manuale)", tl):
            ch = "idraulico_pompa"
        elif re.search(r"(chiusino|portella|porta)[^|]{0,100}(centralina|elettrovalvol)", tl) or re.search(r"centralina[^|]{0,200}chiusino", tl):
            ch = "idraulico_centralina"
        elif re.search(r"(chiusino|portella|porta)[^|]{0,60}(idraulic|pistone|cilindr)", tl):
            ch = "idraulico_pompa"
        elif re.search(r"chiusino[^|]{0,60}(manuale|a mano|volantino|leva)", tl):
            ch = "manuale"
        else:
            ch = "manuale"
    p["chiusino"] = ch
    # sponda idraulica
    m = re.search(r"sponde? (?:ad )?(?:azionamento )?idraulic[^|]{0,120}", tl) or re.search(r"sponda mobile idraulic[^|]{0,120}", tl)
    p["sponda_idr"] = bool(m)
    p["L_sponda"] = None
    if m:
        m2 = re.search(r"l\s*=\s*(\d{4})", m.group(0))
        p["L_sponda"] = _n(m2.group(1)) if m2 else None
    p["centralina"] = bool(re.search(r"centralina", tl))
    # protezione
    if re.search(r"(protezione|cancello)[^|]{0,120}(arganello|a cancello|manuale)", tl):
        p["protezione"] = "cancello_manuale"
    elif re.search(r"(protezione|cancello)[^|]{0,120}ribalt", tl):
        p["protezione"] = "ribaltamento"
    elif re.search(r"(protezione|cancello)[^|]{0,120}(motorizz|elettric|pneumatic|idraulic)", tl):
        p["protezione"] = "motorizzata"
    elif "protezione" in tl or "cancello" in tl:
        p["protezione"] = "altra"
    else:
        p["protezione"] = "nessuna"
    p["quadro"] = not bool(re.search(r"senza impianto elettrico|senza quadro|quasi macchina", tl)) and bool(re.search(r"quadro elettrico|impianto elettrico", tl))
    p["griglia"] = bool(re.search(r"griglia (?:di )?drenaggio|griglia di sgrondo|sgrondo", tl))
    p["tunnel"] = bool(re.search(r"tunnel", tl))
    p["pompa"] = "strazzari" if "strazzari" in tl else ("lobi" if "lobi" in tl else None)
    p["celle"] = "celle di carico" in tl
    p["antionda"] = bool(re.search(r"antionda|bavero|coppo", tl))
    p["kit_montaggio"] = "kit di montaggio" in tl
    p["aisi316"] = "aisi316" in tl.replace(" ", "")
    return p
