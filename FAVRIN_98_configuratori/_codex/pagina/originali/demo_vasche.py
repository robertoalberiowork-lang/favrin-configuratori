# -*- coding: utf-8 -*-
"""Pagina locale del configuratore vasche VS e VSS (FAVRIN_99): http://127.0.0.1:8799
Solo libreria standard di Python; il calcolo e' in vs_config. Si avvia con CONFIGURA_VASCHE.bat."""
import html
import os
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from vs_config import vs  # noqa: E402

PORTA = 8799
E = html.escape

CSS = """
body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f4f5f7;color:#1d2733}
header{background:#365f91;color:#fff;padding:10px 18px;font-size:18px}
main{display:flex;gap:16px;padding:14px;align-items:flex-start;flex-wrap:wrap}
form{background:#fff;padding:12px 14px;border-radius:6px;width:330px;box-shadow:0 1px 3px #0002}
fieldset{border:1px solid #d6dbe3;border-radius:5px;margin:0 0 10px;padding:6px 10px}
legend{font-weight:600;color:#365f91}
label{display:flex;justify-content:space-between;align-items:center;gap:8px;margin:4px 0;font-size:13px}
input,select{width:120px;padding:2px 4px;font-size:13px}
input[type=checkbox]{width:auto}
button{background:#365f91;color:#fff;border:0;padding:8px 18px;border-radius:4px;font-size:15px;cursor:pointer;width:100%}
section{background:#fff;padding:12px 16px;border-radius:6px;box-shadow:0 1px 3px #0002;flex:1;min-width:560px}
h2{margin:4px 0 8px;font-size:18px} h3{margin:14px 0 6px;font-size:15px;color:#365f91}
table{border-collapse:collapse;font-size:12.5px;width:100%}
td,th{border-bottom:1px solid #e3e6eb;padding:3px 6px;text-align:left;vertical-align:top}
th{background:#eef1f6} td.n{text-align:right;white-space:nowrap}
.box{display:flex;gap:10px;flex-wrap:wrap}
.k{background:#eef1f6;border-radius:5px;padding:8px 12px;min-width:150px}
.k b{display:block;font-size:20px}
.avv{background:#fff4d6;border-left:4px solid #e0a800;padding:6px 10px;margin:4px 0;font-size:13px}
.confermato{color:#1b7a2e}.dedotto{color:#1d2733}.da_confermare{color:#b36b00}.da_trovare{color:#c0392b;font-weight:600}
pre{background:#f7f8fa;border:1px solid #e3e6eb;padding:8px;white-space:pre-wrap;font-size:12.5px}
img{max-width:100%;border:1px solid #d6dbe3}
small{color:#5b6573}
"""


def euro(x):
    if x is None:
        return "-"
    return ("%.0f" % x if abs(x) >= 100 else "%.2f" % x).replace(".", ",") if abs(x) < 1000 else "{:,.0f}".format(x).replace(",", ".")


def modulo(valori):
    gruppi = {}
    for c in vs.parametri():
        gruppi.setdefault(c["gruppo"], []).append(c)
    out = ['<form method="get" action="/configura">']
    for g, cc in gruppi.items():
        out.append("<fieldset><legend>%s</legend>" % E(g))
        for c in cc:
            v = valori.get(c["nome"], c["predefinito"])
            tit = ' title="%s"' % E(c["aiuto"]) if c.get("aiuto") else ""
            lab = E(c["etichetta"]) + (" <small>%s</small>" % E(c["unita"]) if c.get("unita") else "")
            if c["tipo"] == "scelta":
                opz = "".join('<option value="%s"%s>%s</option>' % (E(str(a)), " selected" if str(a) == str(v) else "", E(str(a)))
                              for a in c["ammessi"])
                out.append('<label%s>%s<select name="%s">%s</select></label>' % (tit, lab, c["nome"], opz))
            elif c["tipo"] == "si_no":
                chk = " checked" if (v is True or str(v).lower() in ("true", "on", "si", "1")) else ""
                out.append('<label%s>%s<input type="checkbox" name="%s"%s></label>' % (tit, lab, c["nome"], chk))
            else:
                t = "number" if c["tipo"] in ("intero", "decimale") else "text"
                st = ' step="%s"' % c["passo"] if c.get("passo") else ""
                out.append('<label%s>%s<input type="%s" name="%s" value="%s"%s></label>' % (tit, lab, t, c["nome"], E(str(v)), st))
        out.append("</fieldset>")
    out.append('<input type="hidden" name="_inviato" value="1"><button>Configura</button></form>')
    return "\n".join(out)


