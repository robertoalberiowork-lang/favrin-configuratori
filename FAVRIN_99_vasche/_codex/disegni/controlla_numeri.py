# -*- coding: utf-8 -*-
"""Confronta i numeri di due serie di DXF (prima e dopo la nuova grafica).

    py -3 -I controlla_numeri.py prima out

Per ogni DXF con lo stesso nome nelle due cartelle:
  - QUOTE: il numero scritto su ogni quota deve coincidere con la misura vera della quota (entro 0,5 mm);
    ogni quota di prima (testo e misura) deve esserci anche dopo;
  - CARTIGLIO: gli attributi del blocco cartiglio devono essere uguali (tranne DATA);
  - TESTI: ogni numero scritto nei testi di prima deve comparire anche dopo (i numeri in piu' si elencano).
Esce con codice 1 se una quota o un attributo non torna."""
import os
import re
import sys

import ezdxf

NUM = re.compile(r"\d+(?:[.,]\d+)?")


def _testi(ent, out):
    t = ent.dxftype()
    if t == "TEXT":
        out.append(ent.dxf.text)
    elif t == "MTEXT":
        out.append(ent.plain_text())
    elif t == "INSERT":
        for a in ent.attribs:
            pass
        try:
            for e in ent.virtual_entities():
                if e.dxftype() in ("TEXT", "MTEXT", "INSERT"):
                    _testi(e, out)
        except Exception:  # noqa: BLE001
            pass


def leggi(f):
    doc = ezdxf.readfile(f)
    msp = doc.modelspace()
    quote, errori, attr, testi = [], [], {}, []
    for d in msp.query("DIMENSION"):
        m = d.get_measurement()
        m = abs(m) if isinstance(m, (int, float)) else float(m.magnitude)
        t = d.dxf.get("text", "") or "<>"
        scritto = t.replace("<>", "%g" % round(m, 1))
        nums = [float(x.replace(",", ".")) for x in NUM.findall(scritto)]
        if not nums or all(abs(n - m) > 0.5 for n in nums):
            errori.append("quota '%s' misura %.1f" % (scritto, m))
        quote.append((re.sub(r"\s+", " ", scritto).strip(), round(m)))
    for ins in msp.query("INSERT"):
        for a in ins.attribs:
            attr[a.dxf.tag] = a.dxf.text
    for e in msp:
        if e.dxftype() in ("TEXT", "MTEXT", "INSERT"):
            _testi(e, testi)
    testi += list(attr.values())
    numeri = set()
    for t in testi:
        numeri.update(NUM.findall(t))
    return {"quote": quote, "errori": errori, "attr": attr, "numeri": numeri, "testi": testi}


def confronta(a, b, nome):
    male = []
    A, B = leggi(a), leggi(b)
    for e in B["errori"]:
        male.append("%s DOPO: %s" % (nome, e))
    misure_b = {}
    for t, m in B["quote"]:
        misure_b.setdefault(m, []).append(t)
    for t, m in A["quote"]:
        n = NUM.findall(t)
        if m not in misure_b or not any(set(n) <= set(NUM.findall(x)) for x in misure_b[m]):
            male.append("%s: quota di prima '%s' (%d) non trovata dopo" % (nome, t, m))
    for k, x in A["attr"].items():
        if k == "DATA":
            continue
        if B["attr"].get(k) != x:
            male.append("%s: cartiglio %s prima '%s' dopo '%s'" % (nome, k, x, B["attr"].get(k)))
    persi = sorted(A["numeri"] - B["numeri"], key=lambda s: float(s.replace(",", ".")))
    nuovi = sorted(B["numeri"] - A["numeri"], key=lambda s: float(s.replace(",", ".")))
    print("== %s: quote prima %d dopo %d; numeri nei testi prima %d dopo %d" % (nome, len(A["quote"]), len(B["quote"]), len(A["numeri"]), len(B["numeri"])))
    print("   quote dopo:", sorted(B["quote"], key=lambda x: x[1]))
    if persi:
        print("   numeri dei testi di prima che dopo non ci sono:", persi)
    if nuovi:
        print("   numeri nuovi nei testi:", nuovi)
    return male


def main(da, a):
    male = []
    for f in sorted(os.listdir(da)):
        if f.lower().endswith(".dxf") and os.path.exists(os.path.join(a, f)):
            male += confronta(os.path.join(da, f), os.path.join(a, f), f)
    print()
    print("ESITO:", "OK" if not male else "NON TORNA")
    for m in male:
        print("  -", m)
    return 1 if male else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
