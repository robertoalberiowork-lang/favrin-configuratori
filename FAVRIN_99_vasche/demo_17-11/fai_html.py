# -*- coding: utf-8 -*-
"""Pagina statica DEMO_VASCHE.html per la call del 17/11/2026: un file solo, immagini in base64, CSS inline, nessuno script.
Prezzi solo "a cieco" (offerte simili precedenti a quella vera, che quindi non compare) e campo cliente vuoto.
Calcolo: vs.configura com'e'. Disegni: i PNG gia' generati in questa cartella da fai_casi.py."""
import base64
import html
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
sys.path.insert(0, BASE)
sys.path.insert(0, QUI)
from vs_config import vs  # noqa: E402
import fai_casi as F  # noqa: E402

E = html.escape


def eu(x, dec=0):
    if x is None:
        return "-"
    s = ("{:,.%df}" % dec).format(x)
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(a, b):
    if not a or not b:
        return ""
    d = (a - b) / b * 100
    return ("+" if d > 0 else "") + ("%.1f" % d).replace(".", ",") + "%"


def img64(path):
    with open(path, "rb") as fh:
        return "data:image/png;base64," + base64.b64encode(fh.read()).decode("ascii")


# dati veri di Favrin per il confronto: (voce, valore configuratore, valore Favrin, fonte)
# i valori del configuratore si riempiono dal calcolo; qui solo quelli veri con la fonte
CASI = [
    {"id": "c1", "cartella": "1_VSS_S04_081_26", "offerta": "081_26", "anno": 2026, "num": 81, "extra": {"sezione": "S04"},
     "titolo": "VSS monococlea in griglia, sezione S04: offerta 081_26",
     "intro": "Offerta 081_26 del 7/2/2026 a TECNOPI S.R.L. Sezione 3000x2400/1600, uguale alla S04 della griglia. Nessun ordine trovato, quindi nessun consuntivo.",
     "veri": {"prezzo": (27800, "offerta 081-26.doc, riga 1"), "stampa": (5819.47, "stampa Onda 3523 vss_70.pdf")}},
    {"id": "c2", "cartella": "2_VSS_bicoclea_610_26", "offerta": "610_26", "anno": 2026, "num": 610, "extra": {},
     "titolo": "VSS bicoclea fuori griglia: offerta 610_26",
     "intro": "Offerta 610_26 del 26/10/2026 per Puleo. Bicoclea L=6000, 2800x2000/1200. Il costo vero di confronto è il conto a mano dell'offerta (pagina 3 di 610-26.pdf).",
     "veri": {"prezzo": (29000, "offerta 610-26.doc e conto a mano"),
              "foglio": {"commerciali": 6900, "carpenteria": 5100, "kg": 1700, "ore_dis": 20, "eur_dis": 1000, "ore_off": 160, "eur_off": 6600, "costo": 19600}}},
    {"id": "c3", "cartella": "2b_VSS_bicoclea_603_24_Drusian", "offerta": "603_24", "anno": 2024, "num": 603, "extra": {},
     "titolo": "Controprova sul consuntivo, bicoclea: offerta 603_24, commessa 8638",
     "intro": "Offerta 603_24 ad Az. Agr. Drusian Francesco: bicoclea L=8000, 2850x2250/1400, sponda idraulica, chiusino a centralina. "
              "Offerta a 51.000 più quadro 3.900 il 21/11/2024, poi 42.000 il 30/12/2024, venduta a 42.000. Consuntivo della commessa 8638 nello storico vasche.",
     "veri": {"prezzo": (42000, "offerta 603-24.doc del 30/12/2024 e venduto della commessa 8638"), "stampa": (12219.31, "stampa Onda 3523 VSS80.pdf"),
              "consuntivo": {"costo": 27352, "materiali": 14385 + 4463, "ore": 8505 / 41.5, "fonte": "storico vasche, commessa 8638"}}},
    {"id": "c4", "cartella": "3_VSB_L4000_132_25", "offerta": "132_25", "anno": 2025, "num": 132, "extra": {"serie": "VSB"},
     "titolo": "VSB di listino, L=4000: offerta 132_25 e commessa 9220",
     "intro": "VSB L=4000 con le misure del listino 2026 (2000x1650/900), variatore, chiusino a pompa, cancello e quadro, come nell'offerta 132_25 a Zambelli Enotech. "
              "La stessa vasca è stata costruita nel 2026 per Enoveneta (commessa 9220): da lì il consuntivo.",
     "veri": {"prezzo": (11900, "offerta 132_25-R1.doc a Zambelli Enotech"), "altre": [("623_25 DM Tecnologie", 11600), ("089_24 Enoveneta", 11800), ("339_24 Tecnopi", 12000)],
              "consuntivo": {"costo": 8050, "materiali": 5469 + 308, "ore": 2274 / 41.5, "venduto": 10200, "fonte": "storico vasche, commessa 9220"}}},
]

