# -*- coding: utf-8 -*-
"""Disegno comune ai configuratori: fogli A3 in millimetri di carta, con viste in scala.

Un Disegno ha uno o piu' Fogli; ogni foglio raccoglie linee, polilinee, cerchi, archi, testi e quote.
Lo stesso contenuto esce in DXF (ezdxf, R2018, per AutoCAD LT e DraftSight) e in PNG (PIL), cosi'
l'anteprima e' esattamente il DXF. Le viste disegnano in millimetri veri: Vista(foglio, origine, scala).

Layer come nei disegni Favrin: 1QUOTE, 2ASSI, 3TESTO, 4NASCOSTA, 5SEZIONE, 6CORNICE, CARTIGLIO, DISTINTA, MACCHINA.
"""
import math
import os
from datetime import date

import numpy as np

LAYER = {"1QUOTE": (1, "CONTINUOUS"), "2ASSI": (4, "CENTER"), "3TESTO": (7, "CONTINUOUS"), "4NASCOSTA": (8, "DASHED"),
         "5SEZIONE": (3, "CONTINUOUS"), "6CORNICE": (5, "CONTINUOUS"), "CARTIGLIO": (5, "CONTINUOUS"),
         "DISTINTA": (7, "CONTINUOUS"), "MACCHINA": (7, "CONTINUOUS"), "SOLIDWORKS": (7, "CONTINUOUS"),
         "TRATTEGGIO": (8, "CONTINUOUS")}
RGB = {1: (200, 0, 0), 3: (0, 140, 0), 4: (0, 130, 170), 5: (30, 30, 190), 7: (0, 0, 0), 8: (120, 120, 120)}
FONT = r"C:\Windows\Fonts\arial.ttf"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dati", "cache_png")


