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
from functools import lru_cache

import numpy as np

# Tipo di linea e spessore in centesimi di millimetro, su carta.
LAYER = {
    "1QUOTE": ("CONTINUOUS", 13), "2ASSI": ("CENTER", 13), "3TESTO": ("CONTINUOUS", 18),
    "4NASCOSTA": ("DASHED", 13), "5SEZIONE": ("CONTINUOUS", 25), "6CORNICE": ("CONTINUOUS", 50),
    "CARTIGLIO": ("CONTINUOUS", 18), "DISTINTA": ("CONTINUOUS", 13), "MACCHINA": ("CONTINUOUS", 35),
    "SOLIDWORKS": ("CONTINUOUS", 18), "TRATTEGGIO": ("CONTINUOUS", 13), "RIGHE_TABELLA": ("CONTINUOUS", 25),
}
TIPI_LINEA = {"CENTER": (4.5, -0.9, 0.8, -0.9), "DASHED": (2.4, -1.1)}
FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_GRASSETTO = r"C:\Windows\Fonts\arialbd.ttf"
STILE = "FAVRIN_ARIAL"
STILE_GRASSETTO = "FAVRIN_ARIAL_BOLD"
ATTRIBUTI = ("DENOMINAZIONE", "CODICE", "OFFERTA", "CLIENTE", "DATA", "SCALA", "DISEGNO", "REVISIONE", "COMMESSA")


@lru_cache(maxsize=64)
def _carattere(grassetto, pixel):
    from PIL import ImageFont
    return ImageFont.truetype(FONT_GRASSETTO if grassetto else FONT, pixel)


@lru_cache(maxsize=2)
def _altezza_maiuscole(grassetto):
    _, cima, _, base = _carattere(grassetto, 1000).getbbox("H", anchor="ls")
    return base - cima


