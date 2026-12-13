# -*- coding: utf-8 -*-
"""Pagina DEMO_COCLEE.html: un file solo, immagini in base64, CSS inline, nessuno script.
Legge i tre casi gia' generati da genera_casi.py (confronto.json e file in configuratore\\).

    py -3 -I -B script\\pagina_html.py        (dalla cartella demo_17-11)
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
VOL = os.path.dirname(DEMO)
sys.path.insert(0, VOL)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from favrin_config import coc  # noqa: E402

E = html.escape
RIGHE_VISIBILI = 8


def euro(v):
    return "{:,.0f}".format(float(v)).replace(",", ".") + " €"


def pct(v):
    return ("%+.1f%%" % v).replace(".", ",")


def num(s):
    s = (s or "").strip()
    if not s:
        return ""
    try:
        x = float(s.replace(",", "."))
    except ValueError:
        return s
    if x == int(x):
        return "{:,.0f}".format(x).replace(",", ".")
    return "{:,.2f}".format(x).replace(",", " ").replace(".", ",").replace(" ", ".")


def img(p):
    with open(p, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def leggi_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


# Tabelle "configuratore contro offerta vera": voce, configuratore, offerta, differenza. Fonti in confronto.json di ogni caso.
def righe_confronto(c):
    a, b, v, om = c["configuratore_auto"], c["configuratore_con_kw_supporti_tronconi_dell_offerta"], c["offerta_vera"], c.get("confronto_omogeneo")
    k = c["caso"]
    kw = lambda x: ("%g kW" % x).replace(".", ",")
    if k.startswith("caso1"):
        return [
            ("Potenza", kw(a["kw"]), kw(v["kw"]), "uguale"),
            ("Supporti intermedi", str(a["supporti"]), str(v["supporti_intermedi"]), "uguale"),
            ("Tronconi", str(a["tronconi"]), "pezzo unico", "uguale"),
            ("Scivolo di scarico", "L=1500 regolabile a mano (listino SC1, 2.950 €)", "rotante L=1000 a mano (750 €)", "diverso"),
            ("Prezzo", "%s<br><small>listino %s meno 30%%</small>" % (euro(a["netto_foglio"]), euro(a["listino_lordo"])), euro(v["prezzo"]), pct(a["errore_netto_pct"])),
            ("Prezzo senza scivolo", euro(om["netto_foglio"]), euro(om["prezzo_vero"]), pct(om["errore_netto_pct"])),
        ]
    if k.startswith("caso2"):
        return [
            ("Potenza", kw(a["kw"]), kw(v["kw"]), "uguale"),
            ("Supporti intermedi", str(a["supporti"]), str(v["supporti_intermedi"]), "uguale"),
            ("Canala", "V grande 1970 x 1460 h (listino CA13G)", "2000 x 1000 h", "altezza diversa"),
            ("Extra collo della vasca", "non previsto", "1.450 €", "non previsto"),
            ("Prezzo", "%s<br><small>listino %s meno 30%%</small>" % (euro(a["netto_foglio"]), euro(a["listino_lordo"])), euro(v["prezzo"]), pct(a["errore_netto_pct"])),
            ("Prezzo senza l'extra del collo", euro(om["netto_foglio"]), euro(om["prezzo_vero"]), pct(om["errore_netto_pct"])),
        ]
    return [
        ("Potenza", kw(a["kw"]), kw(v["kw"]), "due gradini sopra"),
        ("Supporti intermedi", str(a["supporti"]), str(v["supporti_intermedi"]), "uno in più"),
        ("Tronconi", str(a["tronconi"]), str(v["tronconi"]), "uguale"),
        ("Prezzo", "%s<br><small>listino %s meno 30%%</small>" % (euro(a["netto_foglio"]), euro(a["listino_lordo"])), euro(v["prezzo"]), pct(a["errore_netto_pct"])),
        ("Prezzo con 11 kW, 4 supporti e 3 tronconi", euro(b["netto_foglio"]), euro(v["prezzo"]), pct(b["errore_netto_pct"])),
    ]


ORIGINE = {
    "caso1": "Offerta 086-25 del 04/02/2025, Enoveneta, voce elevatore. Dati e prezzo dal testo d'offerta e dal foglio di calcolo nella pratica.",
    "caso2": "Offerta 016-26 del 14/01/2026, Greenmac. Dati e prezzo dal testo d'offerta e dal foglio di calcolo nella pratica.",
    "caso3": "Offerta 002-25 revisione 2 del 06/03/2025, Barison Industry, posizione K. Dati e prezzo dal testo d'offerta e dal foglio di calcolo nella pratica.",
}
NOTA = {
    "caso1": "Lo scivolo rotante da 750 € non è una voce del foglio COC del listino 2026: il programma usa lo scivolo SC1.",
    "caso2": "L'extra per il collo della vasca (sviluppo 3500 invece di 2500) non è una voce del listino: il programma non lo conta.",
    "caso3": "La tabella Potenze dà 11 kW fino a 16 m, 15 kW fino a 21 m e 18,5 kW oltre. A 26,8 m l'offerta ha 11 kW.",
}


def ingresso(par):
    out = []
    for c in coc.parametri():
        n = c["nome"]
        if n not in par or n in ("OFFERTA", "CLIENTE", "PRODOTTO_ALTRO"):
            continue
        v = par[n]
        if c["tipo"] == "si_no":
            if not v:
                continue
            v = "sì"
        elif c["tipo"] == "scelta":
            for x in c["ammessi"] or []:
                if isinstance(x, (list, tuple)) and str(x[0]) == str(v):
                    v = x[1]
            if n == "SEZIONE":
                v = dict(coc.SEZIONI).get(par[n], v)
        if str(v) in ("0", "nessuno", "nessuna") and n not in ("INCL",):
            continue
        if n == "INCL" and not v:
            continue
        if n == "QTA" or str(par[n]) == "auto":
            continue
        u = (" " + c["unita"]) if c["unita"] and c["unita"] != "°" else ("°" if c["unita"] == "°" else "")
        out.append((c["etichetta"], "%s%s" % (v, u)))
    return out


def tabella_distinta(righe):
    def tr(r):
        st = r["stato"]
        return "<tr><td>%s</td><td>%s</td><td class=cod>%s</td><td>%s</td><td class=n>%s</td><td class=n>%s</td><td><span class='st s-%s'>%s</span></td></tr>" % (
            E(r["pos"]), E(r["gruppo"]), E(r["codice"]), E(r["descrizione"]), E(num(r["qta"])), E(num(r["prezzo"])), st.replace(" ", "_"), E(st))
    testa = "<tr><th>Pos</th><th>Gruppo</th><th>Codice Onda</th><th>Descrizione</th><th>Q.tà</th><th>Prezzo €</th><th>Stato</th></tr>"
    h = "<table class=dist>%s%s</table>" % (testa, "".join(tr(r) for r in righe[:RIGHE_VISIBILI]))
    if len(righe) > RIGHE_VISIBILI:
        h += "<details><summary>Altre %d righe della distinta</summary><table class=dist>%s%s</table></details>" % (
            len(righe) - RIGHE_VISIBILI, testa, "".join(tr(r) for r in righe[RIGHE_VISIBILI:]))
    return h


def sezione(c, n):
    base = os.path.join(DEMO, c["caso"], "configuratore")
    f1 = glob.glob(os.path.join(base, "*_f1.png"))[0]
    f2 = glob.glob(os.path.join(base, "*_f2.png"))[0]
    dist = leggi_csv(glob.glob(os.path.join(base, "*_distinta.csv"))[0])
    lis = leggi_csv(glob.glob(os.path.join(base, "*_listino_2026.csv"))[0])
    with open(glob.glob(os.path.join(base, "*_testo_offerta.txt"))[0], encoding="utf-8") as f:
        testo = f.read().strip()
    a = c["configuratore_auto"]
    cop = a["copertura"]
    chiave = c["caso"][:5]
    ing = "".join("<tr><th>%s</th><td>%s</td></tr>" % (E(k), E(v)) for k, v in ingresso(c["parametri_inseriti"]))
    ing += "<tr><th>Potenza, supporti, tronconi</th><td>scelti dal programma</td></tr>"
    lis_h = "".join("<tr><td>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td></tr>" % (
        E(r["voce"]), E(num(r["qta"]) + " " + r["um"]), E(num(r["prezzo"])), E(num(r["importo"]))) for r in lis)
    canale = next((x for x in c["configuratore_auto"].get("per_canale", []) or []), None)
    conf = "".join("<tr><th>%s</th><td>%s</td><td>%s</td><td class=diff>%s</td></tr>" % (E(v), cfg, E(o), E(d)) for v, cfg, o, d in righe_confronto(c))
    stati = ", ".join("%d %s" % (q, s) for s, q in cop["per_stato"].items())
    return f"""
