# -*- coding: utf-8 -*-
"""Configuratore delle vasche a coclea per uva VS e VSS (FAVRIN_99), modulo del sistema unico Favrin.

Interfaccia comune con la chat 98 (favrin_config):
    parametri() -> lista di campi
    configura(param, uscite=None) -> risultato (distinta, costi, ore, prezzo, DXF, PNG, testo d'offerta)

Le regole stanno in FAVRIN_99_vasche\\regole_VS.xlsx (fogli Regole, Carpenteria, Lavoro, Griglia VSS):
l'ufficio tecnico le cambia li', non qui.
"""
import math
import os
import re
from datetime import date

from . import comune

SIGLA = "VS"
NOME = "Vasca a coclea per uva (VS e VSS)"

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
FAV = os.path.dirname(BASE)
REGOLE = os.path.join(BASE, "regole_VS.xlsx")
LISTINO = os.path.join(FAV, "LISTINI", "Listino_2026", "Listino Enologia 2026.xlsx")
USCITE = os.path.join(BASE, "uscite")

_cache = {}

CHIUSINI = {"idraulico_pompa": "idraulico con pompa manuale", "idraulico_centralina": "idraulico da centralina",
            "manuale": "manuale", "nessuno": "nessuno"}
PROTEZIONI = {"cancello_manuale": "a cancello con arganello manuale", "ribaltamento": "a ribaltamento", "nessuna": "nessuna"}
REGOLAZIONI = {"variatore": "variatore meccanico", "inverter": "inverter (quadro)", "fissa": "velocita' fissa"}


# ------------------------------------------------------------------ dati
def _xlsx(path):
    import openpyxl
    k = (path, os.path.getmtime(path))
    if k not in _cache:
        _cache.clear()
        wb = openpyxl.load_workbook(path, data_only=True)
        fogli = {}
        for ws in wb.worksheets:
            fogli[ws.title] = [list(r) for r in ws.iter_rows(values_only=True)]
        _cache[k] = fogli
    return _cache[k]


def _regole():
    f = _xlsx(REGOLE)
    h = f["Regole"][0]
    regole = [dict(zip(h, r)) for r in f["Regole"][1:] if r and r[1]]
    carp = {r[0]: r[1] for r in f.get("Carpenteria", [])[1:] if r and r[0]}
    lav = {r[0]: r[1] for r in f.get("Lavoro", [])[1:] if r and r[0]}
    griglia = []
    g = f.get("Griglia VSS")
    if g:
        hg = [str(x) for x in g[0]]
        for r in g[1:]:
            # solo le righe con le misure: in fondo al foglio ci sono due note di spiegazione, che non sono sezioni (13/12)
            if r and r[0]:
                d = dict(zip(hg, r))
                if isinstance(d.get("W"), (int, float)):
                    griglia.append(d)
    return regole, carp, lav, griglia


def _listino_vs():
    if not os.path.exists(LISTINO):
        return None
    k = ("listino", os.path.getmtime(LISTINO))
    if k in _cache:
        return _cache[k]
    import openpyxl
    ws = openpyxl.load_workbook(LISTINO, data_only=True)["VS"]
    base = {"A": {}, "B": {}}
    acc = {}
    tipo = None
    ultimo_L = None
    for r in ws.iter_rows(min_row=3, values_only=True):
        nome = str(r[0] or "").strip()
        if nome.startswith('Vasca tipo "A"'):
            tipo = "A"
        elif nome.startswith('Vasca tipo "B"'):
            tipo = "B"
        if tipo and (nome == "" or nome.startswith("Vasca tipo")) and isinstance(r[12], (int, float)):
            # la riga del listino senza misure (26.100 dopo L=7000) non si interpreta: niente lunghezza inventata
            L = r[1] if isinstance(r[1], (int, float)) else None
            if L:
                base[tipo][int(L)] = {"prezzo": r[12], "W": r[2] or base[tipo].get(ultimo_L, {}).get("W"),
                                      "HS": r[3] or base[tipo].get(ultimo_L, {}).get("HS"), "HO": r[4] or base[tipo].get(ultimo_L, {}).get("HO"),
                                      "kw": r[10] or base[tipo].get(ultimo_L, {}).get("kw")}
                ultimo_L = int(L)
            continue
        if nome and not nome.startswith("Vasca tipo") and isinstance(r[12], (int, float)):
            tipo = None
            acc[nome] = r[12]
    _cache[k] = {"base": base, "acc": acc}
    return _cache[k]


