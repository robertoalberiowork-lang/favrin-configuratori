# -*- coding: utf-8 -*-
"""Lavoro Codex sulla resa grafica dei disegni vasche (13/12/2026).
Genera i tre casi di prova col configuratore vero (vs_config, com'e' in quel momento):

    py -3 -I genera_casi.py prima     -> disegni\\prima\\   e disegni\\casi.json (dati d'ingresso del disegno, senza prezzi)
    py -3 -I genera_casi.py dopo      -> disegni\\dopo\\

Nei fogli: niente nome cliente, niente numero d'offerta (campo OFFERTA = "ESEMPIO"). Nessun file in uscite\\."""
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
sys.path.insert(0, BASE)
from vs_config import vs, disegno_vs  # noqa: E402

CASI = [
    ("VSS_S04", {"serie": "VSS", "sezione": "S04", "L": 7000, "W": 3000, "H_opp": 2400, "H_sc": 1600, "n_coclee": 1, "n_motori": 1,
                 "kw": 5.5, "regolazione": "fissa", "antiponte": True, "chiusino": "idraulico_pompa", "sponda_idr": False,
                 "protezione": "cancello_manuale", "griglia": False, "quadro": False, "antionda": True, "sp": 2.5}),
    ("VSA_L4000", {"serie": "VSA", "L": 4000, "chiusino": "idraulico_pompa", "protezione": "cancello_manuale", "quadro": True}),
    ("VSB_L4000", {"serie": "VSB", "sezione": "listino VSB", "L": 4000, "W": 2000, "H_opp": 1650, "H_sc": 900, "n_coclee": 1,
                   "n_motori": 1, "kw": 3.0, "regolazione": "variatore", "antiponte": False, "chiusino": "idraulico_pompa",
                   "sponda_idr": False, "protezione": "cancello_manuale", "griglia": False, "quadro": True, "antionda": False, "sp": 2.0}),
]


def main(modo):
    out = os.path.join(QUI, "disegni", modo)
    os.makedirs(out, exist_ok=True)
    catturati = {}
    orig = disegno_vs.disegna

    def cattura(p, v, righe, carpe, codice, out_dxf):
        catturati[os.path.basename(out_dxf)] = {
            "p": {k: p.get(k) for k in ("serie", "sezione", "L", "W", "H_opp", "H_sc", "n_coclee", "d_coclea", "kw", "antiponte",
                                        "chiusino", "sponda_idr", "L_sponda", "protezione", "scarico", "quadro")} | {"offerta": "ESEMPIO"},
            "v": v,
            "righe": [{"pos": r["pos"], "codice": r["codice"], "descrizione": r["descrizione"], "qta": r["qta"]} for r in righe],
            "carpe": {k: x for k, x in carpe.items() if k != "euro" and not k.startswith("euro")},
            "codice": codice}
        return orig(p, v, righe, carpe, codice, out_dxf)

    disegno_vs.disegna = cattura
    for nome, q in CASI:
        q = dict(q, offerta="ESEMPIO", _senza_ancore=True, _disegno=True)
        r = vs.configura(q, uscite=out)
        dest = os.path.join(out, nome)
        for ext, f in (("dxf", r["dxf"]), ("png", r["png"])):
            if not f:
                print("MANCA", nome, ext, r["avvisi"])
                continue
            if os.path.exists(dest + "." + ext):
                os.remove(dest + "." + ext)
            os.replace(f, dest + "." + ext)
        catturati[nome] = catturati.pop(os.path.basename(r["dxf"]))
        print(nome, r["codice_macchina"], "scala", "->", dest)
    if modo == "prima":
        with open(os.path.join(QUI, "disegni", "casi.json"), "w", encoding="utf-8") as fh:
            json.dump(catturati, fh, ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "prima")
