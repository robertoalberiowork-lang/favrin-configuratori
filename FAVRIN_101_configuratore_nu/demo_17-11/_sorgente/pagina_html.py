# -*- coding: utf-8 -*-
"""Demo del 17/11/2026: scrive DEMO_NU.html, un file solo (immagini in base64, CSS inline, nessuno script).

    py -3 -I FAVRIN_101_configuratore_nu\\demo_17-11\\_sorgente\\pagina_html.py

Legge le uscite di lancia_casi.py (risultato.json, distinta CSV, PNG). Non chiama il configuratore.
Dati veri (offerte e commesse): offerte Word sul server copiato, FAVRIN_101 prove\\risultati\\C_prezzi.csv e D_costi_commesse.csv.
"""
import base64
import csv
import glob
import html
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.dirname(QUI)
ARCH = os.path.dirname(os.path.dirname(DEMO))
sys.path.insert(0, os.path.join(ARCH, "FAVRIN_98_configuratori"))
from favrin_config import carica  # noqa: E402

RIGHE_VISIBILI = 12

# Dati veri per caso. Fonti: offerta Word, C_prezzi.csv (prezzo senza il cliente), D_costi_commesse.csv (commessa).
CASI = [
    {"cartella": "caso_1_standard_265-25", "titolo": "Caso 1. NU 500x4500 standard", "offerta": "265-25", "cliente": "Primec",
     "fonte": "offerta 265-25 del 14/04/2025; commessa 8888 (2025)",
     "righe": [
         ("Potenza", "1,5 kW", "1,5 kW", "nessuna"),
         ("Altezza di scarico", "1833 - 3010 mm", "non scritta nell'offerta", ""),
         ("Prezzo intermediario", "7.010", "6.950 (offerta)", "+60, +0,9%"),
         ("Prezzo col rapporto calcolato senza questo cliente", "6.858", "6.950", "-92, -1,3%"),
         ("Listino 2026 della configurazione", "9.770", "9.770", "nessuna"),
         ("Venduto della commessa", "", "7.500", ""),
         ("Costo d'acquisto contro materiali della commessa", "2.994", "3.391", "0,88 del vero"),
     ],
     "note": ["L'offerta aveva in più, a parte: inverter +700 e proboscide +100.",
              "Il foglio con la vista SolidWorks usa la NU-MAC-0044 (500x5000): la vista della 0043 non è nei dati. Le quote del 4500 sono nel disegno quotato.",
              "Distinta: tutte le righe hanno il codice."]},
    {"cartella": "caso_2_opzioni_374-26", "titolo": "Caso 2. NU 500x5000 con opzioni", "offerta": "374-26", "cliente": "Tecno.pi",
     "fonte": "offerta 374-26 del 03/06/2026; commessa 9354 (2026)",
     "righe": [
         ("Potenza", "1,5 kW", "1,5 kW con variatore", "nessuna"),
         ("Altezza di scarico", "2040 - 3354 mm", "non scritta nell'offerta", ""),
         ("Prezzo intermediario", "8.390", "8.000 (offerta)", "+390, +4,9%"),
         ("Prezzo col rapporto calcolato senza questo cliente", "8.201", "8.000", "+201, +2,5%"),
         ("Listino 2026 della configurazione", "11.695", "11.695", "nessuna"),
         ("Venduto della commessa", "", "8.000", ""),
         ("Costo d'acquisto contro materiali della commessa", "3.269", "4.095", "0,80 del vero"),
     ],
     "note": ["Opzioni: variatore meccanico, tramoggia maggiorata, proboscide in PVC.",
              "Proboscide: è nel listino della configurazione, non nella distinta e non nel testo generato.",
              "Tramoggia maggiorata NU-0232: codice da confermare, senza prezzo in anagrafica.",
              "Kit centrale, telaio, kit quadro e tubo passacavi del 5000: codice da trovare."]},
    {"cartella": "caso_3_lungo_354-24", "titolo": "Caso 3. NU 500x7000 lungo", "offerta": "354-24", "cliente": "Enolazio",
     "fonte": "conferma d'ordine 354-24 del 21/07/2025; tavola NU-MAC-0048-R7 nella cartella dell'offerta; commessa 8938 (2025)",
     "righe": [
         ("Potenza", "2,2 kW", "2,2 kW", "nessuna"),
         ("Altezza di scarico", "2887 - 4678 mm", "2850 - 4600 mm", "+37 e +78 mm (+1,3%, +1,7%)"),
         ("Tavola NU-MAC", "NU-MAC-0048", "NU-MAC-0048-R7", "nessuna"),
         ("Prezzo intermediario", "8.330", "8.300 (conferma)", "+30, +0,4%"),
         ("Prezzo col rapporto calcolato senza questo cliente", "8.156", "8.300", "-144, -1,7%"),
         ("Listino 2026 della configurazione", "11.620", "11.620", "nessuna"),
         ("Venduto della commessa", "", "8.300", ""),
         ("Costo d'acquisto contro materiali della commessa", "3.648", "3.545", "1,03 del vero"),
     ],
     "note": ["Kit centrale, telaio, kit quadro e tubo passacavi del 7000 e flangia PAM100: codice da trovare. Il costo va riletto quando arrivano i codici.",
              "Motore 2,2 kW, riduttore P075 e braccio di reazione: codici da confermare."]},
]


