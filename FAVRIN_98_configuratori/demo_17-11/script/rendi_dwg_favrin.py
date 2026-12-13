"""Rende in PNG un DWG d'offerta Favrin con il lettore del volume 81 (solo lettura). Uso: leggi_dwg.py file.dwg cartella_uscita"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
A = r"C:\Users\rober\Desktop\DOCS DA USB\favrin"
sys.path.insert(0, os.path.join(A, "FAVRIN_81_analisi_cad"))
import numpy as np
import dwg_leggi as D
import dwg_oggetti as O
import disegna as G

p, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
base = os.path.join(out, os.path.splitext(os.path.basename(p))[0])
dati = open(p, "rb").read()
ver = dati[:6].decode("latin-1")
print("versione", ver, D.VERSIONI.get(ver))
sez = D.sezioni_2004(dati) if ver in ("AC1018", "AC1024", "AC1027", "AC1032") else None
ext, byt = D.anteprima(dati, sez)
if byt:
    open(base + "_miniatura." + ext, "wb").write(byt)
mod = O.costruisci(dati, ver, sez)
for spazio in ("model", "paper"):
    S, C, T = G.appiattisci(mod, spazio)
    print(spazio, "segmenti", len(S), "testi", len(T))
    if len(S) == 0:
        continue
    G.rendi(S, C, T, base + "_%s.png" % spazio, lato=3000)
    et, riq = G.isole(S)
    big = sorted(((len(S[et == k]), k, r) for k, r in riq.items()), reverse=True)[:12]
    for n, k, (a, b, c, d) in big:
        tt = [s for x, y, _h, _r, s, _c, _a in T if s and a <= x <= c and b <= y <= d]
        print("  isola", k, "seg", n, "riq", [round(v) for v in (a, b, c, d)], "testi:", " | ".join(tt[:40])[:600])
        m = (S[:, 0] >= a) & (S[:, 2] <= c) & (S[:, 1] >= b) & (S[:, 3] <= d)
        tsel = [t for t in T if a <= t[0] <= c and b <= t[1] <= d]
        if n >= 30:
            G.rendi(S[m], [C[i] for i in np.nonzero(m)[0]] if not isinstance(C, np.ndarray) else C[m], tsel, base + "_%s_isola%d.png" % (spazio, k), lato=2400)