class Foglio:
    def __init__(self, nome="Foglio 1", larghezza=420.0, altezza=297.0):
        self.nome, self.W, self.H = nome, larghezza, altezza
        self.ent = []
        self.segmenti = []        # blocchi di segmenti importati: (array Nx4, colori N, layer)
        self.cartiglio = None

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

    def testo(self, p, s, h=2.5, layer="3TESTO", rot=0.0, allinea="sx", larghezza=None, grassetto=False, colore=256):
        s = str(s)
        if not s:
            return
        fattore = 1.0
        if larghezza is not None:
            font = _carattere(grassetto, 1000)
            sx, _, dx, _ = font.getbbox(s, anchor="ls")
            ingombro = (max(dx, font.getlength(s)) - min(sx, 0)) * h / _altezza_maiuscole(grassetto)
            if ingombro:
                fattore = min(1.0, larghezza / ingombro)
        self.ent.append({"t": "T", "p": tuple(p), "s": s, "h": h, "rot": rot, "al": allinea,
                         "layer": layer, "fattore": fattore, "grassetto": grassetto, "colore": colore})

    def _freccia(self, p, u, layer, lunghezza=2.2):
        x, y = p
        ux, uy = u
        bx, by = x + lunghezza * ux, y + lunghezza * uy
        self.poli([p, (bx - 0.55 * uy, by + 0.55 * ux), (bx + 0.55 * uy, by - 0.55 * ux)], True, layer)

    def quota(self, a, b, dist, testo=None, h=2.5, layer="1QUOTE", riferimenti=None, lato_testo=1):
        """Quota allineata, con eventuali origini indipendenti per le linee di richiamo."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        lunghezza = math.hypot(dx, dy)
        if lunghezza < 1e-6:
            return
        ux, uy = dx / lunghezza, dy / lunghezza
        nx, ny = -uy, ux
        estremi = [(p[0] + nx * dist, p[1] + ny * dist) for p in (a, b)]
        for p, q in zip(riferimenti if riferimenti is not None else (a, b), estremi):
            verso = 1 if (q[0] - p[0]) * nx + (q[1] - p[1]) * ny >= 0 else -1
            self.linea((p[0] + nx * verso * 1.3, p[1] + ny * verso * 1.3),
                       (q[0] + nx * verso * 1.3, q[1] + ny * verso * 1.3), layer)
        self.linea(*estremi, layer)
        for p, verso in zip(estremi, (1, -1)):
            self._freccia(p, (verso * ux, verso * uy), layer, min(2.2, lunghezza / 3))
        ang = math.degrees(math.atan2(uy, ux))
        if ang > 90 or ang <= -90:
            ang += 180
            nx, ny = -nx, -ny
        off = 1.2 if lato_testo > 0 else -h - 1.2
        m = ((estremi[0][0] + estremi[1][0]) / 2 + nx * off, (estremi[0][1] + estremi[1][1]) / 2 + ny * off)
        self.testo(m, testo if testo is not None else "%d" % round(lunghezza), h, layer, rot=ang, allinea="centro")

    def quota_angolare(self, c, r, a0, a1, testo, posizione=None):
        layer = "1QUOTE"

        def punto(a, d):
            a = math.radians(a)
            return c[0] + d * math.cos(a), c[1] + d * math.sin(a)

        if a1 > a0:
            self.arco(c, r, a0, a1, layer)
            lunghezza = min(2.2, r * math.radians(a1 - a0) / 3)
            for a, verso in ((a0, 1), (a1, -1)):
                u = math.radians(a)
                self._freccia(punto(a, r), (-verso * math.sin(u), verso * math.cos(u)), layer, lunghezza)
                self.linea(punto(a, 1.4), punto(a, r + 1.3), layer)
        am = (a0 + a1) / 2
        if posizione is None:
            x, y = punto(am, r + 2.2)
            self.testo((x, y - 1.25), testo, layer=layer)
        else:
            x, y = posizione
            if a1 > a0:
                self.poli([punto(am, r), punto(am, r + 3), (x - 1.2, y + 1)], layer=layer)
            self.testo(posizione, testo, layer=layer)

    def importa_segmenti(self, seg, col, scala=1.0, origine=(0.0, 0.0), layer="SOLIDWORKS", chiave=None):
        """Memorizza i segmenti in coordinate di carta senza modificare gli array del chiamante."""
        s = np.asarray(seg, dtype=float) * scala
        s[:, [0, 2]] += origine[0]
        s[:, [1, 3]] += origine[1]
        self.segmenti.append((s, np.asarray(col, dtype=np.int16), layer))

    # ---- cornice, cartiglio, tabella
    def cornice(self, campi, logo="FAVRIN S.r.l. - Via del Pian 3, 31049 Bigolino di Valdobbiadene (TV)"):
        W, H = self.W, self.H
        self.rett(10, 10, W - 10, H - 10, "6CORNICE")
        x0, y0, bw = W - 10 - 245, 10, 245.0
        self.cartiglio = {"x": x0, "y": y0, "campi": dict(campi)}
        layer = "CARTIGLIO"
        h = 8.0
        sx, dx = 167.0, bw - 167.0
        self.rett(x0, y0, x0 + bw, y0 + 4 * h, layer)
        self.linea((x0 + sx, y0), (x0 + sx, y0 + 4 * h), layer)
        colonne = (93, 52, sx - 93 - 52)
        for divisorio in (colonne[0], sum(colonne[:2])):
            self.linea((x0 + divisorio, y0), (x0 + divisorio, y0 + 3 * h), layer)
        campiture = [("DISEGNO", "SCALA", "REVISIONE"), ("CLIENTE", "DATA"),
                     ("CODICE", "OFFERTA"), ("DENOMINAZIONE",)]
        for k, riga in enumerate(campiture):
            y = y0 + k * h
            if k:
                self.linea((x0, y), (x0 + sx, y), layer)
            x = x0
            for nome, larghezza in zip(riga, (sx,) if len(riga) == 1 else colonne):
                self.testo((x + 2, y + 5), nome.capitalize(), 1.8, layer)
                default = "0" if nome == "REVISIONE" else ""
                self.testo((x + 2, y + 1.3), campi.get(nome, default), 2.5, layer, larghezza=larghezza - 4)
                x += larghezza
        xa = x0 + sx
        self.linea((xa, y0 + 8), (xa + dx, y0 + 8), layer)
        xc = xa + dx / 2
        self.testo((xc, y0 + 22), "FAVRIN", 5, layer, allinea="centro", grassetto=True)
        self.testo((xc, y0 + 16), "macchine per enologia", 2, layer, allinea="centro")
        self.testo((xc, y0 + 12), "e ortofrutta", 2, layer, allinea="centro")
        self.testo((xc, y0 + 3), logo, 1.8, layer, allinea="centro", larghezza=dx - 4)

    def nota(self):
        self.testo((16, 16), "Disegno generato dalle regole: misure da verificare prima della produzione.",
                   larghezza=self.W - 268)

    def tabella(self, x, y, colonne, righe, h=4.4, testo_h=2.5, layer="DISTINTA", titolo=None,
                intestazione=True, numeriche=(), valori_misti=()):
        """Disegna da y verso il basso. Le colonne numeriche sono indicate con indici a partire da zero."""
        tot = sum(c[1] for c in colonne)
        if titolo:
            self.testo((x, y + 3), titolo, 3.5, layer, larghezza=tot, grassetto=True)
        tutte = ([tuple(c[0] for c in colonne)] if intestazione else []) + list(righe)
        yb = y - len(tutte) * h
        bordo = "RIGHE_TABELLA"
        margine = 2.5 if intestazione else 1.8
        self.rett(x, yb, x + tot, y, bordo)
        for k, riga in enumerate(tutte):
            yy = y - k * h
            testata = intestazione and k == 0
            if k:
                self.linea((x, yy), (x + tot, yy), bordo if intestazione and k == 1 else layer)
            xx = x
            for i, ((_, lar), v) in enumerate(zip(colonne, riga)):
                s = str(v)
                dx = i in numeriche or (i in valori_misti and s.lstrip("+-")[:1].isdigit())
                self.testo((xx + lar - margine if dx else xx + margine, yy - (h + testo_h) / 2 + 0.15),
                           s, testo_h, layer, allinea="dx" if dx else "sx", larghezza=lar - 2 * margine, grassetto=testata)
                xx += lar
        xx = x
        for _, lar in colonne[:-1]:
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

    def quota(self, a, b, dist_mm_carta, testo=None, h=2.5, riferimenti=None, lato_testo=1):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        self.f.quota(self.P(a), self.P(b), dist_mm_carta, testo if testo is not None else "%d" % round(L), h,
                     riferimenti=None if riferimenti is None else tuple(self.P(p) for p in riferimenti),
                     lato_testo=lato_testo)


class Disegno:
    def __init__(self):
        self.fogli = []

    def foglio(self, nome, W=420.0, H=297.0):
        f = Foglio(nome, W, H)
        self.fogli.append(f)
        return f

    def distinta(self, righe, campi, per=50):
        righe = sorted(righe, key=lambda r: int(r["pos"]))
        pezzi = [righe[i:i + per] for i in range(0, len(righe), per)] or [[]]
        colonne = [("Pos", 15), ("Codice", 48), ("Descrizione", 208), ("UM", 14),
                   ("Q.ta", 25), ("Prezzo", 36), ("Stato", 42)]
        for k, blocco in enumerate(pezzi, 1):
            f = self.foglio("Distinta %d" % k)
            f.cornice(dict(campi, SCALA="-"))
            valori = []
            for r in blocco:
                q = r["qta"]
                valori.append([r["pos"], r["codice"] or "(da trovare)", r["descrizione"], r["um"],
                               ("%g" % q).replace(".", ",") if isinstance(q, (int, float)) else q,
                               "" if r["prezzo"] is None else ("%.2f" % r["prezzo"]).replace(".", ","), r["stato"]])
            # Anche con 50 voci il bordo inferiore rimane sopra il cartiglio.
            f.tabella(16, 272, colonne, valori, h=min(4.4, 225 / (len(blocco) + 1)),
                      titolo="DISTINTA %s (%d di %d)" % (campi["CODICE"], k, len(pezzi)), numeriche=(0, 4, 5))
        return self

    # ------------------------------------------------------------------ DXF
    def salva_dxf(self, path):
        import ezdxf
        doc = ezdxf.new("R2018")
        doc.header["$INSUNITS"] = 4
        doc.header["$LTSCALE"] = 1.0
        doc.header["$LWDISPLAY"] = True
        for nome, tratti in TIPI_LINEA.items():
            doc.linetypes.add(nome, pattern=[sum(map(abs, tratti)), *tratti], description=nome)
        for nome, (lt, spessore) in LAYER.items():
            doc.layers.add(nome, color=7, linetype=lt, lineweight=spessore)
        doc.styles.add(STILE, font="arial.ttf")
        doc.styles.add(STILE_GRASSETTO, font="arialbd.ttf")
        blk = doc.blocks.new("CARTIGLIO_FAVRIN_CFG")
        for k, tag in enumerate(ATTRIBUTI):
            blk.add_attdef(tag, (0, -k * 3.0), dxfattribs={"height": 1.0, "invisible": 1, "style": STILE})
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
                pezzi.append("  0\nLINE\n  5\n%s\n330\n%s\n100\nAcDbEntity\n  8\n%s\n 62\n%d\n100\nAcDbLine\n 10\n%s\n 20\n%s\n 30\n0.0\n"
                             " 11\n%s\n 21\n%s\n 31\n0.0\n" % (gen.next(), owner, layer, c, x0 + ox, y0, x1 + ox, y1))
        buf = io.StringIO()
        doc.write(buf)
        s = buf.getvalue()
        j = s.index("\n", s.index("\nENTITIES\n") + 1) + 1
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
                t = msp.add_text(e["s"], height=e["h"], rotation=e["rot"],
                                 dxfattribs={**L, "style": STILE_GRASSETTO if e["grassetto"] else STILE,
                                             "width": e["fattore"], "color": e["colore"]})
                t.set_placement((e["p"][0] + dx, e["p"][1]), align=al.get(e["al"], TextEntityAlignment.LEFT))
        if f.cartiglio:
            ins = msp.add_blockref("CARTIGLIO_FAVRIN_CFG", (f.cartiglio["x"] + dx, f.cartiglio["y"]), dxfattribs={"layer": "CARTIGLIO"})
            ins.add_auto_attribs({k: str(v) for k, v in f.cartiglio["campi"].items() if k in ATTRIBUTI})

    # ------------------------------------------------------------------ PNG
    def salva_png(self, path, indice=0, larghezza_px=2400):
        from ezdxf.colors import aci2rgb
        from PIL import Image, ImageDraw

        f = self.fogli[indice]
        # Sovracampionamento per riprodurre anche gli spessori inferiori al pixel.
        fattore = 2
        k = fattore * larghezza_px / f.W
        altezza_px = round(f.H * larghezza_px / f.W)
        Hpx = fattore * altezza_px
        im = Image.new("RGB", (fattore * larghezza_px, Hpx), "white")
        dr = ImageDraw.Draw(im)

        def P(p):
            return (p[0] * k, Hpx - p[1] * k)

        def colore(ci):
            return tuple(aci2rgb(ci)) if 0 < ci < 256 and ci != 7 else (0, 0, 0)

        def tratteggia(pts, pattern, c, w):
            # Il tipo di linea ha un tratto visibile a entrambe le estremità.
            lunghezze = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
            totale = sum(lunghezze)
            periodo = sum(map(abs, pattern))
            cicli = int(totale / periodo)
            if not cicli:
                dr.line([P(p) for p in pts], fill=c, width=w)
                return
            testata = (pattern[0] + totale - cicli * periodo) / 2
            tratti = [testata, *pattern[1:], *(pattern * (cicli - 1)), testata]
            i, residuo = 0, tratti[0]
            for a, b, d in zip(pts, pts[1:], lunghezze):
                if d < 1e-9:
                    continue
                ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
                inizio = 0.0
                while inizio < d - 1e-9:
                    passo = min(d - inizio, residuo)
                    fine = inizio + passo
                    if tratti[i] > 0:
                        dr.line([P((a[0] + u * ux, a[1] + u * uy)) for u in (inizio, fine)], fill=c, width=w)
                    inizio = fine
                    residuo -= passo
                    if residuo < 1e-9 and i < len(tratti) - 1:
                        i += 1
                        residuo = abs(tratti[i])
                    elif residuo < 1e-9:
                        break

        for seg, col, layer in f.segmenti:
            w = max(1, round(LAYER[layer][1] * k / 100))
            palette = {int(ci): colore(int(ci)) for ci in np.unique(col)}
            for (x0, y0, x1, y1), ci in zip(seg.tolist(), col.tolist()):
                dr.line([P((x0, y0)), P((x1, y1))], fill=palette[ci], width=w)
        for e in f.ent:
            c = colore(e.get("colore", 256))
            lt, spessore = LAYER[e["layer"]]
            w = max(1, round(spessore * k / 100))
            pattern = TIPI_LINEA.get(lt)
            if e["t"] == "P":
                pts = list(e["pts"])
                if e["chiuso"]:
                    pts.append(pts[0])
                if pattern:
                    for a, b in zip(pts, pts[1:]):
                        tratteggia([a, b], pattern, c, w)
                else:
                    dr.line([P(p) for p in pts], fill=c, width=w)
            elif e["t"] in ("C", "A"):
                cx, cy = e["c"]
                r = e["r"]
                if pattern:
                    a0, a1 = e.get("a0", 0), e.get("a1", 360)
                    angoli = np.radians(np.linspace(a0, a1, max(2, math.ceil((a1 - a0) / 3) + 1)))
                    tratteggia([(cx + r * math.cos(a), cy + r * math.sin(a)) for a in angoli], pattern, c, w)
                else:
                    dr.arc([P((cx - r, cy + r)), P((cx + r, cy - r))],
                           -e.get("a1", 360), -e.get("a0", 0), fill=c, width=w)
            elif e["t"] == "T":
                grassetto = e["grassetto"]
                hp = max(1, round(e["h"] * k * 1000 / _altezza_maiuscole(grassetto)))
                ft = _carattere(grassetto, hp)
                x, y = P(e["p"])
                s = e["s"]
                al = {"sx": "ls", "centro": "ms", "dx": "rs"}[e["al"]]
                if not e["rot"] and e["fattore"] == 1:
                    dr.text((x, y), s, fill=c, font=ft, anchor=al)
                    continue
                sx, cima, dx, base = ft.getbbox(s, anchor=al)
                maschera = Image.new("L", (dx - sx + 4, base - cima + 4))
                ImageDraw.Draw(maschera).text((2 - sx, 2 - cima), s, font=ft, fill=255, anchor=al)
                fx = e["fattore"]
                ox = (sx + dx) * fx / 2
                oy = (cima + base) / 2
                if fx != 1:
                    maschera = maschera.resize((max(1, round(maschera.width * fx)), maschera.height), Image.Resampling.LANCZOS)
                if e["rot"]:
                    maschera = maschera.rotate(e["rot"], resample=Image.Resampling.BICUBIC, expand=True)
                    a = math.radians(e["rot"])
                    ox, oy = ox * math.cos(a) + oy * math.sin(a), oy * math.cos(a) - ox * math.sin(a)
                im.paste(c, (round(x + ox - maschera.width / 2), round(y + oy - maschera.height / 2)), maschera)
        dpi = 25.4 * larghezza_px / f.W
        im.resize((larghezza_px, altezza_px), Image.Resampling.LANCZOS).save(path, dpi=(dpi, dpi))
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