# ------------------------------------------------------------------ campi
def parametri():
    _r, _c, _l, griglia = _regole()
    sez = ["libera"] + [str(g.get("sezione")) for g in griglia]
    C = []

    def campo(nome, etichetta, tipo, predef, gruppo, ammessi=None, minimo=None, massimo=None, passo=None, unita="", aiuto=""):
        C.append({"nome": nome, "etichetta": etichetta, "tipo": tipo, "predefinito": predef, "ammessi": ammessi, "minimo": minimo,
                  "massimo": massimo, "passo": passo, "unita": unita, "aiuto": aiuto, "gruppo": gruppo})
    campo("serie", "Serie", "scelta", "VSS", "Vasca", ["VSS", "VSA", "VSB"], aiuto="VSA e VSB: misure del listino 2026; VSS: su misura")
    campo("sezione", "Sezione VSS (griglia)", "scelta", "libera", "Vasca", sez,
          aiuto="sezione della griglia chiusa proposta (larghezza x sponde); 'libera' = fuori griglia, misure a mano")
    campo("L", "Lunghezza utile", "intero", 6000, "Misure", minimo=2000, massimo=14000, passo=500, unita="mm")
    campo("W", "Larghezza max. base", "intero", 3000, "Misure", minimo=1800, massimo=4600, passo=50, unita="mm")
    campo("H_opp", "Altezza sponda lato opposto", "intero", 2450, "Misure", minimo=1200, massimo=3400, passo=50, unita="mm")
    campo("H_sc", "Altezza sponda lato scarico", "intero", 1600, "Misure", minimo=800, massimo=3200, passo=50, unita="mm")
    campo("scarico", "Scarico uva", "scelta", "lato", "Misure", ["lato", "testa"])
    campo("sp", "Spessore lamiera", "scelta", 2.5, "Misure", [2.0, 2.5, 3.0], unita="mm")
    campo("n_coclee", "Coclee principali", "scelta", 1, "Coclea", [1, 2])
    campo("d_coclea", "Diametro coclea", "scelta", 400, "Coclea", [300, 400, 500], unita="mm")
    campo("kw", "Motore coclea", "scelta", 5.5, "Coclea", [2.2, 3.0, 4.0, 5.5, 7.5, 11.0], unita="kW")
    campo("n_motori", "Motoriduttori", "scelta", 1, "Coclea", [1, 2], aiuto="bicoclea: 2 motoriduttori, oppure 1 con trasmissione")
    campo("regolazione", "Regolazione velocita'", "scelta", "variatore", "Coclea", list(REGOLAZIONI))
    campo("antiponte", "Coclea antiponte o300", "si_no", False, "Coclea")
    campo("kw_antiponte", "Motore antiponte", "scelta", 2.2, "Coclea", [2.2, 3.0], unita="kW")
    campo("chiusino", "Chiusino del tunnel", "scelta", "idraulico_pompa", "Dotazioni", list(CHIUSINI))
    campo("sponda_idr", "Sponda idraulica lato scarico", "si_no", False, "Dotazioni")
    campo("L_sponda", "Lunghezza sponda idraulica", "intero", 0, "Dotazioni", minimo=0, massimo=14000, passo=500, unita="mm",
          aiuto="0 = tutta la lunghezza")
    campo("protezione", "Protezione antinfortunistica", "scelta", "cancello_manuale", "Dotazioni", list(PROTEZIONI))
    campo("griglia", "Griglia di drenaggio su tunnel", "si_no", False, "Dotazioni")
    campo("quadro", "Quadro elettrico e CE", "si_no", False, "Dotazioni", aiuto="no = quasi macchina senza impianto elettrico")
    campo("pompa", "Pompa sotto il tunnel", "scelta", "nessuna", "Dotazioni", ["nessuna", "strazzari", "lobi"],
          aiuto="a prezzo di listino 2026 (non ci sono regole di costo)")
    campo("celle", "Celle di carico (4)", "si_no", False, "Dotazioni", aiuto="a prezzo di listino 2026")
    campo("antionda", "Bavero antionda", "si_no", False, "Dotazioni", aiuto="listino 2026 al metro, sulla lunghezza utile")
    campo("extra_kg", "Carpenteria extra", "intero", 0, "Dotazioni", minimo=0, massimo=3000, passo=10, unita="kg",
          aiuto="telaio rialzato, rinforzi, portelloni: kg di inox in piu'")
    campo("quantita", "Quantita'", "intero", 1, "Offerta", minimo=1, massimo=20)
    campo("offerta", "Numero offerta", "testo", "prova", "Offerta")
    campo("cliente", "Cliente", "testo", "", "Offerta")
    return C


