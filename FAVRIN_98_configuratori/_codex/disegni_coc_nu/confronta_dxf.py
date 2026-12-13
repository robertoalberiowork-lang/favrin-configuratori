# -*- coding: utf-8 -*-
"""Confronta i numeri scritti in due DXF (prima e dopo): quote, valori delle tabelle, cartiglio.

    py -3 confronta_dxf.py prima\\caso.dxf dopo\\caso.dxf
    py -3 confronta_dxf.py prima dopo          # tutte le coppie con lo stesso nome

Legge TEXT, MTEXT, ATTRIB e i testi dentro le DIMENSION (se ci sono), toglie le etichette e confronta:
1) l'insieme dei numeri (con ripetizioni); 2) l'insieme dei testi interi. Stampa cosa c'e' solo prima e solo dopo.
Esce con codice 1 se un numero di prima manca dopo. Controlla anche che ezdxf.audit non trovi errori.
"""
import collections
import glob
import os
import re
import sys

import ezdxf

NUM = re.compile(r"\d+(?:[.,]\d+)?")


def testi(path):
    doc = ezdxf.readfile(path)
    errori = len(doc.audit().errors)
    out = []
    for e in doc.modelspace():
        t = e.dxftype()
        if t == "TEXT":
            out.append(e.dxf.text)
        elif t == "MTEXT":
            out.append(e.plain_text())
        elif t == "INSERT":
            out.extend(a.dxf.text for a in e.attribs)
        elif t == "DIMENSION":
            s = e.dxf.get("text", "")
            if s in ("", "<>"):
                s = "%g" % round(e.get_measurement(), 1) if hasattr(e, "get_measurement") else s
            out.append(s)
    return [s.strip() for s in out if s and s.strip()], errori


def numeri(ts):
    c = collections.Counter()
    for s in ts:
        for n in NUM.findall(s):
            c[n.replace(",", ".")] += 1
    return c


def confronta(a, b):
    ta, ea = testi(a)
    tb, eb = testi(b)
    na, nb = numeri(ta), numeri(tb)
    manca = na - nb
    nuovi = nb - na
    print("== %s" % os.path.basename(a))
    print("   testi %d -> %d, numeri %d -> %d, errori audit %d -> %d" % (len(ta), len(tb), sum(na.values()), sum(nb.values()), ea, eb))
    if manca:
        print("   NUMERI SOLO PRIMA:", dict(manca))
    if nuovi:
        print("   numeri solo dopo:", dict(nuovi))
    sa, sb = collections.Counter(ta), collections.Counter(tb)
    if sa - sb:
        print("   testi solo prima:", list((sa - sb).elements())[:60])
    if sb - sa:
        print("   testi solo dopo:", list((sb - sa).elements())[:60])
    return not manca and eb == 0


def main():
    a, b = sys.argv[1], sys.argv[2]
    ok = True
    if os.path.isdir(a):
        for f in sorted(glob.glob(os.path.join(a, "*.dxf"))):
            g = os.path.join(b, os.path.basename(f))
            if not os.path.exists(g):
                print("== %s: manca in %s" % (os.path.basename(f), b))
                ok = False
                continue
            ok = confronta(f, g) and ok
    else:
        ok = confronta(a, b)
    print("ESITO:", "stessi numeri" if ok else "DIFFERENZE DA GUARDARE")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