ETICHETTE = [("serie", "Serie"), ("L", "Lunghezza utile, mm"), ("W", "Larghezza max. base, mm"), ("H_opp", "Sponda lato opposto, mm"),
             ("H_sc", "Sponda lato scarico, mm"), ("scarico", "Scarico"), ("sp", "Lamiera, mm"), ("n_coclee", "Coclee"), ("d_coclea", "Diametro coclea, mm"),
             ("kw", "Motore coclea, kW"), ("n_motori", "Motoriduttori"), ("regolazione", "Regolazione velocità"), ("antiponte", "Coclea antiponte"),
             ("chiusino", "Chiusino"), ("sponda_idr", "Sponda idraulica"), ("protezione", "Protezione"), ("griglia", "Griglia di drenaggio"),
             ("quadro", "Quadro elettrico e CE"), ("antionda", "Bavero antionda")]


def fmt_par(k, v):
    if isinstance(v, bool):
        return "sì" if v else "no"
    if isinstance(v, float):
        return ("%g" % v).replace(".", ",")
    return str(v).replace("_", " ")


def calcola(c):
    r0, tp = F.ancora(c["offerta"])
    q = vs.parametri_da_testo(tp)
    q.update(c["extra"])
    q["cliente"] = ""
    q["_disegno"] = False
    q["_prima_di"] = (c["anno"], c["num"])
    return vs.configura(q)


def confronto(c, r):
    v = c["veri"]
    od = r["ore_dettaglio"]
    costo_sd = r["costo_totale"] - od["disegno"] * 50
    ps = r["prezzo_stimato"]
    T = ['<table class="cf"><tr><th>Voce</th><th class="n">Configuratore</th><th class="n">Favrin, dato vero</th><th class="n">Differenza</th><th>Fonte del dato vero</th></tr>']

    def add(voce, a, b, fonte, dec=0, diff=True):
        T.append("<tr><td>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td><td><small>%s</small></td></tr>" % (
            voce, eu(a, dec) if isinstance(a, (int, float)) else a, eu(b, dec) if isinstance(b, (int, float)) else b,
            pct(a, b) if diff and isinstance(a, (int, float)) and isinstance(b, (int, float)) else "", E(fonte)))
    if c["id"] == "c1":
        add("Prezzo da offerte simili", ps.get("valore"), v["prezzo"][0], v["prezzo"][1])
        add("Prezzo da costo x 1,41", ps.get("da_costo"), v["prezzo"][0], v["prezzo"][1])
        add("Commerciali (distinta Onda)", r["costo_acquisto"], v["stampa"][0], v["stampa"][1])
        add("Codici della stampa ritrovati, viteria esclusa", "93%", "57 codici", "FAVRIN_99, dati\\prova_distinta.csv", diff=False)
        add("Costo totale", r["costo_totale"], "nessun consuntivo", "nessun ordine trovato (FAVRIN_89)", diff=False)
    elif c["id"] == "c2":
        f = v["foglio"]
        add("Commerciali", r["costo_acquisto"], f["commerciali"], "conto a mano 610_26")
        add("Carpenteria, kg", r["carpenteria"]["kg_totale"], f["kg"], "conto a mano 610_26")
        add("Carpenteria, euro", r["costo_carpenteria"], f["carpenteria"], "conto a mano 610_26")
        add("Ore di disegno", od["disegno"], f["ore_dis"], "conto a mano 610_26", dec=0)
        add("Ore d'officina", od["officina"], f["ore_off"], "conto a mano 610_26", dec=0)
        add("Costo totale", r["costo_totale"], f["costo"], "conto a mano 610_26")
        add("Prezzo da offerte simili", ps.get("valore"), v["prezzo"][0], v["prezzo"][1])
        add("Prezzo da costo x 1,41", ps.get("da_costo"), v["prezzo"][0], v["prezzo"][1])
    elif c["id"] == "c3":
        k = v["consuntivo"]
        add("Materiali (commerciali + carpenteria)", r["costo_acquisto"] + r["costo_carpenteria"], k["materiali"], k["fonte"] + ": movimenti + servizi")
        add("Ore d'officina", od["officina"], k["ore"], k["fonte"] + ": rapportini / 41,5 euro")
        add("Costo senza ore di disegno", costo_sd, k["costo"], k["fonte"])
        add("Prezzo da offerte simili", ps.get("valore"), v["prezzo"][0], v["prezzo"][1])
        add("Prezzo da costo x 1,41", ps.get("da_costo"), v["prezzo"][0], v["prezzo"][1])
        add("Commerciali (distinta Onda)", r["costo_acquisto"], v["stampa"][0], v["stampa"][1] + "; la stampa comprende il quadro elettrico (3.270), assente nell'offerta da 42.000")
    elif c["id"] == "c4":
        k = v["consuntivo"]
        lis = r["listino"].get("totale")
        add("Prezzo di listino 2026 lordo", lis, v["prezzo"][0], v["prezzo"][1])
        add("Prezzo da offerte simili", ps.get("valore"), v["prezzo"][0], v["prezzo"][1])
        add("Prezzo da costo x 1,41", ps.get("da_costo"), v["prezzo"][0], v["prezzo"][1])
        for nome, p in v["altre"]:
            add("Altra offerta della stessa vasca", "", p, "offerta " + nome, diff=False)
        add("Materiali (commerciali + carpenteria)", r["costo_acquisto"] + r["costo_carpenteria"], k["materiali"], k["fonte"] + ": movimenti + servizi")
        add("Ore d'officina", od["officina"], k["ore"], k["fonte"] + ": rapportini / 41,5 euro")
        add("Costo senza ore di disegno", costo_sd, k["costo"], k["fonte"])
        add("Venduto", "", k["venduto"], k["fonte"], diff=False)
    T.append("</table>")
    return "\n".join(T)