class Foglio:
    def __init__(self, nome="Foglio 1", larghezza=420.0, altezza=297.0):
        self.nome, self.W, self.H = nome, larghezza, altezza
        self.ent = []
        self.segmenti = []        # blocchi di segmenti importati: (array Nx4, colori N, layer)
        self.cartiglio = None
        self.chiavi = {}          # indice del blocco di segmenti -> chiave della cache PNG

    # ---- primitive (mm di carta)
    def linea(self, a, b, layer="MACCHINA", tratto=False):
        self.ent.append({"t": "P", "pts": [tuple(a), tuple(b)], "chiuso": False, "layer": layer})

    def poli(self, pts, chiuso=False, layer="MACCHINA"):
        if len(pts) >= 2:
            self.ent.append({"t": "P", "pts": [tuple(p) for p in pts], "chiuso": chiuso, "layer": layer})

    def rett(self, x0, y0, x1, y1, layer="MACCHINA"):
        self.poli([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], True, layer)

    def cerchio(self, c, r, layer="MACCHINA"):
        self.ent.append({"t": "C", "c": tuple(c), "r": r, "layer": layer})

    def arco(self, c, r, a0, a1, layer="MACCHINA"):
        self.ent.append({"t": "A", "c": tuple(c), "r": r, "a0": a0, "a1": a1, "layer": layer})

    def testo(self, p, s, h=2.5, layer="3TESTO", rot=0.0, allinea="sx"):
        self.ent.append({"t": "T", "p": tuple(p), "s": str(s), "h": h, "rot": rot, "al": allinea, "layer": layer})

    def quota(self, a, b, dist, testo=None, h=2.2, layer="1QUOTE"):
        """Quota allineata fra a e b, spostata di dist (mm carta) a sinistra del verso a->b."""
        ax, ay = a
        bx, by = b
        L = math.hypot(bx - ax, by - ay)
        if L < 1e-6:
            return
        ux, uy = (bx - ax) / L, (by - ay) / L
        nx, ny = -uy, ux
        a2 = (ax + nx * dist, ay + ny * dist)
        b2 = (bx + nx * dist, by + ny * dist)
        s = 1 if dist >= 0 else -1
        self.linea((ax + nx * s * 1, ay + ny * s * 1), (a2[0] + nx * s * 1.5, a2[1] + ny * s * 1.5), layer)
        self.linea((bx + nx * s * 1, by + ny * s * 1), (b2[0] + nx * s * 1.5, b2[1] + ny * s * 1.5), layer)
        self.linea(a2, b2, layer)
        for p, d in ((a2, 1), (b2, -1)):                      # frecce chiuse
            q1 = (p[0] + d * ux * 2.5 + nx * 0.7, p[1] + d * uy * 2.5 + ny * 0.7)
            q2 = (p[0] + d * ux * 2.5 - nx * 0.7, p[1] + d * uy * 2.5 - ny * 0.7)
            self.poli([p, q1, q2], True, layer)
        ang = math.degrees(math.atan2(uy, ux))
        if ang > 90.5 or ang < -89.5:
            ang += 180
        m = ((a2[0] + b2[0]) / 2 + nx * 1.2 * (1 if dist >= 0 else -1) * 0 + nx * 0.8, (a2[1] + b2[1]) / 2 + ny * 0.8)
        self.testo(m, testo if testo is not None else "%d" % round(L), h, layer, rot=ang, allinea="centro")

    def importa_segmenti(self, seg, col, scala=1.0, origine=(0.0, 0.0), layer="SOLIDWORKS", chiave=None):
        """chiave: nome per tenere in cache l'immagine dei segmenti (sempre uguali, es. una vista NU-MAC)."""
        s = np.asarray(seg, dtype=float) * scala
        s[:, [0, 2]] += origine[0]
        s[:, [1, 3]] += origine[1]
        self.segmenti.append((s, np.asarray(col, dtype=np.int16), layer))
        if chiave:
            self.chiavi[len(self.segmenti) - 1] = "%s_%g_%g_%g" % (chiave, scala, origine[0], origine[1])

    # ---- cornice, cartiglio, tabella
    def cornice(self, campi, logo="FAVRIN S.r.l. - Via del Pian 3, 31049 Bigolino di Valdobbiadene (TV)"):
        W, H = self.W, self.H
        self.rett(10, 10, W - 10, H - 10, "6CORNICE")
        x0, y0, bw = W - 10 - 180, 10, 180.0
        self.cartiglio = {"x": x0, "y": y0, "campi": dict(campi)}
        righe = [("DENOMINAZIONE", 1.0), ("CODICE", 0.62), ("OFFERTA", 0.62), ("CLIENTE", 1.0), ("DATA", 0.5), ("SCALA", 0.5)]
        h = 7.0
        yy = y0
        self.rett(x0, y0, x0 + bw, y0 + h * 4 + 6, "CARTIGLIO")
        disp = [[("DENOMINAZIONE", 0, 120)], [("CODICE", 0, 70), ("OFFERTA", 70, 120)], [("CLIENTE", 0, 70), ("DATA", 70, 120)],
                [("DISEGNO", 0, 70), ("SCALA", 70, 120)]]
        for k, riga in enumerate(reversed(disp)):
            y = yy + k * h
            self.linea((x0, y), (x0 + 120, y), "CARTIGLIO")
            for nome, a, b in riga:
                self.linea((x0 + b, y), (x0 + b, y + h), "CARTIGLIO")
                self.testo((x0 + a + 1, y + h - 2.2), nome.capitalize() + ":", 1.4, "CARTIGLIO")
                self.testo((x0 + a + 1.5, y + 1.3), campi.get(nome, ""), 2.4, "CARTIGLIO")
        self.linea((x0, y0 + h * 4), (x0 + bw, y0 + h * 4), "CARTIGLIO")
        self.testo((x0 + 124, y0 + 22), "FAVRIN", 7, "CARTIGLIO")
        self.testo((x0 + 124, y0 + 16), "macchine per enologia", 2.0, "CARTIGLIO")
        self.testo((x0 + 124, y0 + 12), "e ortofrutta", 2.0, "CARTIGLIO")
        self.testo((x0 + 124, y0 + 3), "Revisione: %s" % campi.get("REVISIONE", "0"), 2.0, "CARTIGLIO")
        self.testo((x0 + 1, y0 + h * 4 + 1.6), logo, 1.8, "CARTIGLIO")
        _ = righe

    def tabella(self, x, y, colonne, righe, h=4.0, testo_h=2.0, layer="DISTINTA", titolo=None):
        """colonne: [(intestazione, larghezza mm)]; y = bordo superiore. Ritorna la y del bordo inferiore."""
        tot = sum(c[1] for c in colonne)
        if titolo:
            self.testo((x, y + 1.5), titolo, testo_h * 1.25, layer)
        tutte = [[c[0] for c in colonne]] + righe
        for k, r in enumerate(tutte):
            yy = y - (k + 1) * h
            self.linea((x, yy), (x + tot, yy), layer)
            xx = x
            for (nome, lar), v in zip(colonne, r):
                s = str(v)
                maxc = int(lar / (testo_h * 0.55))
                if len(s) > maxc:
                    s = s[:max(1, maxc - 1)] + "."
                self.testo((xx + 0.8, yy + (h - testo_h) / 2), s, testo_h, layer)
                xx += lar
        yb = y - len(tutte) * h
        self.linea((x, y), (x + tot, y), layer)
        xx = x
        for _n, lar in colonne:
            self.linea((xx, y), (xx, yb), layer)
            xx += lar
        self.linea((xx, y), (xx, yb), layer)
        return yb