def risultato(r, secondi):
    o = ['<section><h2>%s <small>%s</small></h2>' % (E(r["titolo"]), E(r["codice_macchina"]))]
    for a in r["avvisi"]:
        o.append('<div class="avv">%s</div>' % E(a))
    ps = r["prezzo_stimato"]
    lis = r["listino"]
    o.append('<div class="box">')
    o.append('<div class="k">Prezzo proposto<b>%s &euro;</b><small>%s</small></div>' % (euro(r["prezzo"]["valore"]), E(r["prezzo"]["metodo"])))
    o.append('<div class="k">Da costo x ricarico<b>%s &euro;</b><small>costo %s &euro;</small></div>' % (euro(ps.get("da_costo")), euro(r["costo_totale"])))
    if lis.get("totale"):
        o.append('<div class="k">Listino 2026 lordo<b>%s &euro;</b></div>' % euro(lis["totale"]))
    o.append('<div class="k">Ore stimate<b>%s</b><small>officina %s, disegno %s</small></div>' % (
        euro(r["ore_stimate"]), euro(r["ore_dettaglio"]["officina"]), euro(r["ore_dettaglio"]["disegno"])))
    g = r["griglia"]
    o.append('<div class="k">Griglia VSS<b>%s</b><small>%s</small></div>' % ("in griglia" if g["in_griglia"] else "fuori griglia",
                                                                              E(str(g["sezione"] or "")) or "disegno nuovo"))
    o.append('<div class="k">Tempo di calcolo<b>%.1f s</b></div></div>' % secondi)
    c = r["carpenteria"]
    o.append("<h3>Costo</h3><table><tr><th>Voce</th><th>Dettaglio</th><th class=n>Euro</th></tr>")
    o.append("<tr><td>Commerciali (distinta Onda)</td><td>%d righe, %d con prezzo d'anagrafica</td><td class=n>%s</td></tr>" % (
        r["copertura"]["righe"], r["copertura"]["con_prezzo"], euro(r["costo_acquisto"])))
    o.append("<tr><td>Carpenteria inox</td><td>%s kg x %s &euro;/kg (fiancate %s, testate %s, telai %s, tunnel %s%s)</td><td class=n>%s</td></tr>" % (
        euro(c["kg_totale"]), euro(c["euro_kg"]), euro(c["kg_fiancate"]), euro(c["kg_teste"]), euro(c["kg_telaio_50x50"] + c["kg_telaio_100x50"]),
        euro(c["kg_tunnel"]), (", bicoclea %s" % euro(c["kg_bicoclea"])) if c.get("kg_bicoclea") else "", euro(r["costo_carpenteria"])))
    o.append("<tr><td>Lavoro</td><td>%s ore</td><td class=n>%s</td></tr>" % (euro(r["ore_stimate"]), euro(r["costo_lavoro"])))
    o.append("<tr><th colspan=2>Totale costo</th><th class=n>%s</th></tr></table>" % euro(r["costo_totale"]))
    if ps.get("ancore"):
        o.append("<h3>Offerte simili usate per il prezzo</h3><table><tr><th>Offerta</th><th>Cliente</th><th>Misure</th><th class=n>Prezzo</th>"
                 "<th class=n>Costo oggi</th><th class=n>Rapporto costi</th></tr>")
        for a in ps["ancore"]:
            o.append("<tr><td>%s</td><td>%s%s</td><td>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td></tr>" % (
                E(a["offerta"]), E(a["cliente"][:40]), " (stesso cliente)" if a["stesso_cliente"] else "", E(a["misure"]), euro(a["prezzo"]),
                euro(a["costo_config"]), ("%.2f" % a["rapporto_costi"]).replace(".", ",")))
        o.append("</table>")
    if lis["righe"]:
        o.append("<h3>Voci del listino 2026</h3><table><tr><th>Voce</th><th class=n>Q.ta</th><th class=n>Prezzo</th><th class=n>Importo</th></tr>")
        for x in lis["righe"]:
            o.append("<tr><td>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td></tr>" % (
                E(x["voce"][:110]), euro(x["qta"]), euro(x["prezzo"]), euro(x["importo"])))
        o.append("</table><small>%s</small>" % E("; ".join(lis["note"])))
    if r.get("png"):
        o.append('<h3>Disegno</h3><img src="/file?n=%s"><br><a href="/file?n=%s">Scarica il DXF</a> <small>%s</small>' % (
            urllib.parse.quote(os.path.basename(r["png"])), urllib.parse.quote(os.path.basename(r["dxf"])), E(r["dxf"])))
    o.append("<h3>Testo d'offerta</h3><pre>%s</pre>" % E(r["testo_offerta"]))
    o.append("<h3>Distinta commerciali</h3><table><tr><th>Pos</th><th>Gruppo</th><th>Codice</th><th>Descrizione</th><th class=n>Q.ta</th>"
             "<th class=n>Prezzo</th><th class=n>Importo</th><th>Stato</th><th>Fonte del prezzo</th></tr>")
    for d in r["distinta"]:
        o.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td><td class=%s>%s</td><td><small>%s</small></td></tr>" % (
            d["pos"], E(str(d["gruppo"])), E(d["codice"] or "(da trovare)"), E(str(d["descrizione"])), "-" if d["qta"] is None else ("%g" % d["qta"]).replace(".", ","),
            euro(d["prezzo"]), euro(d["importo"]), str(d["stato"]).replace(" ", "_"), E(str(d["stato"])), E(str(d["fonte_prezzo"]))))
    o.append("</table></section>")
    return "\n".join(o)