def sezione(c):
    r = calcola(c)
    p = r["parametri"]
    png = [f for f in os.listdir(os.path.join(QUI, c["cartella"])) if f.endswith(".png")][0]
    o = ['<section id="%s"><h2>%s</h2><p>%s</p>' % (c["id"], E(c["titolo"]), E(c["intro"]))]
    g = r["griglia"]
    o.append('<div class="box"><div class="k">Costo<b>%s €</b></div><div class="k">Prezzo da offerte simili<b>%s €</b><small>solo offerte precedenti</small></div>'
             '<div class="k">Prezzo da costo x 1,41<b>%s €</b></div>%s<div class="k">Ore<b>%s</b><small>officina %s, disegno %s</small></div>'
             '<div class="k">Griglia<b>%s</b><small>%s</small></div></div>' % (
                 eu(r["costo_totale"]), eu(r["prezzo_stimato"].get("valore")), eu(r["prezzo_stimato"].get("da_costo")),
                 ('<div class="k">Listino 2026 lordo<b>%s €</b></div>' % eu(r["listino"]["totale"])) if r["listino"].get("totale") else "",
                 eu(r["ore_stimate"]), eu(r["ore_dettaglio"]["officina"]), eu(r["ore_dettaglio"]["disegno"]),
                 "in griglia" if g["in_griglia"] else "fuori griglia", E(str(g["sezione"] or "disegno nuovo"))))
    o.append("<h3>Configuratore contro offerta, stampa e consuntivo veri</h3>")
    o.append(confronto(c, r))
    o.append('<div class="due"><div><h3>Dati d\'ingresso</h3><table>')
    for k, et in ETICHETTE:
        o.append("<tr><td>%s</td><td>%s</td></tr>" % (E(et), E(fmt_par(k, p.get(k)))))
    o.append("</table></div><div><h3>Costo</h3><table>")
    cp = r["carpenteria"]
    o.append("<tr><td>Commerciali (distinta Onda)</td><td>%d righe</td><td class=n>%s</td></tr>" % (r["copertura"]["righe"], eu(r["costo_acquisto"])))
    o.append("<tr><td>Carpenteria inox</td><td>%s kg x %s €/kg (fiancate %s, testate %s, telai %s, tunnel %s%s)</td><td class=n>%s</td></tr>" % (
        eu(cp["kg_totale"]), eu(cp["euro_kg"], 2), eu(cp["kg_fiancate"]), eu(cp["kg_teste"]), eu(cp["kg_telaio_50x50"] + cp["kg_telaio_100x50"]),
        eu(cp["kg_tunnel"]), (", in più per la bicoclea %s" % eu(cp["kg_bicoclea"])) if cp.get("kg_bicoclea") else "", eu(r["costo_carpenteria"])))
    o.append("<tr><td>Lavoro</td><td>officina %s ore, disegno %s ore</td><td class=n>%s</td></tr>" % (
        eu(r["ore_dettaglio"]["officina"]), eu(r["ore_dettaglio"]["disegno"]), eu(r["costo_lavoro"])))
    o.append("<tr class=tot><td>Totale costo</td><td></td><td class=n>%s</td></tr></table>" % eu(r["costo_totale"]))
    if r["listino"]["righe"]:
        o.append("<h3>Voci del listino 2026</h3><table>")
        for x in r["listino"]["righe"]:
            o.append("<tr><td>%s</td><td class=n>%s</td><td class=n>%s</td></tr>" % (E(x["voce"][:90]), eu(x["qta"], 1), eu(x["importo"])))
        o.append("</table><small>%s</small>" % E("; ".join(r["listino"]["note"])))
    for a in r["avvisi"]:
        o.append('<p class="avv">%s</p>' % E(a))
    o.append("</div></div>")
    o.append('<h3>Disegno generato (DXF, qui l\'anteprima)</h3><img class="dis" src="%s" alt="disegno %s">' % (img64(os.path.join(QUI, c["cartella"], png)), E(r["codice_macchina"])))
    # distinta
    D = r["distinta"]

    def drow(d):
        return "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td><td class=\"s %s\">%s</td></tr>" % (
            d["pos"], E(str(d["gruppo"])), E(d["codice"] or ""), E(str(d["descrizione"])), "" if d["qta"] is None else eu(d["qta"], 2 if d["qta"] % 1 else 0),
            eu(d["prezzo"], 2), eu(d["importo"], 2), str(d["stato"]).replace(" ", "_"), E(str(d["stato"])))
    testa = "<tr><th>Pos</th><th>Gruppo</th><th>Codice</th><th>Descrizione</th><th class=n>Q.tà</th><th class=n>Prezzo</th><th class=n>Importo</th><th>Stato della regola</th></tr>"
    o.append("<h3>Distinta Onda generata: %d righe, %s €</h3><table class=dist>%s%s</table>" % (len(D), eu(r["costo_acquisto"]), testa, "".join(drow(d) for d in D[:12])))
    if len(D) > 12:
        o.append("<details><summary>Le altre %d righe</summary><table class=dist>%s%s</table></details>" % (len(D) - 12, testa, "".join(drow(d) for d in D[12:])))
    # offerte simili
    A = r["prezzo_stimato"].get("ancore", [])
    assert all(a["offerta"] != c["offerta"] for a in A), "l'offerta rifatta non deve stare tra le simili"
    if A:
        o.append("<details><summary>Le %d offerte simili usate per il prezzo (tutte precedenti a %s)</summary><table><tr><th>Offerta</th><th>Cliente</th><th>Misure</th>"
                 "<th class=n>Prezzo</th><th class=n>Costo oggi</th><th class=n>Rapporto costi</th></tr>" % (len(A), c["offerta"]))
        for a in A:
            o.append("<tr><td>%s</td><td>%s</td><td>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td></tr>" % (
                E(a["offerta"]), E(a["cliente"][:40]), E(a["misure"]), eu(a["prezzo"]), eu(a["costo_config"]), eu(a["rapporto_costi"], 2)))
        o.append("</table><small>Prezzo = prezzo dell'offerta vecchia x costo nuovo / costo vecchio, mediana delle offerte.</small></details>")
    o.append("<details><summary>Testo generato dal programma, da rivedere</summary><pre>%s</pre></details>" % E(r["testo_offerta"]))
    o.append("</section>")
    return "\n".join(o), r


