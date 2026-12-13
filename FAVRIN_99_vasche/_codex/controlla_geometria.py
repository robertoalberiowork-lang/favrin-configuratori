# -*- coding: utf-8 -*-
"""Controllo di Claude sul lavoro Codex (13/12/2026): la geometria disegnata non cambia e il DXF resta semplice per AutoCAD LT.

    py -3 -I controlla_geometria.py disegni\\prima disegni\\out

Per ogni DXF: raggi di cerchi e archi, lunghezze dei lati di polilinee e linee sui layer della macchina
(MACCHINA, 5SEZIONE, 4NASCOSTA), confrontati come insiemi (le viste possono spostarsi sul foglio, le misure no).
Poi: versione DXF, audit ezdxf, tipi di entita', stili di testo e caratteri, spessori sui layer."""
import collections
import math
import os
import sys

import ezdxf

STRATI = ("MACCHINA", "5SEZIONE", "4NASCOSTA", "DETTAGLI")
AMMESSI = {"LINE", "LWPOLYLINE", "CIRCLE", "ARC", "TEXT", "MTEXT", "DIMENSION", "LEADER", "MULTILEADER", "INSERT", "HATCH", "POINT", "SOLID"}


def misure(f):
    doc = ezdxf.readfile(f)
    c = collections.Counter()
    for e in doc.modelspace():
        if e.dxf.layer not in STRATI:
            continue
        t = e.dxftype()
        if t in ("CIRCLE", "ARC"):
            c[(t, round(e.dxf.radius, 1))] += 1
        elif t == "LINE":
            c[("seg", round(math.dist((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)), 1))] += 1
        elif t == "LWPOLYLINE":
            pts = [tuple(p[:2]) for p in e.get_points()]
            if e.closed:
                pts.append(pts[0])
            for a, b in zip(pts, pts[1:]):
                c[("seg", round(math.dist(a, b), 1))] += 1
    return doc, c


def main(da, a):
    male = 0
    for f in sorted(os.listdir(da)):
        if not f.endswith(".dxf"):
            continue
        _d0, c0 = misure(os.path.join(da, f))
        d1, c1 = misure(os.path.join(a, f))
        persi, nuovi = c0 - c1, c1 - c0
        print("==", f, "| elementi macchina prima %d dopo %d" % (sum(c0.values()), sum(c1.values())))
        if persi:
            male += 1
            print("   MISURE DI PRIMA CHE MANCANO DOPO:", sorted(persi.items()))
        if nuovi:
            print("   misure in piu' dopo:", sorted(nuovi.items()))
        au = d1.audit()
        tipi = collections.Counter(e.dxftype() for e in d1.modelspace())
        fuori = set(tipi) - AMMESSI
        print("   versione", d1.dxfversion, "| audit errori", len(au.errors), "corretti", len(au.fixes), "| entita'", dict(tipi))
        if fuori or au.errors:
            male += 1
            print("   ENTITA' NON AMMESSE O ERRORI:", fuori, au.errors[:5])
        print("   stili di testo:", {s.dxf.name: s.dxf.font for s in d1.styles})
        print("   dimstyle:", [s.dxf.name for s in d1.dimstyles], "| $LWDISPLAY", d1.header.get("$LWDISPLAY"),
              "| $LTSCALE", d1.header.get("$LTSCALE"))
        print("   layer:", {l.dxf.name: (l.dxf.color, l.dxf.linetype, l.dxf.get("lineweight")) for l in d1.layers})
        prox = [o.dxftype() for o in d1.objects if "PROXY" in o.dxftype()]
        if prox:
            male += 1
            print("   OGGETTI PROXY:", prox)
    print("\nESITO GEOMETRIA:", "OK" if not male else "NON TORNA")
    return 1 if male else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
