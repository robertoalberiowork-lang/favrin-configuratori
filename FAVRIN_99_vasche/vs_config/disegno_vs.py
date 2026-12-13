# -*- coding: utf-8 -*-
"""Tavola schematica A3 delle vasche a coclea, in DXF R2018 e PNG."""
from datetime import date


SCALE = (20, 25, 30, 40, 50, 60, 75, 100)
A3 = (420, 297)
CORNICE = (20, 10, 410, 287)
STILE_QUOTE = "FAVRIN"
TITOLI = "FAVRIN_TITOLI"
TERRA = 200


def _imposta_dxf(doc, s):
    doc.header["$INSUNITS"] = 4
    doc.header["$LWDISPLAY"] = 1
    doc.header["$LTSCALE"] = s
    doc.styles.get("Standard").dxf.font = "arial.ttf"
    doc.styles.new(TITOLI, dxfattribs={"font": "arialbd.ttf"})

    # Pattern e parametri del dimstyle espressi in mm di carta.
    doc.linetypes.add("CENTER", pattern=[13, 8, -2, 1, -2], description="Asse")
    doc.linetypes.add("DASHED", pattern=[5, 3, -2], description="Nascosta")
    # colori dei layer come prima (ufficio tecnico, penne di stampa): ripristinati da Claude il 13/12
    for nome, lt, spessore, colore in (
        ("1QUOTE", "Continuous", 18, 1),
        ("2ASSI", "CENTER", 18, 4),
        ("3TESTO", "Continuous", 25, 7),
        ("4NASCOSTA", "DASHED", 18, 8),
        ("5SEZIONE", "Continuous", 50, 3),
        ("6CORNICE", "Continuous", 70, 5),
        ("CARTIGLIO", "Continuous", 50, 5),
        ("DISTINTA", "Continuous", 25, 7),
        ("MACCHINA", "Continuous", 50, 7),
        ("DETTAGLI", "Continuous", 35, 2),
        ("RICHIAMI", "Continuous", 18, 1),
        ("CARTIGLIO_GRIGLIA", "Continuous", 35, 5),
        ("TABELLA_BORDI", "Continuous", 35, 7),
        ("TABELLA_GRIGLIA", "Continuous", 13, 8),
    ):
        doc.layers.add(nome, color=colore, linetype=lt, lineweight=spessore)

    parametri = {
        "dimscale": s,
        "dimtxt": 2.8,
        "dimasz": 2.2,  # freccia chiusa piena, standard AutoCAD
        "dimexo": 1.15,
        "dimexe": 1.4,
        "dimgap": 0.85,
        "dimtad": 1,
        "dimdec": 1,
        "dimzin": 8,
        "dimdsep": 44,
        "dimlfac": 1,
        "dimlunit": 2,
    }
    doc.dimstyles.new(STILE_QUOTE, dxfattribs=parametri)
    doc.header["$DIMSTYLE"] = STILE_QUOTE
    for nome, valore in parametri.items():
        variabile = "$" + nome.upper()
        if variabile in doc.header:
            doc.header[variabile] = valore
    if "$MSLTSCALE" in doc.header:
        doc.header["$MSLTSCALE"] = 0
    doc.set_modelspace_vport(height=A3[1] * s, center=(A3[0] * s / 2, A3[1] * s / 2))


def _ingombri_viste(L, W, lt, mot, s):
    # Distanze dalla spalla sinistra di ciascuna vista, in mm modello,
    # comprendendo la quotatura e lo spazio per il testo verticale.
    sx = mot + 330 + 12 * s
    dx = L + lt + 400 + 10 * s
    sez = max(400, 60 + 12 * s)
    return sx, dx, sez, W + sez


