# -*- coding: utf-8 -*-
"""Genera i fogli (DXF e PNG) dei casi in casi\\*.json con il codice di disegno di favrin_config.

    py -3 genera.py                     # codice di questa cartella, uscite in prova\\
    py -3 genera.py --uscite dopo       # altra cartella di uscita
    py -3 genera.py --pacchetto <cartella che contiene favrin_config>

I casi hanno parametri, ambiente e distinta gia' calcolati dal configuratore (senza prezzi, cliente e offerta):
qui si chiama solo coc.disegna / nu.disegna, cioe' il disegno.
"""
import argparse
import glob
import json
import os
import sys
import time

QUI = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--pacchetto", default=QUI)
ap.add_argument("--casi", default=os.path.join(QUI, "casi"))
ap.add_argument("--uscite", default=os.path.join(QUI, "prova"))
ap.add_argument("--px", type=int, default=2000, help="larghezza dei PNG in pixel (il configuratore usa 2000)")
a = ap.parse_args()
sys.path.insert(0, os.path.abspath(a.pacchetto))
from favrin_config import coc, nu  # noqa: E402

os.makedirs(a.uscite, exist_ok=True)
for f in sorted(glob.glob(os.path.join(a.casi, "*.json"))):
    with open(f, encoding="utf-8") as h:
        c = json.load(h)
    t0 = time.time()
    p, amb, righe = c["p"], c["amb"], c["righe"]
    if c["famiglia"] == "COC":
        dis = coc.disegna(p, amb, righe, c["codice"])
    else:
        amb["MOD"] = {int(k): v for k, v in amb["MOD"].items()}
        dis, _info = nu.disegna(p, amb, righe, c["codice"])
    base = os.path.join(a.uscite, c["nome"])
    dis.salva_dxf(base + ".dxf")
    for k in range(len(dis.fogli)):
        dis.salva_png(base + "_f%d.png" % (k + 1), k, a.px)
    print("%-26s %d fogli  %.1f s" % (c["nome"], len(dis.fogli), time.time() - t0))