def _norm(param):
    p = {c["nome"]: c["predefinito"] for c in parametri()}
    for k, v in (param or {}).items():
        if v is not None and v != "":
            p[k] = v
    for k in ("L", "W", "H_opp", "H_sc", "L_sponda", "extra_kg", "quantita", "n_coclee", "d_coclea", "n_motori"):
        try:
            p[k] = int(float(str(p[k]).replace(",", ".")))
        except Exception:  # noqa: BLE001
            pass
    for k in ("kw", "kw_antiponte", "sp"):
        try:
            p[k] = float(str(p[k]).replace(",", "."))
        except Exception:  # noqa: BLE001
            pass
    for k in ("antiponte", "sponda_idr", "griglia", "quadro", "celle", "antionda"):
        p[k] = p[k] is True or str(p[k]).lower() in ("true", "si", "sì", "1", "on", "yes")
    avvisi = []
    lis = _listino_vs()
    if p["serie"] in ("VSA", "VSB") and lis:
        t = p["serie"][-1]
        tab = lis["base"][t]
        Ls = sorted(tab)
        if p["L"] not in tab:
            vic = min(Ls, key=lambda x: abs(x - p["L"]))
            avvisi.append("Serie %s: lunghezza %d non a listino, usata %d" % (p["serie"], p["L"], vic))
            p["L"] = vic
        r = tab[p["L"]]
        p["W"], p["H_sc"], p["H_opp"] = int(r["W"]), int(r["HS"]), int(r["HO"])
        p["n_coclee"], p["d_coclea"], p["sp"] = 1, 400, 2.0
        m = re.search(r"(\d+(?:[\.,]\d)?)", str(r["kw"]))
        if m:
            p["kw"] = float(m.group(1).replace(",", "."))
        p["regolazione"] = "variatore" if p["regolazione"] == "fissa" else p["regolazione"]
        p["sezione"] = "listino %s" % p["serie"]
    elif p["sezione"] not in ("libera", "", None) and not str(p["sezione"]).startswith("listino"):
        g = [x for x in _regole()[3] if str(x.get("sezione")) == str(p["sezione"])]
        if g:
            p["W"], p["H_opp"], p["H_sc"] = int(g[0]["W"]), int(g[0]["HO"]), int(g[0]["HS"])
            if g[0].get("coclee"):
                p["n_coclee"] = int(g[0]["coclee"])
    p["variatore"] = p["regolazione"] == "variatore"
    p["inverter"] = p["regolazione"] == "inverter"
    p["centralina"] = p["chiusino"] == "idraulico_centralina" or p["sponda_idr"]
    if p["n_coclee"] == 1:
        p["n_motori"] = 1
    if p["H_sc"] > p["H_opp"]:
        p["H_sc"], p["H_opp"] = p["H_opp"], p["H_sc"]
    return p, avvisi


# ------------------------------------------------------------------ calcoli
def _carpenteria(v, carp, extra_kg=0.0):
    c = {k: comune.valuta(f, v) for k, f in carp.items() if f not in (None, "")}
    c = {k: float(x) for k, x in c.items()}
    L = v["L"]
    teste = 2 * c["h_teste"] * c["larghezza_teste"] * c["sp_testate"] * 0.000008
    fianc = L * c["sv_fiancate"] * c["sp_fiancate"] * 0.000008
    t50 = c["fattore_tubi"] * 0.003 * (c["t50_contorno"] * c["n_telai"] + c["n_long50"] * L)
    t100 = c["fattore_tubi"] * 0.003 * (c["t100_contorno"] * c["n_telai"] + c["n_long100"] * L)
    tunnel = 0.044 * (v["D"] / 400.0) * c["lung_tunnel"] * v["NCO"]
    rinf = 33.5 * v["NCO"]
    base = teste + fianc + t50 + t100 + tunnel + rinf
    bic = base * (c.get("fattore_bicoclea_kg", 1.0) - 1.0) if v["NCO"] >= 2 else 0.0
    kg = base + bic + c.get("extra_kg", 0) + float(extra_kg or 0)
    return {"kg_teste": round(teste, 1), "kg_fiancate": round(fianc, 1), "kg_telaio_50x50": round(t50, 1),
            "kg_telaio_100x50": round(t100, 1), "kg_tunnel": round(tunnel, 1), "kg_rinforzo": rinf, "kg_bicoclea": round(bic, 1),
            "kg_extra": float(extra_kg or 0),
            "kg_totale": round(kg, 1), "euro_kg": c["costo_inox_kg"], "euro": round(kg * c["costo_inox_kg"], 2),
            "sv_fiancate": c["sv_fiancate"], "n_telai": int(c["n_telai"])}