CSS = """
body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f4f5f7;color:#1d2733;font-size:15px}
header{background:#365f91;color:#fff;padding:14px 24px}
header h1{margin:0;font-size:22px} header p{margin:6px 0 0;font-size:14px;opacity:.95}
nav{background:#fff;padding:8px 24px;border-bottom:1px solid #d6dbe3;position:sticky;top:0;z-index:2}
nav a{margin-right:18px;color:#365f91;text-decoration:none;font-weight:600}
main{max-width:1250px;margin:0 auto;padding:12px 16px}
section{background:#fff;border-radius:6px;box-shadow:0 1px 3px #0002;padding:14px 20px;margin:16px 0}
h2{margin:4px 0 6px;font-size:20px;color:#365f91} h3{margin:18px 0 6px;font-size:16px;color:#365f91}
table{border-collapse:collapse;width:100%;font-size:13.5px}
td,th{border-bottom:1px solid #e3e6eb;padding:4px 7px;text-align:left;vertical-align:top}
th{background:#eef1f6} .n{text-align:right;white-space:nowrap} tr.tot td{font-weight:700}
table.cf td:nth-child(4){font-weight:600}
.box{display:flex;gap:10px;flex-wrap:wrap;margin:8px 0}
.k{background:#eef1f6;border-radius:5px;padding:8px 14px;min-width:150px}
.k b{display:block;font-size:21px} .k small{color:#5b6573}
.due{display:grid;grid-template-columns:1fr 1.6fr;gap:24px}
@media (max-width:900px){.due{grid-template-columns:1fr}}
img.dis,img.gr{width:100%;border:1px solid #d6dbe3;background:#fff}
details{margin:10px 0} summary{cursor:pointer;color:#365f91;font-weight:600}
pre{background:#f7f8fa;border:1px solid #e3e6eb;padding:10px;white-space:pre-wrap;font-size:13px}
.avv{background:#fff4d6;border-left:4px solid #e0a800;padding:6px 10px;font-size:13.5px}
.s.confermato{color:#1b7a2e}.s.da_confermare{color:#b36b00}.s.da_trovare{color:#c0392b}
small{color:#5b6573} footer{font-size:12px;color:#5b6573;padding:10px 24px 24px;max-width:1250px;margin:0 auto}
"""


