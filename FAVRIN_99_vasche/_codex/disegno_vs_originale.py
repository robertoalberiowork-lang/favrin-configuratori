# -*- coding: utf-8 -*-
"""Disegno schematico della vasca VS e VSS: vista laterale, sezione, quote principali, cartiglio Favrin, distinta.
DXF R2018 con i layer dell'ufficio tecnico (come il prototipo NU di FAVRIN_90) e anteprima PNG."""
import math
from datetime import date

SCALE = (20, 25, 30, 40, 50, 60, 75)


def disegna(p, v, righe, carpe, codice, out_dxf):
    import ezdxf
    doc = ezdxf.new("R2018", setup=True)
    doc.header["$INSUNITS"] = 4
    for nome, col, lt in (("1QUOTE", 1, "CONTINUOUS"), ("2ASSI", 4, "CENTER"), ("3TESTO", 7, "CONTINUOUS"),
                          ("4NASCOSTA", 8, "DASHED"), ("5SEZIONE", 3, "CONTINUOUS"), ("6CORNICE", 5, "CONTINUOUS"),
                          ("CARTIGLIO", 5, "CONTINUOUS"), ("DISTINTA", 7, "CONTINUOUS"), ("MACCHINA", 7, "CONTINUOUS")):
        if nome not in doc.layers:
            doc.layers.add(nome, color=col, linetype=lt if lt in doc.linetypes else "CONTINUOUS")
    msp = doc.modelspace()
    L, W, HS, HO, D, NCO = v["L"], v["W"], v["HS"], v["HO"], v["D"], v["NCO"]
    ht = 650.0                      # altezza della canala da terra (telaio)
    lt = 600.0 if v["CH"] != "nessuno" else 0.0
    mot = 900.0                     # ingombro del motoriduttore in testa
    larg = mot + L + lt + 1200 + W + 1800
    alt = ht + HO + 1400
    s = next((x for x in SCALE if larg <= 0.74 * 420 * x and alt <= 0.50 * 297 * x), SCALE[-1])
    Wf, Hf = 420.0 * s, 297.0 * s
    th = 2.5 * s
    q = {"layer": "1QUOTE"}
    ov = {"dimtxt": th, "dimasz": th, "dimexe": th / 2, "dimexo": th / 2, "dimgap": th / 3}

    def qlin(p1, p2, base, angle=0, txt="<>"):
        d = msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, text=txt, dxfattribs=q, override=ov)
        d.render()

    def pl(pts, layer="MACCHINA", close=False):
        msp.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer})

    def testo(t, x, y, h=None, layer="3TESTO"):
        msp.add_text(t, height=h or th, dxfattribs={"layer": layer}).set_placement((x, y))

    # ---------------- vista laterale (dal lato scarico)
    x0 = 0.04 * Wf + mot
    y0 = 0.40 * Hf
    rc = D / 2.0 + 25                                   # raggio della canala
    yc = y0 + ht + rc                                   # asse coclea
    pl([(x0, y0 + ht), (x0 + L, y0 + ht), (x0 + L, y0 + ht + HO), (x0, y0 + ht + HO)], close=True)
    pl([(x0, y0 + ht + HS), (x0 + L, y0 + ht + HS)], "4NASCOSTA")       # bordo lato scarico (piu' basso)
    if v["SCARICO"] == "lato" and p.get("sponda_idr"):
        lsp = min(L, v["LSP"] or L)
        pl([(x0 + (L - lsp) / 2, y0 + ht + HS), (x0 + (L + lsp) / 2, y0 + ht + HS), (x0 + (L + lsp) / 2, y0 + ht + HS + 120),
            (x0 + (L - lsp) / 2, y0 + ht + HS + 120)], "5SEZIONE", close=True)
        testo("sponda idraulica L=%d" % lsp, x0 + L / 2 - 6 * th, y0 + ht + HS + 200, th * 0.8)
    msp.add_line((x0 - mot - 200, yc), (x0 + L + lt + 300, yc), dxfattribs={"layer": "2ASSI"})
    # telai e piedi
    nt = carpe["n_telai"]
    for k in range(nt):
        xk = x0 + 100 + k * (L - 200) / max(1, nt - 1)
        pl([(xk - 25, y0), (xk + 25, y0), (xk + 25, y0 + ht), (xk - 25, y0 + ht)], close=True)
    pl([(x0, y0 + 120), (x0 + L, y0 + 120)])
    # motoriduttore in testa
    pl([(x0 - mot, yc - 280), (x0 - 80, yc - 280), (x0 - 80, yc + 280), (x0 - mot, yc + 280)], close=True)
    msp.add_circle((x0 - mot - 150, yc), 180, dxfattribs={"layer": "MACCHINA"})
    testo("%s%g kW" % ("2 x " if v["NMOT"] >= 2 else "", v["KW"]), x0 - mot, yc + 360, th * 0.8)
    # tunnel di scarico e chiusino
    if lt:
        pl([(x0 + L, yc - rc), (x0 + L + lt, yc - rc), (x0 + L + lt, yc + rc), (x0 + L, yc + rc)], close=True)
        pl([(x0 + L + lt, yc - rc - 60), (x0 + L + lt + 40, yc - rc - 60), (x0 + L + lt + 40, yc + rc + 60), (x0 + L + lt, yc + rc + 60)],
           "5SEZIONE", close=True)
        testo("chiusino %s" % {"pompa": "idraulico", "centralina": "idraulico", "manuale": "manuale"}.get(v["CH"], ""),
              x0 + L - 100, yc - rc - 3 * th, th * 0.8)
    if v["AP"]:
        msp.add_line((x0, yc + rc + 650), (x0 + L, yc + rc + 650), dxfattribs={"layer": "4NASCOSTA"})
        testo("coclea antiponte o300", x0 + 0.3 * L, yc + rc + 700, th * 0.8)
    # protezione
    if v["PROT"] in ("cancello", "ribaltamento"):
        pl([(x0, y0 + ht + HO + 150), (x0 + L, y0 + ht + HO + 150)], "4NASCOSTA")
        testo("protezione %s" % ("a cancello" if v["PROT"] == "cancello" else "a ribaltamento"), x0 + 100, y0 + ht + HO + 250, th * 0.8)
    msp.add_line((x0 - mot - 300, y0), (x0 + L + lt + 400, y0), dxfattribs={"layer": "2ASSI"})
    qlin((x0, y0 + ht + HO), (x0 + L, y0 + ht + HO), (x0, y0 + ht + HO + 700), txt="L utile %d" % L)
    qlin((x0 + L + lt + 200, y0), (x0 + L + lt + 200, y0 + ht + HO), (x0 + L + lt + 650, 0), angle=90, txt="%d" % (ht + HO))
    qlin((x0 - mot - 450, y0 + ht), (x0 - mot - 450, y0 + ht + HS), (x0 - mot - 650, 0), angle=90, txt="%d" % HS)
    testo("VISTA LATERALE (lato scarico)", x0, y0 - 3 * th)

    # ---------------- sezione trasversale
    xs = x0 + L + lt + 1500
    ys = y0 + ht
    fondo = D + 50.0 if NCO == 1 else 2 * D + 200.0     # larghezza della canala sul fondo
    xa = xs + (W - fondo) / 2.0
    xb = xa + fondo
    pts = [(xs, ys + HO), (xa, ys + rc)]
    if NCO == 1:
        cx = [xs + W / 2.0]
    else:
        cx = [xa + rc, xb - rc]
    pl(pts, "5SEZIONE")
    pl([(xb, ys + rc), (xs + W, ys + HS)], "5SEZIONE")
    for c in cx:
        msp.add_arc((c, ys + rc), rc, 180, 360, dxfattribs={"layer": "5SEZIONE"})
        msp.add_circle((c, ys + rc), D / 2.0, dxfattribs={"layer": "MACCHINA"})
        msp.add_circle((c, ys + rc), {300: 45, 400: 57, 500: 84}.get(D, 57), dxfattribs={"layer": "MACCHINA"})
        msp.add_line((c, ys - 150), (c, ys + HO + 200), dxfattribs={"layer": "2ASSI"})
    if NCO >= 2:
        pl([(cx[0] + rc, ys + rc), (cx[0] + rc, ys + rc + 150), (cx[1] - rc, ys + rc + 150), (cx[1] - rc, ys + rc)], "5SEZIONE")
    if v["AP"]:
        msp.add_circle((xs + W * 0.30, ys + rc + 650), 150, dxfattribs={"layer": "MACCHINA"})
    pl([(xs - 60, y0), (xs - 60, ys + HO), (xs - 10, ys + HO), (xs - 10, y0)], close=True)
    pl([(xs + W + 10, y0), (xs + W + 10, ys + HS), (xs + W + 60, ys + HS), (xs + W + 60, y0)], close=True)
    pl([(xs - 60, ys - 50), (xs + W + 60, ys - 50)])
    msp.add_line((xs - 400, y0), (xs + W + 400, y0), dxfattribs={"layer": "2ASSI"})
    qlin((xs, ys + HO), (xs + W, ys + HO), (xs, ys + HO + 500), txt="W %d" % W)
    qlin((xs - 250, ys), (xs - 250, ys + HO), (xs - 550, 0), angle=90, txt="%d" % HO)
    qlin((xs + W + 250, ys), (xs + W + 250, ys + HS), (xs + W + 550, 0), angle=90, txt="%d" % HS)
    testo("SEZIONE  coclea%s o%d" % (" x2" if NCO >= 2 else "", D), xs, y0 - 3 * th)
    testo("lato opposto", xs - 200, ys + HO + 900, th * 0.8)
    testo("lato scarico", xs + W - 900, ys + HO + 900, th * 0.8)

    # ---------------- dati principali
    tx, ty = 0.04 * Wf, 0.35 * Hf
    dati = ["Lamiera AISI304 sp. %s mm, tubi 50x50 e 100x50" % ("%.1f" % v["SPL"]).replace(".", ","),
            "Carpenteria stimata %d kg (fiancate %d, testate %d, telai %d, tunnel %d)" %
            (carpe["kg_totale"], carpe["kg_fiancate"], carpe["kg_teste"], carpe["kg_telaio_50x50"] + carpe["kg_telaio_100x50"], carpe["kg_tunnel"]),
            "Telai %d, sviluppo fiancate %d mm" % (carpe["n_telai"], carpe["sv_fiancate"]),
            "Disegno schematico generato dal configuratore FAVRIN_99: misure di ingombro, non costruttivo"]
    for t in dati:
        testo(t, tx, ty, th * 0.8)
        ty -= th * 1.4

    # ---------------- cornice e cartiglio
    pl([(0, 0), (Wf, 0), (Wf, Hf), (0, Hf)], "6CORNICE", close=True)
    blk = doc.blocks.new("CARTIGLIO_VS_CFG")
    bw, bh = 180, 40
    blk.add_lwpolyline([(0, 0), (bw, 0), (bw, bh), (0, bh)], close=True)
    for y in (10, 20, 30):
        blk.add_line((0, y), (bw, y))
    blk.add_line((110, 0), (110, bh))
    campi = [("DENOMINAZIONE", 2, 32), ("CODICE", 2, 22), ("REVISIONE", 112, 22), ("OFFERTA", 2, 12), ("COMMESSA", 112, 12),
             ("DATA", 2, 2), ("SCALA", 112, 32), ("DISEGNO", 112, 2)]
    for tag, x, y in campi:
        blk.add_attdef(tag, (x, y + 2), dxfattribs={"height": 3.0})
        blk.add_text(tag.capitalize() + ":", dxfattribs={"height": 1.6}).set_placement((x, y + 7.2))
    blk.add_text("FAVRIN S.r.l. - Bigolino di Valdobbiadene (TV)", dxfattribs={"height": 2.2}).set_placement((2, bh + 2))
    ins = msp.add_blockref("CARTIGLIO_VS_CFG", (Wf - bw * s - 5 * s, 5 * s), dxfattribs={"layer": "CARTIGLIO", "xscale": s, "yscale": s})
    ins.add_auto_attribs({"DENOMINAZIONE": ("VASCA A COCLEA" if NCO == 1 else "VASCA A DUE COCLEE") + " %s L=%d" % (p["serie"], L),
                          "CODICE": codice, "REVISIONE": "0", "OFFERTA": str(p.get("offerta") or ""), "COMMESSA": "",
                          "DATA": date.today().strftime("%d/%m/%Y"), "SCALA": "1:%d" % s, "DISEGNO": "configuratore FAVRIN_99"})

    # ---------------- distinta (in basso a sinistra, accanto al cartiglio)
    bx, by = 0.04 * Wf, 0.27 * Hf
    testo("DISTINTA COMMERCIALI %s  (generata dalle regole, da verificare)" % codice, bx, by, th * 0.8, "DISTINTA")
    by -= th * 1.5
    col2 = bx + 0.30 * Wf
    yy, xx = by, bx
    limite = 5 * s + th
    mostrate = 0
    for r in righe:
        qv = r["qta"]
        qs = ("%g" % qv) if isinstance(qv, (int, float)) else "?"
        for dx_, t in ((0, "%d" % r["pos"]), (5, r["codice"] or "(da trovare)"), (30, str(r["descrizione"] or "")[:44]), (118, qs)):
            testo(t, xx + dx_ * s, yy, th * 0.55, "DISTINTA")
        yy -= th * 0.85
        mostrate += 1
        if yy < limite:
            if xx == bx:
                xx, yy = col2, by
            else:
                break
    if mostrate < len(righe):
        testo("... altre %d righe nella distinta del configuratore" % (len(righe) - mostrate), xx, yy, th * 0.55, "DISTINTA")
    doc.saveas(out_dxf)
    return {"scala": s}


def anteprima(dxf, png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import ezdxf
    from ezdxf.addons.drawing import RenderContext, Frontend
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    doc = ezdxf.readfile(dxf)
    fig = plt.figure(figsize=(16, 11.3))
    ax = fig.add_axes([0, 0, 1, 1])
    ctx = RenderContext(doc)
    ctx.set_current_layout(doc.modelspace())
    try:
        from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
        cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK)
        Frontend(ctx, MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace(), finalize=True)
    except ImportError:
        Frontend(ctx, MatplotlibBackend(ax)).draw_layout(doc.modelspace(), finalize=True)
    fig.savefig(png, dpi=110, facecolor="white")
    plt.close(fig)