def _disegna_viste(msp, p, v, carpe, s, ht, lt, mot):
    from ezdxf.enums import TextEntityAlignment

    L, W, HS, HO, D, NCO = (v[k] for k in ("L", "W", "HS", "HO", "D", "NCO"))
    sx, dx, ss, sd = _ingombri_viste(L, W, lt, mot, s)
    sinistra, _, destra, _ = CORNICE
    spazio = (destra - sinistra - 8) * s - (sx + dx + ss + sd)
    margine = max(0, (spazio - 12 * s) / 3)
    x0 = (sinistra + 4) * s + margine + sx
    xs = x0 + dx + 12 * s + margine + ss
    y0 = TERRA * s
    ys = y0 + ht
    rc = D / 2.0 + 25
    yc = ys + rc
    xt = x0 + L + lt
    alto = ys + HO
    guardia = v["PROT"] in ("cancello", "ribaltamento")
    alto_sagoma = alto + (150 if guardia else 0)

    def qlin(p1, p2, base, angle=0, txt="<>"):
        dim = msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, text=txt,
                                 dimstyle=STILE_QUOTE, dxfattribs={"layer": "1QUOTE"})
        dim.render()

    def pl(pts, layer="MACCHINA", close=False):
        msp.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer})

    def linea(p1, p2, layer):
        msp.add_line(p1, p2, dxfattribs={"layer": layer})

    def testo(t, x, y, h=2.3, align=TextEntityAlignment.CENTER, stile="Standard"):
        etichetta = msp.add_text(t, height=h * s, dxfattribs={"layer": "3TESTO", "style": stile})
        etichetta.set_placement((x, y), align=align)

    # Vista laterale dal lato scarico.
    pl([(x0, ys), (x0 + L, ys), (x0 + L, alto), (x0, alto)], close=True)
    linea((x0, ys + HS), (x0 + L, ys + HS), "4NASCOSTA")
    if v["SCARICO"] == "lato" and p.get("sponda_idr"):
        lsp = min(L, v["LSP"] or L)
        a = x0 + (L - lsp) / 2
        b = a + lsp
        ysp = ys + HS + 120
        pl([(a, ys + HS), (b, ys + HS), (b, ysp), (a, ysp)], "5SEZIONE", close=True)
        if ysp + 5 * s < alto or ysp > alto_sagoma:
            ynota = ysp + 1.6 * s
        else:
            ynota = ys + HS - 4.1 * s
        testo("sponda idraulica L=%d" % lsp, x0 + L * 0.71, ynota)
        alto_sagoma = max(alto_sagoma, ysp, ynota + 2.3 * s)

    linea((x0 - mot - 200, yc), (xt + 300, yc), "2ASSI")
    nt = carpe["n_telai"]
    for k in range(nt):
        xk = x0 + 100 + k * (L - 200) / max(1, nt - 1)
        pl([(xk - 25, y0), (xk + 25, y0), (xk + 25, ys), (xk - 25, ys)], close=True)
    linea((x0, y0 + 120), (x0 + L, y0 + 120), "DETTAGLI")
    pl([(x0 - mot, yc - 280), (x0 - 80, yc - 280), (x0 - 80, yc + 280),
        (x0 - mot, yc + 280)], close=True)
    msp.add_circle((x0 - mot - 150, yc), 180, dxfattribs={"layer": "MACCHINA"})
    testo("%s%g kW" % ("2 x " if v["NMOT"] >= 2 else "", v["KW"]),
          x0 - 2 * s, yc + max(280, rc) + 2 * s, align=TextEntityAlignment.RIGHT)

    if lt:
        pl([(x0 + L, yc - rc), (xt, yc - rc), (xt, yc + rc), (x0 + L, yc + rc)], close=True)
        pl([(xt, yc - rc - 60), (xt + 40, yc - rc - 60),
            (xt + 40, yc + rc + 60), (xt, yc + rc + 60)], "5SEZIONE", close=True)
        chiusino = {"pompa": "idraulico", "centralina": "idraulico", "manuale": "manuale"}
        nx = xt - 2 * s
        testo("chiusino %s" % chiusino.get(v["CH"], ""), nx, y0 - 6 * s,
              align=TextEntityAlignment.RIGHT)
        pl([(xt + 40, yc - rc - 60), (xt + 40, y0 - 5 * s),
            (nx + s, y0 - 5 * s)], "RICHIAMI")
    if v["AP"]:
        yap = yc + rc + 650
        linea((x0, yap), (x0 + L, yap), "4NASCOSTA")
        # Sposta la nota sotto l'antiponte se il bordo o la protezione sono vicini.
        ostacoli = (ys + HS, alto, alto + 150) if guardia else (ys + HS, alto)
        spazio_sopra = all(not 0 < y - yap < 5 * s for y in ostacoli)
        testo("coclea antiponte o300", x0 + 0.32 * L, yap + (1.6 if spazio_sopra else -4.1) * s)
        alto_sagoma = max(alto_sagoma, yap + 4 * s)
    if guardia:
        linea((x0, alto + 150), (x0 + L, alto + 150), "4NASCOSTA")
        testo("protezione %s" % ("a cancello" if v["PROT"] == "cancello" else "a ribaltamento"),
              x0 + L * 0.25, alto + 150 + 1.6 * s)

    linea((x0 - mot - 300, y0), (xt + 400, y0), "2ASSI")
    bordo = alto + (150 if guardia else 0)
    alto_quota = max(bordo + 8 * s, alto_sagoma + 4 * s)
    qlin((x0, bordo), (x0 + L, bordo), (x0, alto_quota), txt="L utile <>")
    qlin((xt + 400, y0), (x0 + L, alto), (xt + 400 + 6 * s, y0), angle=90)
    xhs = x0 - mot - 330
    qlin((xhs, ys), (xhs, ys + HS), (xhs - 6 * s, ys), angle=90)
    centro = (x0 - mot - 330 + xt + (40 if lt else 0)) / 2
    testo("VISTA LATERALE (lato scarico)", centro, y0 - 8 * s, 2.8, stile=TITOLI)

    # Sezione trasversale, sulla stessa linea di terra.
    fondo = D + 50.0 if NCO == 1 else 2 * D + 200.0
    xa = xs + (W - fondo) / 2.0
    xb = xa + fondo
    cx = [xs + W / 2.0] if NCO == 1 else [xa + rc, xb - rc]
    pl([(xs, alto), (xa, ys + rc)], "5SEZIONE")
    pl([(xb, ys + rc), (xs + W, ys + HS)], "5SEZIONE")
    for c in cx:
        msp.add_arc((c, ys + rc), rc, 180, 360, dxfattribs={"layer": "5SEZIONE"})
        msp.add_circle((c, ys + rc), D / 2.0, dxfattribs={"layer": "MACCHINA"})
        msp.add_circle((c, ys + rc), {300: 45, 400: 57, 500: 84}.get(D, 57),
                       dxfattribs={"layer": "DETTAGLI"})
        linea((c, ys - 150), (c, alto + 200), "2ASSI")
    if NCO >= 2:
        pl([(cx[0] + rc, ys + rc), (cx[0] + rc, ys + rc + 150),
            (cx[1] - rc, ys + rc + 150), (cx[1] - rc, ys + rc)], "5SEZIONE")
    if v["AP"]:
        msp.add_circle((xs + W * 0.30, ys + rc + 650), 150, dxfattribs={"layer": "MACCHINA"})

    pl([(xs - 60, y0), (xs - 60, alto), (xs - 10, alto), (xs - 10, y0)], close=True)
    pl([(xs + W + 10, y0), (xs + W + 10, ys + HS),
        (xs + W + 60, ys + HS), (xs + W + 60, y0)], close=True)
    linea((xs - 60, ys - 50), (xs + W + 60, ys - 50), "DETTAGLI")
    linea((xs - 400, y0), (xs + W + 400, y0), "2ASSI")

    yw = max(alto, ys + HS) + 7 * s
    qlin((xs, alto), (xs + W, ys + HS), (xs, yw), txt="W <>")
    qlin((xs - 60, ys), (xs - 60, alto), (xs - 60 - 7 * s, ys), angle=90)
    qlin((xs + W + 60, ys), (xs + W + 60, ys + HS), (xs + W + 60 + 7 * s, ys), angle=90)
    testo("SEZIONE  coclea%s o%d" % (" x2" if NCO >= 2 else "", D), xs + W / 2, y0 - 8 * s,
          2.8, stile=TITOLI)
    spalla = max(0, (44 * s - W) / 2)
    testo("lato opposto", xs - spalla, yw + 6 * s, align=TextEntityAlignment.LEFT)
    testo("lato scarico", xs + W + spalla, yw + 6 * s, align=TextEntityAlignment.RIGHT)