def e(s):
    return html.escape("" if s is None else str(s))


def euro(v, dec=0):
    if v in (None, ""):
        return ""
    s = ("{:,.%df}" % dec).format(float(v))
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def png64(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def etichette():
    out = {}
    for c in carica("NU").parametri():
        amm = {}
        for a in c.get("ammessi") or []:
            if isinstance(a, (list, tuple)):
                amm[str(a[0])] = a[1]
        out[c["nome"]] = (c["etichetta"], c.get("unita") or "", amm, c["tipo"])
    return out


def ingresso(par, et):
    rows = []
    for k, v in par.items():
        if k not in et or k in ("PRODOTTO",):
            continue
        lab, un, amm, tipo = et[k]
        if tipo == "si_no":
            if not v:
                continue
            val = "sì"
        else:
            val = amm.get(str(v), v)
            if k == "KW" and v == "auto":
                val = "automatica (schede tecniche 2024)"
            elif un:
                val = "%s %s" % (v, un)
        rows.append("<tr><th>%s</th><td>%s</td></tr>" % (e(lab), e(val)))
    return "<table class='kv'>%s</table>" % "".join(rows)


def distinta(cart):
    f = glob.glob(os.path.join(cart, "*_distinta.csv"))[0]
    with open(f, encoding="utf-8-sig") as h:
        righe = list(csv.DictReader(h, delimiter=";"))
    testa = "<tr><th>Pos</th><th>Codice Onda</th><th>Descrizione</th><th>UM</th><th>Q.tà</th><th>Prezzo</th><th>Importo</th><th>Stato</th></tr>"

    def tr(r):
        st = r["stato"]
        return ("<tr><td>%s</td><td class='cod'>%s</td><td>%s</td><td>%s</td><td class='n'>%s</td><td class='n'>%s</td><td class='n'>%s</td>"
                "<td><span class='st st-%s'>%s</span></td></tr>") % (
            e(r["pos"]), e(r["codice"] or "da trovare"), e(r["descrizione"]), e(r["um"]), e(r["qta"]), e(r["prezzo"]), e(r["importo"]),
            e(st.replace(" ", "-")), e(st))
    conta = {}
    for r in righe:
        conta[r["stato"]] = conta.get(r["stato"], 0) + 1
    sint = ", ".join("%d %s" % (n, s) for s, n in sorted(conta.items(), key=lambda x: -x[1]))
    vis = "".join(tr(r) for r in righe[:RIGHE_VISIBILI])
    resto = "".join(tr(r) for r in righe[RIGHE_VISIBILI:])
    out = "<p class='pic'>%d righe: %s.</p>" % (len(righe), e(sint))
    out += "<div class='scroll'><table class='dist'>%s%s</table></div>" % (testa, vis)
    if resto:
        out += ("<details><summary>Altre %d righe della distinta</summary><div class='scroll'><table class='dist'>%s%s</table></div></details>"
                % (len(righe) - RIGHE_VISIBILI, testa, resto))
    return out


def listino(r):
    L = r["listino"]
    rows = "".join("<tr><td>%s</td><td class='n'>%s</td></tr>" % (e(x["voce"]), euro(x["importo"])) for x in L["righe"])
    rows += "<tr class='tot'><td>Totale listino 2026</td><td class='n'>%s</td></tr>" % euro(L["totale"])
    if L.get("netto_foglio"):
        rows += "<tr><td>Netto con lo sconto del %g%% scritto in fondo al foglio NU</td><td class='n'>%s</td></tr>" % (L["sconto_foglio_pct"], euro(L["netto_foglio"]))
    t1 = "<table class='lis'><tr><th>Voce del listino 2026, foglio NU</th><th>Euro</th></tr>%s</table>" % rows
    rc = "".join("<tr><td>%s</td><td class='n'>%s</td><td class='n'>%s</td><td class='n'>%s</td></tr>" % (
        e(c["canale"]), euro(c["rapporto"], 3), euro(c["prezzo"]), e(c.get("voci"))) for c in L.get("per_canale") or [])
    t2 = ("<table class='lis'><tr><th>Canale</th><th>Rapporto offerta su listino</th><th>Prezzo</th><th>Offerte misurate</th></tr>%s</table>"
          "<p class='pic'>Rapporto mediano misurato sulle offerte NU 2024-2026. È una misura, non una regola di sconto.</p>") % rc
    return t1, t2


def confronto(c):
    rows = "".join("<tr><td>%s</td><td class='n'>%s</td><td class='n'>%s</td><td class='n'>%s</td></tr>" % tuple(e(x) for x in r) for r in c["righe"])
    return ("<table class='conf'><tr><th>Voce</th><th>Configuratore</th><th>Offerta e commessa vere</th><th>Differenza</th></tr>%s</table>"
            "<p class='pic'>Fonte: %s.</p>") % (rows, e(c["fonte"]))


CSS = """
:root{--bg:#f6f7f9;--carta:#fff;--testo:#1d2430;--tenue:#5d6878;--blu:#1f3f8f;--riga:#e3e7ee;--accento:#eef2fb}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--testo);font:15px/1.45 "Segoe UI",Arial,sans-serif}
header{background:var(--blu);color:#fff;padding:20px 28px}
header h1{margin:0 0 8px;font-size:24px}
header p{margin:4px 0;max-width:1100px}
nav{display:flex;gap:10px;flex-wrap:wrap;padding:12px 28px;background:var(--carta);border-bottom:1px solid var(--riga);position:sticky;top:0;z-index:2}
nav a{color:var(--blu);text-decoration:none;font-weight:600;padding:6px 12px;border:1px solid var(--riga);border-radius:6px}
nav a:hover{background:var(--accento)}
main{max-width:1280px;margin:0 auto;padding:16px 20px 40px}
section.caso{background:var(--carta);border:1px solid var(--riga);border-radius:10px;padding:18px 22px;margin:18px 0}
h2{margin:0 0 4px;color:var(--blu)}
h3{margin:22px 0 8px;font-size:17px}
.sotto{color:var(--tenue);margin:0 0 10px}
.griglia{display:grid;grid-template-columns:minmax(260px,1fr) 2fr;gap:20px;align-items:start}
@media (max-width:900px){.griglia{grid-template-columns:1fr}}
table{border-collapse:collapse;width:100%}
th,td{border-bottom:1px solid var(--riga);padding:5px 8px;text-align:left;vertical-align:top}
th{background:var(--accento);font-weight:600}
table.kv th{width:45%;background:transparent;color:var(--tenue);font-weight:500}
td.n{text-align:right;white-space:nowrap}
td.cod{font-family:Consolas,monospace;white-space:nowrap}
tr.tot td{font-weight:700}
table.dist{font-size:13px}
.scroll{overflow-x:auto}
.st{padding:1px 6px;border-radius:4px;font-size:12px;white-space:nowrap}
.st-confermato{background:#e3f4e6}.st-dedotto{background:#e6eefc}.st-stima{background:#f1f1f1}
.st-da-confermare{background:#fff3d6}.st-da-trovare{background:#fde4e1}
figure{margin:0 0 14px}
figure img{width:100%;height:auto;border:1px solid var(--riga);border-radius:6px;background:#fff}
figcaption{color:var(--tenue);font-size:13px;margin-top:4px}
details{margin:8px 0}
summary{cursor:pointer;color:var(--blu);font-weight:600;padding:4px 0}
pre{white-space:pre-wrap;background:var(--accento);padding:12px;border-radius:6px;font:14px/1.45 "Segoe UI",Arial,sans-serif}
.pic{color:var(--tenue);font-size:13px;margin:6px 0}
ul.note{margin:6px 0 0;padding-left:20px}
footer{max-width:1280px;margin:0 auto;padding:0 20px 30px;color:var(--tenue);font-size:13px}
"""


def main():
    et = etichette()
    sezioni, menu = [], []
    for k, c in enumerate(CASI, 1):
        cart = os.path.join(DEMO, c["cartella"])
        with open(os.path.join(cart, "risultato.json"), encoding="utf-8") as h:
            r = json.load(h)
        f1 = glob.glob(os.path.join(cart, "*_f1.png"))[0]
        f2 = glob.glob(os.path.join(cart, "*_f2.png"))[0]
        vs = r.get("vista_solidworks") or {}
        cap1 = "Tavola abbinata: %s. Vista SolidWorks: %s R%s%s." % (
            r.get("tavola_nu_mac"), vs.get("codice"), vs.get("revisione"), "" if vs.get("esatta") else ", della taglia più vicina")
        t1, t2 = listino(r)
        aid = "caso%d" % k
        menu.append("<a href='#%s'>%s</a>" % (aid, e(c["titolo"])))
        s = ["<section class='caso' id='%s'>" % aid, "<h2>%s</h2>" % e(c["titolo"]),
             "<p class='sotto'>Offerta %s, %s. %s kW, scarico %s - %s mm. Calcolo in circa 5 secondi.</p>" % (
                 e(c["offerta"]), e(c["cliente"]), euro(r["kw"], 1), r["h_scarico"][0], r["h_scarico"][1]),
             "<h3>Configuratore contro offerta e commessa vere</h3>", confronto(c),
             "<ul class='note'>%s</ul>" % "".join("<li>%s</li>" % e(n) for n in c["note"]),
             "<div class='griglia'><div><h3>Dati d'ingresso</h3>%s</div><div><h3>Disegno generato</h3>" % ingresso(r["parametri"], et),
             "<figure><img alt='Disegno quotato' src='%s'><figcaption>Disegno quotato della configurazione (anche in DXF per AutoCAD LT).</figcaption></figure>" % png64(f2),
             "<figure><img alt='Tavola NU-MAC' src='%s'><figcaption>%s</figcaption></figure></div></div>" % (png64(f1), e(cap1)),
             "<h3>Listino 2026</h3>", t1, "<h3>Prezzo per canale</h3>", t2,
             "<h3>Distinta con codici Onda</h3>", distinta(cart),
             "<details><summary>Testo generato dal programma, da rivedere</summary><pre>%s</pre></details>" % e(r.get("testo_offerta")),
             "</section>"]
        sezioni.append("\n".join(s))
    pagina = """<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Configuratore NU, tre casi veri</title><style>%s</style></head>
<body>
<header>
<h1>Configuratore dei nastri NU: tre casi veri</h1>
<p>Il configuratore parte da larghezza, interasse e opzioni e dà in pochi secondi disegno DXF, distinta con codici Onda, listino 2026, prezzo per canale e testo d'offerta.</p>
<p>Prova a ritroso (FAVRIN_101): sul prezzo la differenza mediana è del 6,5%% anche col rapporto calcolato senza il cliente dell'offerta (315 offerte 2024-2026). Sul NU 500 gli acquisti stanno a 0,89 dei materiali veri di 82 commesse 2021-2026.</p>
<p>NU 300 e NU 700: il configuratore dà prezzo e potenza, ma non il costo, perché mancano i codici dei kit. Le ore di lavoro non sono ancora affidabili e non sono in questa pagina.</p>
</header>
<nav>%s</nav>
<main>
%s
</main>
<footer>Per provarlo dal vivo su questo PC: doppio clic su FAVRIN_98_configuratori\\CONFIGURA.bat, si apre la pagina http://127.0.0.1:8798. Dati di questa pagina: configurazioni del 16/11/2026, file in FAVRIN_101_configuratore_nu\\demo_17-11.</footer>
</body></html>
""" % (CSS, "".join(menu), "\n".join(sezioni))
    out = os.path.join(DEMO, "DEMO_NU.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(pagina)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
