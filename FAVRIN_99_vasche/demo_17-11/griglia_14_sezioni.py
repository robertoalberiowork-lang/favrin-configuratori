# -*- coding: utf-8 -*-
"""Immagine della griglia proposta (14 sezioni) letta dal foglio "Griglia VSS" di regole_VS.xlsx.
Schema delle sezioni in scala tra loro (larghezza W, sponda lato opposto HO, sponda lato scarico HS): non e' il disegno dell'ufficio tecnico."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import openpyxl  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
REGOLE = os.path.join(os.path.dirname(QUI), "regole_VS.xlsx")

ws = openpyxl.load_workbook(REGOLE, data_only=True)["Griglia VSS"]
righe = []
for r in list(ws.iter_rows(values_only=True))[1:]:
    if r and r[0] and isinstance(r[1], (int, float)):
        righe.append({"sez": r[0], "W": r[1], "HO": r[2], "HS": r[3], "nco": r[4], "off": r[5], "cos": r[6]})

fig, axs = plt.subplots(2, 7, figsize=(21, 7.4))
for ax, g in zip(axs.flat, righe):
    W, HO, HS = g["W"], g["HO"], g["HS"]
    fondo = 520 if g["nco"] == 1 else 1000
    pts = [(0, HO), (0, 650), (W / 2 - fondo / 2, 0), (W / 2 + fondo / 2, 0), (W, 650), (W, HS)]
    xs, ys = zip(*pts)
    listino = g["sez"].startswith("VS")
    ax.plot(xs, ys, color="#365f91" if not listino else "#1b7a2e", lw=2.2)
    for k in range(g["nco"]):
        cx = W / 2 + (k - (g["nco"] - 1) / 2) * 470
        ax.add_patch(plt.Circle((cx, 230), 200, fill=False, color="#888", lw=1))
    ax.annotate("", xy=(0, -260), xytext=(W, -260), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(W / 2, -480, "W %d" % W, ha="center", fontsize=9)
    ax.text(-120, HO / 2, "%d" % HO, ha="right", va="center", fontsize=9, rotation=90)
    ax.text(W + 120, HS / 2, "%d" % HS, ha="left", va="center", fontsize=9, rotation=90)
    nome = g["sez"].split(" ")[0] + (" (listino)" if listino else "") + (" bicoclea" if g["nco"] == 2 else "")
    ax.set_title("%s\n%s\n%d offerte, %d costruite" % (nome, g["sez"].split(" ", 1)[1], g["off"], g["cos"]), fontsize=10)
    ax.set_xlim(-700, 4000)
    ax.set_ylim(-700, 3000)
    ax.set_aspect("equal")
    ax.axis("off")
fig.suptitle("Griglia proposta FAVRIN_99: 14 sezioni (VSA e VSB di listino, S03-S14 da confermare con l'ufficio tecnico). "
             "Coprono il 60% delle offerte 2020-2026, il 77% con il lato scarico libero.", fontsize=12)
fig.text(0.5, 0.015, "Schema, non disegno: sinistra = sponda lato opposto (HO), destra = sponda lato scarico (HS), mm. "
         "Fonte: regole_VS.xlsx foglio Griglia VSS; dati\\griglia_riepilogo.txt. La lunghezza resta libera.", ha="center", fontsize=9, color="#555")
plt.tight_layout(rect=(0, 0.04, 1, 0.94))
out = os.path.join(QUI, "schermate", "05_griglia_14_sezioni.png")
plt.savefig(out, dpi=110)
print(out)