def _disegna_foglio(doc, msp, p, v, righe, carpe, codice, s):
    from ezdxf.enums import TextEntityAlignment
    from ezdxf.fonts import fonts

    # La gabbia è definita in mm carta. Solo i punti inseriti in modelspace
    # vengono moltiplicati per il denominatore della scala.
    normale = fonts.make_font("arial.ttf", cap_height=1.0)
    grassetto = fonts.make_font("arialbd.ttf", cap_height=1.0)

    def larghezza(t, h, spazio, stile):
        font = grassetto if stile == TITOLI else normale
        misura = font.text_width(t) * h
        return min(1.0, spazio / (misura * 1.03)) if misura else 1.0

    def linea(x1, y1, x2, y2, layer):
        msp.add_line((x1 * s, y1 * s), (x2 * s, y2 * s), dxfattribs={"layer": layer})

    def riquadro(x1, y1, x2, y2, layer):
        msp.add_lwpolyline([(x1 * s, y1 * s), (x2 * s, y1 * s),
                            (x2 * s, y2 * s), (x1 * s, y2 * s)],
                           close=True, dxfattribs={"layer": layer})

    def testo(t, x, y, h, layer, spazio=None, stile="Standard", centro=False):
        width = larghezza(t, h, spazio, stile) if spazio is not None else 1.0
        align = TextEntityAlignment.CENTER if centro else TextEntityAlignment.LEFT
        etichetta = msp.add_text(t, height=h * s,
                               dxfattribs={"layer": layer, "style": stile, "width": width})
        etichetta.set_placement((x * s, y * s), align=align)

    riquadro(*CORNICE, "6CORNICE")

    # Dati e cartiglio condividono la fascia inferiore.
    dati = (
        ("MATERIALE", ("Lamiera AISI304 sp. %s mm, tubi 50x50 e 100x50" %
                      ("%.1f" % v["SPL"]).replace(".", ","),)),
        ("CARPENTERIA", ("Carpenteria stimata %d kg (fiancate %d, testate %d, telai %d, tunnel %d)" %
                        (carpe["kg_totale"], carpe["kg_fiancate"], carpe["kg_teste"],
                         carpe["kg_telaio_50x50"] + carpe["kg_telaio_100x50"], carpe["kg_tunnel"]),)),
        ("TELAI", ("Telai %d, sviluppo fiancate %d mm" % (carpe["n_telai"], carpe["sv_fiancate"]),)),
        ("NOTA", ("Disegno schematico generato dal configuratore FAVRIN_99:",
                  "misure di ingombro, non costruttivo")),
    )
    riquadro(24, 14, 206, 64, "TABELLA_BORDI")
    testo("DATI PRINCIPALI", 27, 59, 2.7, "3TESTO", stile=TITOLI)
    linea(24, 56, 206, 56, "TABELLA_BORDI")
    linea(51, 14, 51, 56, "TABELLA_GRIGLIA")
    for i, (voce, valori) in enumerate(dati):
        y = 56 - 10.5 * i
        if i:
            linea(24, y, 206, y, "TABELLA_GRIGLIA")
        testo(voce, 27, y - 6, 2, "3TESTO", stile=TITOLI)
        for j, valore in enumerate(valori):
            testo(valore, 54, y - (4.4 if len(valori) > 1 else 6) - 3.4 * j,
                  2.05, "3TESTO", spazio=149)

    blk = doc.blocks.new("CARTIGLIO_VS_CFG")
    bw, bh, divisione = 196, 50, 136
    # Il bordo sul layer 0 eredita il layer dell'inserimento.
    blk.add_lwpolyline([(0, 0), (bw, 0), (bw, bh), (0, bh)], close=True)
    griglia = {"layer": "CARTIGLIO_GRIGLIA"}
    etichetta = {"layer": "3TESTO"}
    for y in (10, 20, 30, 40):
        blk.add_line((0, y), (bw, y), dxfattribs=griglia)
    blk.add_line((divisione, 0), (divisione, 40), dxfattribs=griglia)
    blk.add_text("FAVRIN S.r.l. - Bigolino di Valdobbiadene (TV)", height=3.0,
                 dxfattribs={**etichetta, "style": TITOLI}).set_placement((3, 43.9))
    blk.add_text("A3  |  mm", height=2.6, dxfattribs={**etichetta, "style": TITOLI}
                 ).set_placement((bw - 3, 44), align=TextEntityAlignment.RIGHT)

    campi = (
        ("DENOMINAZIONE", ("VASCA A COCLEA" if v["NCO"] == 1 else "VASCA A DUE COCLEE")
         + " %s L=%d" % (p["serie"], v["L"]), 0, 30, 3.2),
        ("SCALA", "1:%d" % s, divisione, 30, 3.0),
        ("CODICE", codice, 0, 20, 2.8),
        ("REVISIONE", "0", divisione, 20, 2.6),
        ("OFFERTA", str(p.get("offerta") or ""), 0, 10, 2.6),
        ("COMMESSA", "", divisione, 10, 2.6),
        ("DATA", date.today().strftime("%d/%m/%Y"), 0, 0, 2.6),
        ("DISEGNO", "configuratore FAVRIN_99", divisione, 0, 2.6),
    )
    for tag, valore, x, y, h in campi:
        spazio = (divisione if x == 0 else bw - divisione) - 6
        stile = TITOLI if tag in ("DENOMINAZIONE", "CODICE") else "Standard"
        blk.add_attdef(tag, (x + 3, y + 1.65), dxfattribs={
            **etichetta, "height": h, "style": stile, "width": larghezza(valore, h, spazio, stile),
        })
        blk.add_text(tag.capitalize() + ":", height=1.8,
                     dxfattribs=etichetta).set_placement((x + 3, y + 6.7))
    ins = msp.add_blockref("CARTIGLIO_VS_CFG", (210 * s, 14 * s),
                           dxfattribs={"layer": "CARTIGLIO", "xscale": s, "yscale": s, "zscale": s})
    ins.add_auto_attribs({tag: valore for tag, valore, _, _, _ in campi})

    # Tre pannelli consentono fino a 96 righe con caratteri da 1,8 mm.
    testa, passo = 174.6, 3.2
    per_pannello = min(32, (len(righe) + 2) // 3)
    testo("DISTINTA COMMERCIALI %s" % codice, 24, 180, 2.7, "DISTINTA", spazio=280, stile=TITOLI)
    residue = len(righe) - 3 * per_pannello
    # oltre 96 righe la nota va sotto "(generata dalle regole...)", sopra la tabella (Claude, 13/12: prima finiva sopra il titolo)
    testo("(generata dalle regole, da verificare)", 311, 182.3 if residue > 0 else 180, 2, "DISTINTA", spazio=95)
    if residue > 0:
        testo("... altre %d righe nella distinta del configuratore" % residue, 311, 178.4, 1.8, "DISTINTA", spazio=95)
    for indice in range(3):
        righe_pannello = righe[indice * per_pannello:(indice + 1) * per_pannello]
        if not righe_pannello and indice:
            break
        x = 24 + indice * 128
        griglia_y = testa - 5.2
        fondo = griglia_y - len(righe_pannello) * passo
        bordi = (0, 9, 36, 112, 124)
        riquadro(x, fondo, x + bordi[-1], testa, "TABELLA_BORDI")
        if righe_pannello:
            linea(x, griglia_y, x + bordi[-1], griglia_y, "TABELLA_BORDI")
        for bordo in bordi[1:-1]:
            linea(x + bordo, fondo, x + bordo, testa, "TABELLA_GRIGLIA")
        for col, nome in enumerate(("POS", "CODICE", "DESCRIZIONE", "Q.TÀ")):
            testo(nome, x + bordi[col] + 1.5, testa - 3.5, 1.9, "DISTINTA", stile=TITOLI)

        for j, r in enumerate(righe_pannello):
            y = griglia_y - j * passo
            if j:
                linea(x, y, x + bordi[-1], y, "TABELLA_GRIGLIA")
            qv = r["qta"]
            qs = "%g" % qv if isinstance(qv, (int, float)) else "?"
            celle = ("%d" % r["pos"], r["codice"] or "(da trovare)", str(r["descrizione"] or ""), qs)
            for col, t in enumerate(celle):
                a, b = bordi[col:col + 2]
                centro = col in (0, 3)
                testo(t, x + ((a + b) / 2 if centro else a + 1.5), y - 2.45,
                      1.8, "DISTINTA", spazio=b - a - 3, centro=centro)




def disegna(p, v, righe, carpe, codice, out_dxf):
    import ezdxf

    L, W, HO, HS = (v[k] for k in ("L", "W", "HO", "HS"))
    ht = 650.0
    lt = 600.0 if v["CH"] != "nessuno" else 0.0
    mot = 900.0
    # Conserva il criterio originario e aumenta il denominatore se cornice,
    # quote e note richiedono più spazio nella fascia delle viste.
    larg = mot + L + lt + 1200 + W + 1800
    alt = ht + HO + 1400
    s = next((x for x in SCALE
              if larg <= 0.74 * A3[0] * x and alt <= 0.50 * A3[1] * x
              and sum(_ingombri_viste(L, W, lt, mot, x)) <= (CORNICE[2] - CORNICE[0] - 20) * x
              and ht + max(HO, HS) <= (CORNICE[3] - TERRA - 17) * x), SCALE[-1])

    doc = ezdxf.new("R2018")
    _imposta_dxf(doc, s)
    msp = doc.modelspace()
    _disegna_viste(msp, p, v, carpe, s, ht, lt, mot)
    _disegna_foglio(doc, msp, p, v, righe, carpe, codice, s)
    doc.saveas(out_dxf)
    return {"scala": s}


def anteprima(dxf, png):
    import ezdxf
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    doc = ezdxf.readfile(dxf)
    msp = doc.modelspace()
    fig = Figure(figsize=(A3[0] / 25.4, A3[1] / 25.4), dpi=200, facecolor="white")
    FigureCanvasAgg(fig)
    ax = fig.add_axes([0, 0, 1, 1])
    backend = MatplotlibBackend(ax)
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK,
                        lineweight_scaling=1.0, min_dash_length=0.1)
    Frontend(RenderContext(doc), backend, config=cfg).draw_layout(msp, finalize=False)
    if STILE_QUOTE in doc.dimstyles:
        s = doc.dimstyles.get(STILE_QUOTE).dxf.dimscale
        ax.set_xlim(0, A3[0] * s)
        ax.set_ylim(0, A3[1] * s)
        ax.set_aspect("equal", adjustable="box")
    else:
        backend.finalize()
    ax.set_axis_off()
    fig.savefig(png)