def _distinta(v, regole):
    righe = []
    for r in regole:
        try:
            if not comune.valuta(r.get("condizione") or "True", v, True):
                continue
            q = comune.valuta(r.get("quantita") or "1", v, 1)
        except ValueError as e:
            righe.append({"gruppo": r.get("gruppo"), "codice": r.get("codice"), "descrizione": r.get("descrizione"), "um": r.get("um"),
                          "qta": None, "prezzo": None, "importo": 0.0, "fonte_prezzo": "", "fonte": r.get("fonte"),
                          "stato": "da confermare", "nota": str(e), "kit": r.get("kit") or ""})
            continue
        if not q:
            continue
        if r.get("prezzo") not in (None, ""):
            pz, fp = float(comune.valuta(r["prezzo"], v)), "formula regole"
        elif r.get("prezzo_anagrafica") not in (None, ""):
            pz, fp = float(r["prezzo_anagrafica"]), "anagrafica (stampe Onda %s)" % (r.get("anno_prezzo") or "")
        else:
            pz, fp = None, "manca"
        stato = str(r.get("stato") or "dedotto")
        stato = "confermato" if stato.startswith("confermato") else ("da confermare" if "confermare" in stato else "dedotto")
        righe.append({"gruppo": r.get("gruppo"), "codice": r.get("codice"), "descrizione": r.get("descrizione"), "um": r.get("um") or "PZ",
                      "qta": round(float(q), 2), "prezzo": pz, "importo": round(float(q) * pz, 2) if pz is not None else 0.0,
                      "fonte_prezzo": fp, "fonte": r.get("fonte"), "stato": stato, "kit": r.get("kit") or ""})
    # pezzi dentro un kit che ha gia' il suo prezzo: si elencano ma non si contano due volte
    kit_prezzati = {r["codice"] for r in righe if (r["prezzo"] or 0) > 50}
    for r in righe:
        if r["kit"] and r["kit"] in kit_prezzati:
            r["importo"] = 0.0
            r["fonte_prezzo"] = "dentro il kit %s" % r["kit"]
    # controlli: pezzi che devono esserci
    cod = " ".join(r["codice"] for r in righe)
    if not re.search(r"MR-(B\d{3}-\d{4}|STM|BONF)", cod):
        righe.append({"gruppo": "1 Motorizzazione", "codice": "", "descrizione": "RIDUTTORE coclea %g kW (combinazione mai usata nelle stampe)" % v["KW"],
                      "um": "PZ", "qta": v["NMOT"], "prezzo": None, "importo": 0.0, "fonte_prezzo": "manca",
                      "fonte": "nessuna stampa con questa motorizzazione", "stato": "da trovare", "kit": ""})
    if not re.search(r"MMEIE3-", cod):
        righe.append({"gruppo": "1 Motorizzazione", "codice": "", "descrizione": "MOTORE %g kW" % v["KW"], "um": "PZ", "qta": v["NMOT"],
                      "prezzo": None, "importo": 0.0, "fonte_prezzo": "manca", "fonte": "", "stato": "da trovare", "kit": ""})
    if v["D"] not in (400, 500) and not re.search(r"\bC-\d", cod):
        righe.append({"gruppo": "2 Coclea principale", "codice": "", "descrizione": "SPIRA COCLEA D%d" % v["D"], "um": "MT",
                      "qta": v["NCO"] * (math.ceil(v["LM"]) + 1), "prezzo": None, "importo": 0.0, "fonte_prezzo": "manca",
                      "fonte": "diametro fuori dalle stampe", "stato": "da trovare", "kit": ""})
    righe.sort(key=lambda r: (str(r["gruppo"]), 0 if r["codice"] else 1))
    for k, r in enumerate(righe, 1):
        r["pos"] = k
    return righe


def _listino(p, v):
    lis = _listino_vs()
    out = {"righe": [], "totale": None, "note": []}
    if not lis:
        out["note"].append("listino 2026 non trovato")
        return out
    acc = lis["acc"]

    def voce(chiave, qta=1, nome=None, esatta=False):
        for n, pz in acc.items():
            if (n.lower() == chiave.lower()) if esatta else n.lower().startswith(chiave.lower()):
                out["righe"].append({"voce": nome or n, "qta": qta, "prezzo": pz, "importo": round(qta * pz, 2), "fonte": "Listino Enologia 2026, foglio VS"})
                return
    base_ok = False
    if p["serie"] in ("VSA", "VSB"):
        t = p["serie"][-1]
        b = lis["base"][t].get(p["L"])
        if b:
            out["righe"].append({"voce": 'Vasca tipo "%s" L=%d' % (t, p["L"]), "qta": 1, "prezzo": b["prezzo"], "importo": b["prezzo"],
                                 "fonte": "Listino Enologia 2026, foglio VS"})
            base_ok = True
    if p["protezione"] == "cancello_manuale":
        voce("Protezione antinfortunistica mobile manuale")
    if p["quadro"]:
        if p["inverter"]:
            voce("Quadro elettrico con inverter")
        elif v["AP"]:
            voce("Quadro elettrico azionamento coclea e coclea antiponte")
        else:
            voce("Quadro elettrico azionamento coclea", esatta=True)
    if p["centralina"]:
        voce("Centralina 380 V")
    if p["sponda_idr"]:
        voce("Sponda idraulica azionata", qta=round(v["LSP"] / 1000.0, 1))
    if v["AP"]:
        voce("Coclea rompiponte")
    if p["griglia"]:
        voce("Griglia di drenaggio")
    extra = 0.0
    n0 = len(out["righe"])
    if p.get("pompa") == "strazzari":
        voce("Pompa Strazzari")
    elif p.get("pompa") == "lobi":
        voce("Pompa a lobi")
    if p.get("celle"):
        voce("N°04 celle di carico")
    if p.get("antionda"):
        voce("Bandella antionda", qta=round(v["L"] / 1000.0, 1))
    extra = sum(r["importo"] for r in out["righe"][n0:])
    out["extra_senza_costo"] = round(extra, 2)
    if base_ok:
        out["totale"] = round(sum(r["importo"] for r in out["righe"]), 2)
        out["note"].append("prezzo lordo di listino; lo sconto non si applica qui")
    else:
        out["note"].append("vasca su misura (VSS): la base non e' a listino, le righe sono solo le voci accessorie del listino 2026")
    return out


def _volume(v):
    # volume utile: sezione a trapezio (quota scarico) per la lunghezza; coefficiente dallo storico vasche
    return round(0.58 * v["L"] * v["W"] * v["HS"] / 1e9, 1)


