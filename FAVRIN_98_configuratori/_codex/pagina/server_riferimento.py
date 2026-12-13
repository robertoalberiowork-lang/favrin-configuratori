# -*- coding: utf-8 -*-
"""Demo locale dei configuratori FAVRIN_98: pagina su http://127.0.0.1:8798, solo su questo PC.

    py -3 -I demo\\server.py        (oppure doppio clic su CONFIGURA.bat)

Usa il pacchetto favrin_config: le famiglie sono quelle del registro (NU, COC e quelle aggiunte in famiglie.txt).
Ogni configurazione scrive DXF, PNG e CSV in uscite\\ e una riga in uscite\\registro_demo.csv (tempi compresi).
"""
import csv
import json
import os
import sys
import threading
import time
import traceback
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
sys.path.insert(0, VOL)

from favrin_config import carica, famiglie  # noqa: E402
from favrin_config.base import USCITE  # noqa: E402

PORTA = int(os.environ.get("FAVRIN_CONFIG_PORTA", "8798"))
PAGINA = os.path.join(QUI, "pagina.html")
REGISTRO = os.path.join(USCITE, "registro_demo.csv")
_lock = threading.Lock()


def _url(p):
    return "/file/" + urllib.parse.quote(os.path.basename(p)) if p else None


def _qui(p):
    """I file di una famiglia esterna possono stare altrove: se serve, li copia in uscite\\ per servirli."""
    if not p or not os.path.isfile(p):
        return None
    if os.path.dirname(os.path.abspath(p)) != os.path.abspath(USCITE):
        import shutil
        os.makedirs(USCITE, exist_ok=True)
        q = os.path.join(USCITE, os.path.basename(p))
        shutil.copyfile(p, q)
        return q
    return p


def _completa(r):
    """Chiavi che la pagina usa e che una famiglia esterna puo' non dare (png_fogli, csv, per_stato)."""
    if not r.get("png_fogli"):
        r["png_fogli"] = [r["png"]] if r.get("png") else []
    cop = r.setdefault("copertura", {})
    if "per_stato" not in cop:
        ps = {}
        for x in r.get("distinta") or []:
            ps[x.get("stato") or "?"] = ps.get(x.get("stato") or "?", 0) + 1
        cop["per_stato"] = ps
        cop.setdefault("righe", len(r.get("distinta") or []))
    if not r.get("csv") and r.get("distinta"):
        from favrin_config.comuni import csv_distinta as _csv
        nome = os.path.splitext(os.path.basename(r.get("dxf") or r.get("codice_macchina") or "configurazione"))[0]
        righe = [dict({"pos": "", "gruppo": "", "codice": "", "descrizione": "", "um": "", "qta": "", "prezzo": None, "importo": None,
                       "stato": "", "fonte": "", "fonte_prezzo": ""}, **x) for x in r["distinta"]]
        r["csv"] = _csv(os.path.join(USCITE, nome + "_distinta.csv"), righe)
    lis = r.setdefault("listino", {})
    lis.setdefault("righe", [])
    for x in lis["righe"]:
        x.setdefault("qta", 1)


def _registra(fam, par, r, secondi, compila=None):
    """Una riga per configurazione: secondi = tempo macchina; secondi_compilazione = dal primo campo toccato al clic (persona)."""
    os.makedirs(USCITE, exist_ok=True)
    if os.path.exists(REGISTRO):
        with open(REGISTRO, encoding="utf-8-sig") as f:
            if "secondi_compilazione" not in f.readline():       # registro della prima versione: lo mette da parte
                f.close()
                os.replace(REGISTRO, REGISTRO.replace(".csv", "_prima_versione.csv"))
    nuovo = not os.path.exists(REGISTRO)
    with open(REGISTRO, "a", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        if nuovo:
            w.writerow(["quando", "famiglia", "codice", "secondi", "secondi_compilazione", "costo_acquisto", "listino", "righe", "da_trovare", "parametri"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), fam, r.get("codice_macchina"), "%.1f" % secondi, "" if compila is None else compila,
                    r.get("costo_acquisto"),
                    (r.get("listino") or {}).get("totale"), (r.get("copertura") or {}).get("righe"), (r.get("copertura") or {}).get("da_trovare"),
                    json.dumps(par, ensure_ascii=False)])


class Gestore(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stdout.write("%s %s\n" % (time.strftime("%H:%M:%S"), fmt % args))

    def _manda(self, codice, corpo, tipo="application/json; charset=utf-8", extra=None):
        if isinstance(corpo, (dict, list)):
            corpo = json.dumps(corpo, ensure_ascii=False, default=str).encode("utf-8")
        elif isinstance(corpo, str):
            corpo = corpo.encode("utf-8")
        self.send_response(codice)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                with open(PAGINA, encoding="utf-8") as f:
                    return self._manda(200, f.read(), "text/html; charset=utf-8")
            if u.path == "/api/famiglie":
                return self._manda(200, famiglie())
            if u.path == "/api/parametri":
                m = carica(q.get("f", ["NU"])[0])
                return self._manda(200, {"sigla": m.SIGLA, "nome": m.NOME, "parametri": m.parametri()})
            if u.path.startswith("/file/"):
                nome = os.path.basename(urllib.parse.unquote(u.path[6:]))
                p = os.path.join(USCITE, nome)
                if not os.path.isfile(p):
                    return self._manda(404, {"errore": "file non trovato"})
                tipo = {".png": "image/png", ".dxf": "application/dxf", ".csv": "text/csv; charset=utf-8",
                        ".txt": "text/plain; charset=utf-8"}.get(os.path.splitext(p)[1].lower(), "application/octet-stream")
                extra = {} if tipo == "image/png" else {"Content-Disposition": 'attachment; filename="%s"' % nome}
                with open(p, "rb") as f:
                    return self._manda(200, f.read(), tipo, extra)
            return self._manda(404, {"errore": "pagina non trovata"})
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            return self._manda(500, {"errore": str(e)})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            dati = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            if u.path == "/api/configura":
                fam = dati.get("famiglia", "NU")
                par = dati.get("parametri", {})
                t0 = time.time()
                with _lock:
                    r = carica(fam).configura(par, uscite=USCITE)   # tutte le famiglie scrivono qui, cosi' la pagina trova i file
                sec = time.time() - t0
                r["secondi"] = round(sec, 1)
                _completa(r)
                r["url_dxf"] = _url(_qui(r.get("dxf")))
                r["url_csv"] = _url(_qui(r.get("csv")))
                r["url_png"] = [_url(_qui(x)) for x in r.get("png_fogli") or []]
                testo = os.path.join(USCITE, os.path.splitext(os.path.basename(r.get("dxf") or "configurazione"))[0] + "_testo.txt")
                with open(testo, "w", encoding="utf-8") as f:
                    f.write(r.get("testo_offerta") or "")
                r["url_testo"] = _url(testo)
                _registra(fam, par, r, sec, dati.get("secondi_compilazione"))
                return self._manda(200, r)
            return self._manda(404, {"errore": "azione non trovata"})
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            return self._manda(500, {"errore": "%s: %s" % (type(e).__name__, e)})


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORTA), Gestore)
    url = "http://127.0.0.1:%d/" % PORTA
    print("Configuratori Favrin su", url, "- per chiudere chiudere questa finestra")
    if "--senza-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    srv.serve_forever()


if __name__ == "__main__":
    main()
