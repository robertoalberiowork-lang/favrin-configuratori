# -*- coding: utf-8 -*-
"""Disegna i tre casi di esempio con il disegno_vs.py di questa cartella.

    py -3 -I prova_disegni.py            -> out\\<caso>.dxf e out\\<caso>.png
    py -3 -I controlla_numeri.py prima out

casi.json contiene gli stessi dati che il configuratore passa a disegno_vs.disegna(p, v, righe, carpe, codice, out_dxf)."""
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import disegno_vs  # noqa: E402


def main():
    out = os.path.join(QUI, "out")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(QUI, "casi.json"), encoding="utf-8") as fh:
        casi = json.load(fh)
    for nome, c in casi.items():
        dxf = os.path.join(out, nome + ".dxf")
        r = disegno_vs.disegna(c["p"], c["v"], c["righe"], c["carpe"], c["codice"], dxf)
        disegno_vs.anteprima(dxf, os.path.join(out, nome + ".png"))
        print(nome, r)


if __name__ == "__main__":
    main()