class Vista:
    """Disegna in mm veri dentro un foglio: p_foglio = origine + p / scala (scala 20 = 1:20)."""

    def __init__(self, foglio, origine, scala):
        self.f, self.o, self.s = foglio, origine, float(scala)

    def P(self, p):
        return (self.o[0] + p[0] / self.s, self.o[1] + p[1] / self.s)

    def linea(self, a, b, layer="MACCHINA"):
        self.f.linea(self.P(a), self.P(b), layer)

    def poli(self, pts, chiuso=False, layer="MACCHINA"):
        self.f.poli([self.P(p) for p in pts], chiuso, layer)

    def rett(self, x0, y0, x1, y1, layer="MACCHINA"):
        self.poli([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], True, layer)

    def cerchio(self, c, r, layer="MACCHINA"):
        self.f.cerchio(self.P(c), r / self.s, layer)

    def arco(self, c, r, a0, a1, layer="MACCHINA"):
        self.f.arco(self.P(c), r / self.s, a0, a1, layer)

    def testo(self, p, s, h=2.5, layer="3TESTO", rot=0.0, allinea="sx"):
        self.f.testo(self.P(p), s, h, layer, rot, allinea)

    def quota(self, a, b, dist_mm_carta, testo=None, h=2.2):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        self.f.quota(self.P(a), self.P(b), dist_mm_carta, testo if testo is not None else "%d" % round(L), h)