<section id="caso{n}">
 <h2><span class=num>{n}</span>{E(c['titolo'])}</h2>
 <p class=orig>{E(ORIGINE[chiave])}</p>
 <div class=griglia>
  <div>
   <h3>Dati d'ingresso</h3>
   <table class=kv>{ing}</table>
   <h3>Configuratore e offerta vera</h3>
   <table class=conf><tr><th></th><th>Configuratore</th><th>Offerta vera</th><th>Differenza</th></tr>{conf}</table>
   <p class=nota>{E(NOTA[chiave])}</p>
  </div>
  <div>
   <h3>Disegno generato, foglio 1</h3>
   <img class=foglio src="{img(f1)}" alt="foglio 1">
   <details><summary>Foglio 2: distinta nel cartiglio</summary><img class=foglio src="{img(f2)}" alt="foglio 2"></details>
  </div>
 </div>
 <h3>Distinta con codici Onda</h3>
 <p class=piccolo>{cop['righe']} righe: {E(stati)}. Acquisti dei pezzi con prezzo: {euro(a['costo_acquisto'])}. Ore stimate: {num(str(a['ore']))}.</p>
 {tabella_distinta(dist)}
 <h3>Listino 2026 e prezzo</h3>
 <table class=lis><tr><th>Voce del foglio COC</th><th>Q.tà</th><th>Prezzo €</th><th>Importo €</th></tr>{lis_h}
  <tr class=tot><th>Listino lordo</th><td></td><td></td><td class=n>{euro(a['listino_lordo'])}</td></tr>
  <tr class=tot><th>Meno 30% (sconto in fondo al foglio COC)</th><td></td><td></td><td class=n>{euro(a['netto_foglio'])}</td></tr>
  <tr><th>Prezzo medio delle offerte a intermediari 2024-2026 (0,693 del listino)</th><td></td><td></td><td class=n>{euro(a['prezzo_canale'])}</td></tr>
 </table>
 <details class=testo><summary>Testo generato dal programma, da rivedere</summary><pre>{E(testo)}</pre></details>