def pagina(corpo):
    return ("<!doctype html><html lang=it><head><meta charset=utf-8><title>Configuratore vasche</title><style>%s</style></head>"
            "<body><header>FAVRIN &middot; configuratore vasche VS e VSS <small>(FAVRIN_99, prova)</small></header><main>%s</main></body></html>") % (CSS, corpo)


class Gestore(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _invia(self, corpo, tipo="text/html; charset=utf-8", codice=200, extra=None):
        b = corpo if isinstance(corpo, bytes) else corpo.encode("utf-8")
        self.send_response(codice)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(b)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = {k: v[-1] for k, v in urllib.parse.parse_qs(u.query, keep_blank_values=True).items()}
        if u.path == "/":
            self._invia(pagina(modulo({}) + "<section><h2>Scegli le misure e premi Configura</h2><small>Distinta, costo, prezzo, disegno e testo d'offerta in pochi secondi.</small></section>"))
        elif u.path == "/configura":
            par = {}
            for c in vs.parametri():
                if c["tipo"] == "si_no":
                    par[c["nome"]] = c["nome"] in q
                elif c["nome"] in q:
                    par[c["nome"]] = q[c["nome"]]
            t0 = time.time()
            try:
                r = vs.configura(par)
                corpo = risultato(r, time.time() - t0)
                valori = dict(par)
                valori.update({k: r["parametri"].get(k) for k in ("L", "W", "H_opp", "H_sc")})
            except Exception as e:  # noqa: BLE001
                corpo, valori = '<section><div class="avv">Errore: %s</div></section>' % E(repr(e)), par
            self._invia(pagina(modulo(valori) + corpo))
        elif u.path == "/file":
            n = os.path.basename(q.get("n", ""))
            p = os.path.join(vs.USCITE, n)
            if not n or not os.path.isfile(p):
                self._invia("non trovato", "text/plain", 404)
                return
            tipo = "image/png" if n.lower().endswith(".png") else "application/dxf"
            extra = {} if tipo == "image/png" else {"Content-Disposition": 'attachment; filename="%s"' % n}
            with open(p, "rb") as fh:
                self._invia(fh.read(), tipo, 200, extra)
        else:
            self._invia("non trovato", "text/plain", 404)


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORTA), Gestore)
    print("Configuratore vasche: http://127.0.0.1:%d  (chiudere questa finestra per fermarlo)" % PORTA)
    print("Prima apertura: qualche secondo per ricalcolare le offerte simili.")
    threading.Thread(target=vs._ancore, daemon=True).start()
    if "--senza-browser" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open("http://127.0.0.1:%d" % PORTA)).start()
    srv.serve_forever()


if __name__ == "__main__":
    main()