def _in_griglia(p, griglia):
    if p["serie"] in ("VSA", "VSB"):
        return True, "listino %s" % p["serie"]
    for g in griglia:
        try:
            if int(g["W"]) == p["W"] and int(g["HO"]) == p["H_opp"] and int(g["HS"]) == p["H_sc"]:
                return True, str(g["sezione"])
        except Exception:  # noqa: BLE001
            continue
    return False, None


def testo_offerta(p, v, prezzo=None):
    q = p["quantita"]
    R = ["N°%02d Convogliatore a coclea per Uva interamente realizzato in AISI304 con le seguenti caratteristiche:" % q,
         "Lunghezza utile: %d mm." % p["L"],
         "Larghezza max. base %d mm." % p["W"],
         "Altezza sponde %d / %d mm. (lato scarico)" % (p["H_opp"], p["H_sc"]),
         ("Scarico su un lato L=%d mm." % p["L"]) if p["scarico"] == "lato" else "Scarico su testa lato motoriduttori",
         "Volume utile: %s mc" % ("%.1f" % _volume(v)).replace(".", ","),
         "Carpenteria in lam. Sp. %s e tubo 50x50 e 100x50" % ("%.1f" % v["SPL"]).replace(".", ",")]
    alb = {300: 90, 400: 114, 500: 168}.get(v["D"], 114)
    pre = "N°02 Coclea" if v["NCO"] >= 2 else "Coclea"
    R.append("%s ø%d p400 con tubo ø%d priva di supporti intermedi ma con profilo antiusura%s" %
             (pre, v["D"], alb, " e giunzione su ultimo tratto di coclea per permettere la rimozione delle coclee dall'interno della vasca" if v["NCO"] >= 2 else ""))
    kw = ("%.1f" % v["KW"]).replace(".", ",")
    if v["NCO"] >= 2 and v["NMOT"] >= 2:
        R.append("N°02 Motoriduttore ad assi ortogonali 380 V. da %s kW. Cad. con motori servoventilati 3 ph." % kw)
    elif v["NCO"] >= 2:
        R.append("Motoriduttore ad assi ortogonali 380 V. da %s kW. con trasmissione alle due coclee" % kw)
    elif p["variatore"]:
        R.append("Motovariariduttore ad assi ortogonali 380 V. da %s kW. con variatore di velocità meccanico" % kw)
    else:
        R.append("Motoriduttore ad assi ortogonali 380 V. da %s kW.%s" % (kw, " con motore servoventilato 3 ph. per inverter" if p["inverter"] else ""))
    if p["protezione"] == "cancello_manuale":
        R.append("Protezione antinfortunistica mobile tramite arganello manuale e microinteruttore di sicurezza")
    elif p["protezione"] == "ribaltamento":
        R.append("Protezione antinfortunistica mobile a ribaltamento con microinteruttore di sicurezza")
    if v["AP"]:
        R.append("Coclea ausiliaria antiponte ø300 p300 con albero ø90 azionata da motoriduttore ad assi ortogonali con motore 380 V. %s kW" %
                 ("%.1f" % v["KWAP"]).replace(".", ","))
    if p["sponda_idr"]:
        R.append("Sponde ad azionamento idraulico su lato scarico L=%d mossa da N°02 Cilindri idraulici azionati da centralina 380 V. 2,2 kW. "
                 "Con divisore di flusso meccanico e valvole di sicurezza \"anticaduta\"" % v["LSP"])
    ch = p["chiusino"]
    if ch == "idraulico_pompa":
        R.append("Chiusino azionato idraulicamente tramite pompa a comando manuale")
    elif ch == "idraulico_centralina":
        R.append("Tunnel di scarico lung. 600 mm. completo di portella di chiusura azionata idraulicamente da centralina con comando tramite elettrovalvole 24 V. c.c.")
    elif ch == "manuale":
        R.append("Chiusino ad azionamento manuale")
    if p["griglia"]:
        R.append("Griglia di drenaggio su tunnel di scarico con vasca raccolta mosto e attacco DN65F")
    if p.get("pompa") == "strazzari":
        R.append("Pompa Strazzari G6 5,5 Hp flangiata a coclea da ø400 mm con attacco a sfera ø120")
    elif p.get("pompa") == "lobi":
        R.append("Pompa a lobi con motore 380 V. 11,0 kW. servoventilato 3 ph., attacco Garolla ø120 e flangia per accoppiamento a tramoggia uva")
    if p.get("celle"):
        R.append("N°04 celle di carico con controllo a display e staffe di fissaggio")
    if p.get("antionda"):
        R.append("Bavero superiore con funzione anti onda L=%d mm. posto su sponda opposta allo scarico" % p["L"])
    if p["quadro"]:
        R.append("Impianto elettrico e documentazione C.E.")
    else:
        R.append("Dichiarazione di incorporazione per quasi macchina (senza impianto elettrico)")
    if prezzo:
        s = "{:,.2f}".format(prezzo).replace(",", "X").replace(".", ",").replace("X", ".")
        R.append("€ %s + IVA%s" % (s, " cad." if q > 1 else ""))
    return "\n".join(R)


# ------------------------------------------------------------------ prezzo da offerte simili
ANCORE = os.path.join(BASE, "dati", "ancore_vs.csv")