</section>"""


CSS = """
:root{--blu:#1f4e8c;--blu2:#e8eef8;--fondo:#f4f5f7;--linea:#d8dce3;--tenue:#5d6878;--testo:#1d2430}
*{box-sizing:border-box}
body{margin:0;background:var(--fondo);color:var(--testo);font:15px/1.45 "Segoe UI",Arial,sans-serif}
header{background:var(--blu);color:#fff;padding:16px 28px}
header h1{margin:0 0 6px;font-size:22px;font-weight:600}
header p{margin:2px 0;font-size:14px;opacity:.95}
nav{display:flex;gap:8px;padding:10px 28px;background:#fff;border-bottom:1px solid var(--linea);position:sticky;top:0;z-index:2;flex-wrap:wrap}
nav a{color:var(--blu);text-decoration:none;background:var(--blu2);padding:5px 12px;border-radius:4px;font-size:14px}
main{max-width:1500px;margin:auto;padding:12px 28px 30px}
section{background:#fff;border:1px solid var(--linea);border-radius:6px;padding:16px 20px;margin:16px 0}
h2{margin:0 0 4px;font-size:19px;color:var(--blu)}
h2 .num{display:inline-block;background:var(--blu);color:#fff;border-radius:50%;width:26px;height:26px;text-align:center;line-height:26px;font-size:15px;margin-right:8px}
h3{font-size:15px;margin:16px 0 6px;color:var(--blu)}
.orig{margin:0 0 6px;color:var(--tenue);font-size:13.5px}
.griglia{display:grid;grid-template-columns:minmax(330px,1fr) 1.6fr;gap:22px}
@media (max-width:1000px){.griglia{grid-template-columns:1fr}}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{border-bottom:1px solid var(--linea);padding:4px 7px;text-align:left;vertical-align:top}
.kv th{width:46%;font-weight:500;color:var(--tenue)}
.conf th{font-weight:600}.conf tr:first-child th{background:var(--fondo)}
.conf td.diff{font-weight:600;white-space:nowrap}
.dist th,.lis th{background:var(--fondo)}
.lis tr.tot th,.lis tr.tot td{font-weight:600;background:#fff}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
td.cod{font-family:Consolas,monospace;font-size:12.5px;white-space:nowrap}
.st{font-size:11.5px;padding:1px 7px;border-radius:9px;white-space:nowrap}
.s-confermato{background:#e3f1e4;color:#2f7d32}.s-dedotto{background:#e8eef8;color:#1f4e8c}
.s-stima{background:#eee;color:#6b7280}.s-da_trovare{background:#fbe4e2;color:#b3261e}.s-da_confermare{background:#fdf1dc;color:#a86b00}
img.foglio{width:100%;border:1px solid var(--linea);background:#fff}
details{margin:8px 0}
summary{cursor:pointer;color:var(--blu);font-size:14px}
pre{white-space:pre-wrap;background:var(--fondo);padding:10px 12px;border-radius:5px;font:14px/1.5 "Segoe UI",Arial,sans-serif}
.nota{font-size:13px;color:var(--tenue);margin:6px 0 0}
.piccolo{font-size:13px;color:var(--tenue);margin:2px 0 6px}
.legenda{font-size:13px;color:var(--tenue)}
footer{max-width:1500px;margin:auto;padding:0 28px 24px;font-size:12px;color:var(--tenue)}
"""


def main():
    casi = [json.load(open(os.path.join(DEMO, d, "confronto.json"), encoding="utf-8"))
            for d in sorted(x for x in os.listdir(DEMO) if x.startswith("caso") and os.path.isdir(os.path.join(DEMO, x)))]
    nav = "".join('<a href="#caso%d">%d. %s</a>' % (i, i, E(c["titolo"].split(",")[0])) for i, c in enumerate(casi, 1))
    corpo = "".join(sezione(c, i) for i, c in enumerate(casi, 1))
    pagina = f"""<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Configuratore coclee</title><style>{CSS}</style></head>
<body>
<header>
 <h1>Configuratore coclee COC: tre offerte vere rifatte</h1>
 <p>Dai campi della macchina il configuratore dà in 2-3 secondi il disegno (DXF e PNG), la distinta con i codici Onda, il prezzo dal listino 2026 e il testo d'offerta.</p>
 <p>Prova a ritroso sulle offerte coclea 2024-2026, con regole ricavate dalle offerte 2017-2023: potenza uguale all'offerta nel 54% dei casi, entro un gradino nell'86%; prezzo con il 10,1% di differenza mediana (fonte: FAVRIN_98, parte 3).</p>
</header>
<nav>{nav}</nav>
<main>
<p class=legenda>Stato delle righe di distinta: <span class="st s-confermato">confermato</span> codice visto in una stampa Onda, <span class="st s-dedotto">dedotto</span> ricavato dalle regole, <span class="st s-stima">stima</span> peso stimato, <span class="st s-da_trovare">da trovare</span> carpenteria senza codice in anagrafica. Prezzi delle offerte vere: netti a intermediari.</p>
{corpo}
</main>
<footer>Dal vivo: doppio clic su CONFIGURA.bat (cartella FAVRIN_98_configuratori), si apre http://127.0.0.1:8798, famiglia "Coclea COC". Pagina generata il 16/11/2026 da script\\pagina_html.py.</footer>
</body></html>
"""
    out = os.path.join(DEMO, "DEMO_COCLEE.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(pagina)
    print(out, os.path.getsize(out), "byte")


if __name__ == "__main__":
    main()
