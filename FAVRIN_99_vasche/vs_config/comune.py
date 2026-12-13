# -*- coding: utf-8 -*-
"""Funzioni comuni FAVRIN_99: pulizia dei codici Onda, variabili delle regole, condizioni candidate."""
import math
import re

PAROLE = ("FLANGIA", "BRACCIO", "RIDUTTORE", "FONDO", "RINFORZO", "LAM", "TUBO", "VAR", "CURVA", "TRASMISSIONE", "CENTR", "QUADRO",
          "CANALINA", "PORTA", "STAFFA", "GUIDA")


def pulisci_codice(c):
    """Codici spezzati dalla stampa a larghezza fissa: MMEIE3-5.5KWME -> MMEIE3-5.5KW, MR-FM-NMRV0FLANGIA -> MR-FM-NMRV0."""
    c = (c or "").strip()
    m = re.match(r"MMEIE\d-(\d+(?:\.\d)?)KW", c)
    if m:
        return "MMEIE3-%sKW" % m.group(1)
    for w in PAROLE:
        if len(c) >= 12 and c.endswith(w) and len(c) > len(w) + 4:
            return c[: -len(w)]
    return c


def famiglia_codice(c):
    """Stesso pezzo in revisioni diverse: VS-0007-R2 e VS-0007-R3 -> VS-0007."""
    c = pulisci_codice(c)
    return re.sub(r"-R\d*$", "", c)


def rev_num(c):
    m = re.search(r"-R(\d+)$", c or "")
    return int(m.group(1)) if m else 0


def variabili(p):
    """Dal dizionario dei parametri (configuratore o testo d'offerta) alle variabili usate nelle regole."""
    def g(k, d=None):
        v = p.get(k, d)
        return d if v in (None, "") else v

    def b(k):
        v = p.get(k)
        return v is True or str(v).lower() in ("true", "si", "sì", "1")

    def num(k, d=0.0):
        try:
            return float(str(g(k, d)).replace(",", "."))
        except Exception:  # noqa: BLE001
            return d
    L = num("L", 6000)
    ch = str(g("chiusino", "idraulico_pompa"))
    ch = {"idraulico_pompa": "pompa", "idraulico_centralina": "centralina"}.get(ch, ch)
    prot = str(g("protezione", "nessuna"))
    prot = {"cancello_manuale": "cancello"}.get(prot, prot)
    v = {
        "L": L, "W": num("W", 3000), "HS": num("H_sc", 1500), "HO": num("H_opp", 2400),
        "NCO": int(num("n_coclee", 1)), "D": int(num("d_coclea", 400)), "KW": num("kw", 5.5),
        "AP": b("antiponte"), "CH": ch, "SP": b("sponda_idr"), "LSP": num("L_sponda", 0) or (L if b("sponda_idr") else 0),
        "CENTR": b("centralina") or ch == "centralina" or b("sponda_idr"), "PROT": prot, "QE": b("quadro"),
        "VAR": b("variatore"), "INV": b("inverter"), "GRIGLIA": b("griglia"), "SCARICO": str(g("scarico", "lato")),
        "KWAP": num("kw_antiponte", 2.2) or 2.2, "SP2": int(num("n_sponde", 1 if b("sponda_idr") else 0)),
        "TELAI": 0, "NMOT": int(num("n_motori", 1)),
        "SPL": num("sp", 0) or (2.5 if (num("W", 3000) >= 2800 or int(num("n_coclee", 1)) >= 2) else 2.0),
    }
    if v["NCO"] >= 2 and v["NMOT"] < 2 and str(p.get("trasmissione", "")).lower() not in ("si", "true", "1") and p.get("n_motori") in (None, ""):
        v["NMOT"] = 2
    v["LM"] = v["L"] / 1000.0
    v["TELAI"] = max(4, round(v["L"] / 700.0))
    return v