def parametri_da_testo(t):
    """Campi letti da un testo d'offerta (testo_vs.leggi) -> parametri del configuratore."""
    def f(x):
        try:
            return float(str(x).replace(",", ".")) if x not in (None, "", "None") else None
        except ValueError:
            return None

    def b(x):
        return x is True or str(x).strip().lower() in ("true", "1", "si")
    q = {"serie": "VSS", "sezione": "libera", "_disegno": False}
    for k in ("L", "W", "H_opp", "H_sc", "L_sponda", "kw_antiponte", "sp", "kw"):
        if f(t.get(k)):
            q[k] = f(t[k])
    if f(t.get("d_coclea")):
        q["d_coclea"] = int(f(t["d_coclea"]))
    q["n_coclee"] = min(2, int(f(t.get("n_coclee")) or 1))
    q["n_motori"] = int(f(t.get("n_motori")) or 1)
    q["scarico"] = t.get("scarico") or "lato"
    q["regolazione"] = "inverter" if b(t.get("inverter")) else ("variatore" if b(t.get("variatore")) else "fissa")
    for k in ("antiponte", "sponda_idr", "griglia", "quadro", "celle", "antionda"):
        q[k] = b(t.get(k))
    q["chiusino"] = t.get("chiusino") or "nessuno"
    pr = t.get("protezione") or "nessuna"
    q["protezione"] = pr if pr in ("cancello_manuale", "ribaltamento") else "nessuna"
    q["pompa"] = t.get("pompa") if t.get("pompa") in ("strazzari", "lobi") else "nessuna"
    if not q.get("kw"):
        L = q.get("L") or 6000
        q["kw"] = 5.5 if (q["n_coclee"] >= 2 or L > 6000) else (4.0 if L > 4000 else 3.0)
    return q


FORME = {"spett", "spettle", "spettabile", "srl", "srls", "spa", "snc", "sas", "sa", "sapa", "sarl", "sl", "gmbh", "ltd", "kg",
         "ditta", "az", "agr", "azienda", "agricola", "societa", "soc", "coop"}


def _cliente_chiave(nome):
    """Nome del cliente ridotto alle lettere, senza forma societaria e senza indirizzo: "Tecno Pi", "TECNOPI S.R.L." e
    "Tecnopi srl" danno tutti "tecnopi". Prima del 13/12 contava solo la prima parola: la grafia cambiava il prezzo."""
    s = (nome or "").lower()
    s = re.split(r",|\d|\bvia\b|\bloc\b|\bfraz\b", s)[0]
    s = re.sub(r"\b([a-z])\.(?=[a-z]\.)", r"\1", s).replace(".", " ")     # s.r.l. -> srl, Az.Agr. -> az agr
    parole = [w for w in re.findall(r"[a-z]+", s) if w not in FORME]
    return "".join(parole)


def _stesso_cliente(chiave, altra):
    """Stesso cliente se un nome contiene l'altro (almeno 5 lettere): "Puleo" e "Cantina Puleo" si riconoscono."""
    if len(chiave) < 5 or len(altra) < 5:
        return chiave == altra and bool(chiave)
    return chiave in altra or altra in chiave


def _numero_offerta(s):
    """'081_26', '081-26 R1', '81/26' -> (2026, 81); None se non e' un numero d'offerta."""
    m = re.match(r"\s*(\d{1,4})\s*[_\-/ ]\s*(\d{2})(?!\d)", str(s or ""))
    return (2000 + int(m.group(2)), int(m.group(1))) if m else None