def main():
    corpi = [sezione(c) for c in CASI]
    nav = "".join('<a href="#%s">%s</a>' % (c["id"], E(c["titolo"].split(":")[0])) for c in CASI) + '<a href="#griglia">Griglia VSS</a>'
    sint = ['<section id="sintesi"><h2>I quattro casi in breve</h2><table><tr><th>Caso</th><th class=n>Costo configuratore</th><th class=n>Prezzo da offerte simili</th>'
            '<th>Dato vero di Favrin</th></tr>']
    veri = ["offerta 27.800; stampa Onda commerciali 5.819", "conto a mano: costo 19.600, prezzo 29.000",
            "consuntivo 27.352 (configuratore senza ore di disegno: %s); venduto 42.000" % eu(corpi[2][1]["costo_totale"] - corpi[2][1]["ore_dettaglio"]["disegno"] * 50),
            "offerte 11.600-12.000; consuntivo 8.050 (configuratore senza ore di disegno: %s); venduto 10.200" % eu(corpi[3][1]["costo_totale"] - corpi[3][1]["ore_dettaglio"]["disegno"] * 50)]
    for c, (_h, r), vv in zip(CASI, corpi, veri):
        sint.append('<tr><td><a href="#%s">%s</a></td><td class=n>%s</td><td class=n>%s</td><td>%s</td></tr>' % (
            c["id"], E(c["titolo"]), eu(r["costo_totale"]), eu(r["prezzo_stimato"].get("valore")), E(vv)))
    sint.append("</table><small>Prezzi calcolati solo con le offerte precedenti a quella del caso. Cifre in euro.</small></section>")
    griglia = ('<section id="griglia"><h2>Griglia proposta: 14 sezioni VSS</h2><p>VSA e VSB sono di listino; S03-S14 sono proposte da confermare con l\'ufficio tecnico. '
               'Le 14 sezioni coprono il <b>60%%</b> delle offerte 2020-2026, il <b>77%%</b> se il lato scarico resta libero dentro lo stesso disegno. '
               'Con la lunghezza cambiano solo fiancate, numero dei telai, longheroni e coclea.</p><img class="gr" src="%s" alt="griglia 14 sezioni">'
               '<small>Fonte: FAVRIN_99, foglio "Griglia VSS" di regole_VS.xlsx e dati\\griglia_riepilogo.txt.</small></section>') % img64(
        os.path.join(QUI, "schermate", "05_griglia_14_sezioni.png"))
    pagina = """<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Configuratore vasche VS e VSS</title><style>%s</style></head><body>
<header><h1>Favrin · configuratore vasche VS e VSS</h1>
<p>Dalle misure e dalle dotazioni, in pochi secondi: distinta Onda, costo (carpenteria, ore, acquisti), prezzo da offerte simili o da listino, disegno DXF e testo d'offerta.</p>
<p>Prova a ritroso sul 2025-2026, su dati non usati per ricavare le regole: costo con differenza mediana del 7,3%% su 16 consuntivi; distinta con l'82%% dei codici ritrovati su 39 stampe Onda; prezzo con differenza mediana del 10,2%% su 115 offerte. Fonte: FAVRIN_99.</p></header>
<nav>%s</nav><main>%s%s%s</main>
<footer>Pagina dal vivo: doppio clic su FAVRIN_99_vasche\\demo_17-11\\AVVIA_PAGINA_DEMO.bat, poi http://127.0.0.1:8799. Calcolo del 16/11/2026 con le regole della fase 1 (15/11/2026).</footer>
</body></html>""" % (CSS, nav, "\n".join(sint), "\n".join(h for h, _r in corpi), griglia)
    out = os.path.join(QUI, "DEMO_VASCHE.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(pagina)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