AMB = {"math": math, "round": round, "max": max, "min": min, "ceil": math.ceil, "int": int, "abs": abs}


def valuta(espr, v, predef=None):
    if espr in (None, ""):
        return predef
    try:
        return eval(str(espr), {"__builtins__": {}}, {**AMB, **v})
    except Exception as e:  # noqa: BLE001
        raise ValueError("regola non valida: %s (%s)" % (espr, e))


# letterali per le condizioni: (testo leggibile, funzione)
LETTERALI = [
    ("NCO == 1", lambda v: v["NCO"] == 1), ("NCO >= 2", lambda v: v["NCO"] >= 2),
    ("D == 400", lambda v: v["D"] == 400), ("D >= 500", lambda v: v["D"] >= 500), ("D <= 300", lambda v: v["D"] <= 300),
    ("AP", lambda v: v["AP"]), ("not AP", lambda v: not v["AP"]),
    ("CH == 'pompa'", lambda v: v["CH"] == "pompa"), ("CH == 'centralina'", lambda v: v["CH"] == "centralina"),
    ("CH in ('pompa', 'centralina')", lambda v: v["CH"] in ("pompa", "centralina")),
    ("CH == 'manuale'", lambda v: v["CH"] == "manuale"), ("CH != 'nessuno'", lambda v: v["CH"] != "nessuno"),
    ("SP", lambda v: v["SP"]), ("not SP", lambda v: not v["SP"]),
    ("CENTR", lambda v: v["CENTR"]), ("not CENTR", lambda v: not v["CENTR"]),
    ("PROT == 'cancello'", lambda v: v["PROT"] == "cancello"), ("PROT == 'ribaltamento'", lambda v: v["PROT"] == "ribaltamento"),
    ("QE", lambda v: v["QE"]), ("not QE", lambda v: not v["QE"]),
    ("VAR", lambda v: v["VAR"]), ("INV", lambda v: v["INV"]), ("GRIGLIA", lambda v: v["GRIGLIA"]),
    ("KW <= 3", lambda v: v["KW"] <= 3), ("KW == 4", lambda v: v["KW"] == 4), ("KW == 5.5", lambda v: v["KW"] == 5.5),
    ("KW >= 7.5", lambda v: v["KW"] >= 7.5), ("KW <= 4", lambda v: v["KW"] <= 4), ("KW >= 5.5", lambda v: v["KW"] >= 5.5),
    ("L <= 4500", lambda v: v["L"] <= 4500), ("L <= 5500", lambda v: v["L"] <= 5500), ("L <= 6500", lambda v: v["L"] <= 6500),
    ("L > 4500", lambda v: v["L"] > 4500), ("L > 5500", lambda v: v["L"] > 5500), ("L > 6500", lambda v: v["L"] > 6500),
    ("L > 7500", lambda v: v["L"] > 7500), ("L <= 7500", lambda v: v["L"] <= 7500),
    ("SCARICO == 'testa'", lambda v: v["SCARICO"] == "testa"),
    ("NMOT >= 2", lambda v: v["NMOT"] >= 2), ("NCO >= 2 and NMOT == 1", lambda v: v["NCO"] >= 2 and v["NMOT"] == 1),
    ("NMOT == 1", lambda v: v["NMOT"] == 1),
]

# formule candidate per le quantita'
FORMULE_Q = [
    "1", "2", "3", "4", "6", "8", "NCO", "2 * NCO", "4 * NCO", "NMOT", "2 * NMOT", "4 * NMOT",
    "ceil(LM) + 1", "ceil(LM)", "ceil(LM) + 2", "NCO * (ceil(LM) + 1)", "NCO * ceil(LM) + 2", "NCO * (ceil(LM) + 1) + 1",
    "ceil(LSP / 1000)", "2 * ceil(LSP / 1000)", "ceil(LSP / 3000)", "LSP / 1000",
    "round(2.4 * LM + 2, 1)",
]