def _ancore():
    """Offerte di vasca con prezzo e il loro costo ricalcolato con le regole di oggi (in memoria finche' regole e ancore non cambiano)."""
    import csv
    import json
    if not os.path.exists(ANCORE):
        return []
    k = ("ancore", os.path.getmtime(ANCORE), os.path.getmtime(REGOLE))
    if k in _cache:
        return _cache[k]
    out = []
    with open(ANCORE, encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            q = parametri_da_testo(json.loads(r["parametri"]))
            q["_senza_ancore"] = True
            try:
                c = configura(q)
            except Exception:  # noqa: BLE001
                continue
            out.append({"anno": int(r["anno"]), "offerta": r["numero_offerta"], "num": int(re.sub(r"\D", "", r["numero_offerta"].split("_")[0]) or 0),
                        "cliente": r["cliente"], "chiave": _cliente_chiave(r["cliente"]), "prezzo": float(r["prezzo"]),
                        "costo": c["costo_totale"], "extra": c["listino"].get("extra_senza_costo", 0), "NCO": c["parametri"]["n_coclee"],
                        "misure": "L%d W%d H%d/%d" % (q.get("L", 0), q.get("W", 0), q.get("H_opp", 0), q.get("H_sc", 0))})
    _cache[k] = out
    return out


# scelta delle offerte simili, tarata da _sorgente\03_prova.py sulle offerte 2023-2024 (non su quelle di prova 2025-2026)
ANC = {"pen_cliente": 0.5, "pen_anno": 0.0, "n": 25, "anni": 2, "rmin": 0.6, "rmax": 1.6, "modo": "rapporto"}


def prezzo_da_ancore(p, costo, extra=0.0, prima_di=None, n=None):
    """Prezzo da offerte simili: prezzo dell'offerta vecchia x costo nuovo / costo vecchio (regola dei rapporti di Alessandro,
    col costo del configuratore al posto del listino). Prima lo stesso cliente, poi tutti; ancore degli ultimi anni."""
    A = _ancore()
    if not A or not costo:
        return None
    oggi = date.today().year
    chiave = _cliente_chiave(p.get("cliente"))
    cand = []
    for a in A:
        if a["NCO"] != p["n_coclee"] or a["costo"] <= 0:
            continue
        if prima_di and (a["anno"], a["num"]) >= prima_di:
            continue
        rif = (prima_di[0] if prima_di else oggi)
        if a["anno"] < rif - ANC["anni"]:
            continue
        r = costo / a["costo"]
        if not ANC["rmin"] <= r <= ANC["rmax"]:
            continue
        stesso = _stesso_cliente(chiave, a["chiave"])
        d = abs(math.log(r)) + ANC["pen_anno"] * (rif - a["anno"]) + (0 if stesso else ANC["pen_cliente"])
        cand.append((d, stesso, a, r))
    if not cand:
        return None
    cand.sort(key=lambda x: x[0])
    scelte = cand[:(n or ANC["n"])]
    if ANC.get("modo") == "differenza":
        ric = float(_regole()[2].get("ricarico", 1.41) or 1.41)
        stime = [(a["prezzo"] - a["extra"]) + (costo - a["costo"]) * ric + extra for _d, _s, a, r in scelte]
    else:
        stime = [(a["prezzo"] - a["extra"]) * r + extra for _d, _s, a, r in scelte]
    stime.sort()
    val = stime[len(stime) // 2] if len(stime) % 2 else (stime[len(stime) // 2 - 1] + stime[len(stime) // 2]) / 2
    return {"valore": round(val, -1), "metodo": "offerte simili: prezzo vecchio x costo nuovo / costo vecchio (mediana di %d)" % len(scelte),
            "ancore": [{"offerta": a["offerta"], "anno": a["anno"], "cliente": a["cliente"], "misure": a["misure"], "prezzo": a["prezzo"],
                        "costo_config": a["costo"], "rapporto_costi": round(r, 3), "stesso_cliente": s} for _d, s, a, r in scelte]}


# ------------------------------------------------------------------ principale
def configura(param, uscite=None):
    p, avvisi = _norm(param)
    regole, carp, lav, griglia = _regole()
    v = comune.variabili(p)
    v["SPL"] = float(p.get("sp") or v["SPL"])
    righe = _distinta(v, regole)
    carpe = _carpenteria(v, carp, p.get("extra_kg", 0))
    L_ = {k: float(comune.valuta(f, v)) for k, f in lav.items() if f not in (None, "")}
    in_g, sez = _in_griglia(p, griglia)
    # ore d'officina: tarate sui kg della monococlea; la bicoclea ha il suo fattore sulle ore, che non si somma ai kg in piu'
    # (prima del 15/11 le ore si calcolavano sui kg gia' moltiplicati per 1,70 e poi ancora per 1,29: bicoclea contate 2,2 volte)
    kg_ore = carpe["kg_totale"] - carpe.get("kg_bicoclea", 0)
    ore_off = L_.get("ore_kg_officina", 0.1) * kg_ore + L_.get("ore_fisse_officina", 0)
    if v["NCO"] >= 2:
        ore_off *= L_.get("fattore_bicoclea_ore", 1.0)
    ore_dis = L_.get("ore_disegno_in_griglia", 4) if in_g else L_.get("ore_disegno_fuori_griglia", 18)
    costo_acq = round(sum(r["importo"] for r in righe), 2)
    costo_lav = round(ore_off * L_.get("tariffa_officina", 41.5) + ore_dis * L_.get("tariffa_disegno", 50), 2)
    costo_tot = round(costo_acq + carpe["euro"] + costo_lav, 2)
    ric = L_.get("ricarico", 1.41)
    lis = _listino(p, v)
    # pompa, celle e bavero non hanno regole di costo: entrano a prezzo di listino 2026
    stimato = round(costo_tot * ric + lis.get("extra_senza_costo", 0), -1)
    # sovrapprezzo fuori griglia: solo il costo del disegno in piu', la decisione resta ad Alessandro
    sovra = None
    if not in_g:
        sovra = round((L_.get("ore_disegno_fuori_griglia", 18) - L_.get("ore_disegno_in_griglia", 4)) * L_.get("tariffa_disegno", 50) * ric, -1)
        avvisi.append("Sezione fuori griglia: disegno nuovo (%d ore). A costo il disegno in piu' vale %d euro a prezzo; il sovrapprezzo lo decide Alessandro." %
                      (L_.get("ore_disegno_fuori_griglia", 18), sovra))
    da_costo = {"valore": stimato, "metodo": "(acquisti + carpenteria + lavoro) x %.2f, ricarico dei fogli a mano 2026" % ric, "ancore": []}
    anc = None
    if not (param or {}).get("_senza_ancore"):
        # se si rifa' un'offerta dell'archivio (numero scritto), quell'offerta e le successive non entrano tra le simili:
        # prima del 13/12 l'offerta trovava se stessa e il prezzo tornava "giusto" per costruzione
        prima = (param or {}).get("_prima_di") or _numero_offerta(p.get("offerta"))
        anc = prezzo_da_ancore(p, costo_tot, lis.get("extra_senza_costo", 0), prima_di=prima)
        if anc and prima and not (param or {}).get("_prima_di"):
            anc["metodo"] += "; escluse l'offerta %03d_%02d e le successive" % (prima[1], prima[0] % 100)
        if anc and not prima:
            mis = "L%d W%d H%d/%d" % (p.get("L", 0), p.get("W", 0), p.get("H_opp", 0), p.get("H_sc", 0))
            gemelle = [a["offerta"] for a in anc["ancore"] if a["misure"] == mis and abs(a["rapporto_costi"] - 1) < 0.005]
            if gemelle:
                avvisi.append("Tra le offerte simili c'e' %s con le stesse misure e lo stesso costo: se stai rifacendo quell'offerta, "
                              "scrivi il suo numero nel campo Numero offerta, cosi' non entra nel prezzo." % ", ".join(sorted(set(gemelle))))
    prezzo_st = dict(anc) if anc else dict(da_costo)
    prezzo_st["da_costo"] = stimato
    if p["serie"] in ("VSA", "VSB") and lis["totale"] and not anc:
        prezzo_val, metodo = lis["totale"], "listino 2026 lordo (nessuna offerta simile)"
    elif p["serie"] in ("VSA", "VSB") and lis["totale"]:
        # prima del 13/12 qui usciva il listino lordo come prezzo proposto; le offerte VSA e VSB stanno al 67-69% del lordo
        prezzo_val, metodo = anc["valore"], anc["metodo"] + "; listino 2026 lordo %s" % ("{:,.0f}".format(lis["totale"]).replace(",", "."))
    else:
        prezzo_val, metodo = prezzo_st["valore"], prezzo_st["metodo"]
    da_trovare = [r for r in righe if r["stato"] == "da trovare"]
    for r in da_trovare:
        avvisi.append("Manca in distinta: %s" % r["descrizione"])
    if v["L"] > 10000:
        avvisi.append("Oltre 10 m il costo a peso sottostima (memoria consuntivi: L=12000 costo 39.200 contro prezzo 73.000): partire dalle macchine lunghe vere.")
    codice = "VSS-%d-%d-%d/%d%s" % (p["L"], p["W"], p["H_opp"], p["H_sc"], "-BIC" if v["NCO"] >= 2 else "")
    if p["serie"] in ("VSA", "VSB"):
        codice = "%s-%d" % (p["serie"], p["L"])
    titolo = "%s %s L=%d" % ("Vasca a coclea" if v["NCO"] == 1 else "Vasca a due coclee", p["serie"], p["L"])
    testo = testo_offerta(p, v, prezzo_val)
    uscite = uscite or USCITE
    nome = re.sub(r"[^\w\-]", "_", "%s_%s" % (codice, p.get("offerta") or "prova"))
    dxf = png = None
    if (param or {}).get("_disegno", True):
        os.makedirs(uscite, exist_ok=True)
        dxf = os.path.join(uscite, nome + ".dxf")
        png = os.path.join(uscite, nome + ".png")
        try:
            from . import disegno_vs
            disegno_vs.disegna(p, v, righe, carpe, codice, dxf)
        except Exception as e:  # noqa: BLE001
            avvisi.append("DXF non riuscito: %s" % e)
            dxf = None
    if dxf:
        try:
            from . import disegno_vs
            disegno_vs.anteprima(dxf, png)
        except Exception as e:  # noqa: BLE001
            avvisi.append("anteprima non riuscita: %s" % e)
            png = None
    else:
        png = None
    con_codice = sum(1 for r in righe if r["codice"])
    con_prezzo = sum(1 for r in righe if r["prezzo"] is not None)
    return {
        "famiglia": SIGLA, "codice_macchina": codice, "titolo": titolo, "parametri": p,
        "distinta": [{k: r.get(k) for k in ("pos", "gruppo", "codice", "descrizione", "um", "qta", "prezzo", "importo", "fonte_prezzo", "fonte", "stato")}
                     for r in righe],
        "costo_acquisto": costo_acq,
        "costo_carpenteria": carpe["euro"],
        "carpenteria": carpe,
        "ore_stimate": round(ore_off + ore_dis, 1),
        "ore_dettaglio": {"officina": round(ore_off, 1), "disegno": ore_dis},
        "costo_lavoro": costo_lav,
        "costo_totale": costo_tot,
        "listino": lis,
        "prezzo_stimato": prezzo_st,
        "prezzo": {"valore": prezzo_val, "metodo": metodo},
        "griglia": {"sezione": sez, "in_griglia": in_g, "sovrapprezzo": sovra},
        "dxf": dxf, "png": png, "testo_offerta": testo, "avvisi": avvisi,
        "copertura": {"righe": len(righe), "con_codice": con_codice, "con_prezzo": con_prezzo, "da_trovare": len(da_trovare)},
        "data": date.today().isoformat(),
    }