class Disegno:
    def __init__(self):
        self.fogli = []

    def foglio(self, nome, W=420.0, H=297.0):
        f = Foglio(nome, W, H)
        self.fogli.append(f)
        return f

    # ------------------------------------------------------------------ DXF
    def salva_dxf(self, path):
        import ezdxf
        doc = ezdxf.new("R2018", setup=True)
        doc.header["$INSUNITS"] = 4
        for n, (col, lt) in LAYER.items():
            if n not in doc.layers:
                doc.layers.add(n, color=col, linetype=lt if lt in doc.linetypes else "CONTINUOUS")
        if "CARTIGLIO_FAVRIN_CFG" not in doc.blocks:
            blk = doc.blocks.new("CARTIGLIO_FAVRIN_CFG")
            for k, tag in enumerate(("DENOMINAZIONE", "CODICE", "OFFERTA", "CLIENTE", "DATA", "SCALA", "DISEGNO", "REVISIONE", "COMMESSA")):
                blk.add_attdef(tag, (0, -k * 3.0), dxfattribs={"height": 1.0, "invisible": 1})
        msp = doc.modelspace()
        dx = 0.0
        grezzi = []                     # segmenti importati (migliaia): scritti a mano come LINE, ezdxf sarebbe lentissimo
        for f in self.fogli:
            self._dxf_foglio(msp, f, dx)
            for seg, col, layer in f.segmenti:
                grezzi.append((seg, col, layer, dx))
            dx += f.W + 40
        if not grezzi:
            doc.saveas(path)
            return path
        import io
        owner = msp.block_record_handle
        gen = doc.entitydb.handles
        pezzi = []
        for seg, col, layer, ox in grezzi:
            for (x0, y0, x1, y1), c in zip(seg.tolist(), col.tolist()):
                c = int(c) if 0 < int(c) < 256 else 256
                pezzi.append("  0\nLINE\n  5\n%s\n330\n%s\n100\nAcDbEntity\n  8\n%s\n 62\n%d\n100\nAcDbLine\n 10\n%.4f\n 20\n%.4f\n 30\n0.0\n"
                             " 11\n%.4f\n 21\n%.4f\n 31\n0.0\n" % (gen.next(), owner, layer, c, x0 + ox, y0, x1 + ox, y1))
        buf = io.StringIO()
        doc.write(buf)
        s = buf.getvalue()
        i = s.index("ENTITIES")
        j = s.index("  0\nENDSEC", i)
        s = s[:j] + "".join(pezzi) + s[j:]
        with open(path, "w", encoding="utf-8", newline="\r\n") as fh:
            fh.write(s)
        return path

    def _dxf_foglio(self, msp, f, dx):
        from ezdxf.enums import TextEntityAlignment
        al = {"sx": TextEntityAlignment.LEFT, "centro": TextEntityAlignment.CENTER, "dx": TextEntityAlignment.RIGHT}
        for e in f.ent:
            L = {"layer": e["layer"]}
            if e["t"] == "P":
                msp.add_lwpolyline([(x + dx, y) for x, y in e["pts"]], close=e["chiuso"], dxfattribs=L)
            elif e["t"] == "C":
                msp.add_circle((e["c"][0] + dx, e["c"][1]), e["r"], dxfattribs=L)
            elif e["t"] == "A":
                msp.add_arc((e["c"][0] + dx, e["c"][1]), e["r"], e["a0"], e["a1"], dxfattribs=L)
            elif e["t"] == "T":
                t = msp.add_text(e["s"], height=e["h"], rotation=e["rot"], dxfattribs={**L, "style": "OpenSans"})
                t.set_placement((e["p"][0] + dx, e["p"][1]), align=al.get(e["al"], TextEntityAlignment.LEFT))
        if f.cartiglio:
            ins = msp.add_blockref("CARTIGLIO_FAVRIN_CFG", (f.cartiglio["x"] + dx, f.cartiglio["y"]), dxfattribs={"layer": "CARTIGLIO"})
            ins.add_auto_attribs({k: str(v) for k, v in f.cartiglio["campi"].items()
                                  if k in ("DENOMINAZIONE", "CODICE", "OFFERTA", "CLIENTE", "DATA", "SCALA", "DISEGNO", "REVISIONE", "COMMESSA")})

    # ------------------------------------------------------------------ PNG
    def salva_png(self, path, indice=0, larghezza_px=2400):
        from PIL import Image, ImageDraw, ImageFont
        f = self.fogli[indice]
        k = larghezza_px / f.W
        Hpx = int(f.H * k)
        im = Image.new("RGB", (larghezza_px, Hpx), "white")
        dr = ImageDraw.Draw(im)

        def P(p):
            return (p[0] * k, Hpx - p[1] * k)

        def colore(layer):
            return RGB.get(LAYER.get(layer, (7, ""))[0], (0, 0, 0))

        for kb, (seg, col, _layer) in enumerate(f.segmenti):
            chiave = f.chiavi.get(kb)
            cache = os.path.join(CACHE, "%s_%dx%d.png" % (chiave, larghezza_px, Hpx)) if chiave else None
            if cache and os.path.exists(cache):
                strato = Image.open(cache).convert("RGBA")
            else:
                strato = Image.new("RGBA", (larghezza_px, Hpx), (255, 255, 255, 0))
                ds = ImageDraw.Draw(strato)
                for (x0, y0, x1, y1), c in zip(seg.tolist(), col.tolist()):
                    rgb = RGB.get(int(c), (40, 40, 40)) if int(c) in (1, 3, 4, 5, 8) else (30, 30, 30)
                    ds.line([P((x0, y0)), P((x1, y1))], fill=rgb + (255,), width=1)
                if cache:
                    os.makedirs(CACHE, exist_ok=True)
                    strato.save(cache)
            im.paste(strato, (0, 0), strato)
        fonts = {}
        for e in f.ent:
            c = colore(e["layer"])
            w = 2 if e["layer"] in ("MACCHINA", "6CORNICE", "5SEZIONE") else 1
            if e["t"] == "P":
                pts = [P(p) for p in e["pts"]]
                if e["chiuso"]:
                    pts.append(pts[0])
                dr.line(pts, fill=c, width=w)
            elif e["t"] == "C":
                x, y = P(e["c"])
                r = e["r"] * k
                dr.ellipse([x - r, y - r, x + r, y + r], outline=c, width=w)
            elif e["t"] == "A":
                x, y = P(e["c"])
                r = e["r"] * k
                dr.arc([x - r, y - r, x + r, y + r], -e["a1"], -e["a0"], fill=c, width=w)
            elif e["t"] == "T":
                hp = max(6, int(e["h"] * k * 1.25))
                if hp not in fonts:
                    try:
                        fonts[hp] = ImageFont.truetype(FONT, hp)
                    except OSError:
                        fonts[hp] = ImageFont.load_default()
                ft = fonts[hp]
                x, y = P(e["p"])
                bb = dr.textbbox((0, 0), e["s"], font=ft)
                tw, th = bb[2] - bb[0], bb[3] - bb[1]
                if abs(e["rot"]) < 0.5:
                    xx = x - (tw / 2 if e["al"] == "centro" else tw if e["al"] == "dx" else 0)
                    dr.text((xx, y - hp), e["s"], fill=c, font=ft)
                else:
                    tmp = Image.new("RGBA", (tw + 4, hp + 6), (255, 255, 255, 0))
                    ImageDraw.Draw(tmp).text((2, 0), e["s"], fill=c + (255,), font=ft)
                    rot = tmp.rotate(e["rot"], expand=True)
                    a = math.radians(e["rot"])
                    off = (tw / 2 if e["al"] == "centro" else 0)
                    cx = x + math.cos(a) * off - math.sin(a) * hp * 0.5
                    cy = y - math.sin(a) * off - math.cos(a) * hp * 0.5
                    im.paste(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)), rot)
        im.save(path)
        return path


def _catene(seg, col):
    """Unisce i segmenti consecutivi che si toccano in polilinee (meno entita' nel DXF)."""
    out = []
    if len(seg) == 0:
        return out
    cur = [(seg[0][0], seg[0][1]), (seg[0][2], seg[0][3])]
    cc = col[0]
    for (x0, y0, x1, y1), c in zip(seg[1:], col[1:]):
        if c == cc and abs(x0 - cur[-1][0]) < 1e-6 and abs(y0 - cur[-1][1]) < 1e-6:
            cur.append((x1, y1))
        else:
            out.append((cur, cc))
            cur, cc = [(x0, y0), (x1, y1)], c
    out.append((cur, cc))
    return out


def oggi():
    return date.today().strftime("%d/%m/%Y")


def assicura_cartella(p):
    os.makedirs(p, exist_ok=True)
    return p
