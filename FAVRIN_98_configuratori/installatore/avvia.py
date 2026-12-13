# -*- coding: utf-8 -*-
"""Avvio dei Configuratori Favrin installati (13/12/2026).

Lo lancia l'icona "Configuratori Favrin" col Python incorporato. Accende le due pagine
(coclee e NU e vasche su 8798, vasche anche su 8799), aspetta che rispondano e le apre nel browser.
Tutto resta su questo PC: niente internet, niente servizi di Windows, niente avvio automatico.
Per spegnere basta chiudere la finestra nera.
"""
import os
import socket
import subprocess
import sys
import time
import webbrowser

QUI = os.path.dirname(os.path.abspath(__file__))
FAV = os.path.join(QUI, "favrin")
PY = sys.executable
PAGINE = [
    ("Coclee, nastri NU e vasche", 8798, os.path.join(FAV, "FAVRIN_98_configuratori", "demo", "server.py")),
    ("Vasche VS e VSS", 8799, os.path.join(FAV, "FAVRIN_99_vasche", "demo_vasche.py")),
]
DOCUMENTI = os.path.join(os.path.expanduser("~"), "Documents", "Configuratori Favrin")
REGISTRO = os.path.join(os.environ.get("LOCALAPPDATA", QUI), "Configuratori Favrin", "registro")


def risponde(porta):
    try:
        with socket.create_connection(("127.0.0.1", porta), timeout=0.5):
            return True
    except OSError:
        return False


def main():
    os.system("title Configuratori Favrin")
    print("Configuratori Favrin")
    print("====================")
    os.makedirs(os.path.join(DOCUMENTI, "uscite"), exist_ok=True)
    os.makedirs(REGISTRO, exist_ok=True)
    amb = dict(os.environ)
    amb["FAVRIN_ARCHIVIO"] = FAV
    amb["FAVRIN_CONFIG_USCITE"] = os.path.join(DOCUMENTI, "uscite")
    amb["PYTHONIOENCODING"] = "utf-8"
    figli = []
    for nome, porta, script in PAGINE:
        if risponde(porta):
            print("%s: gia' acceso." % nome)
            continue
        log = open(os.path.join(REGISTRO, "pagina_%d.txt" % porta), "a", encoding="utf-8")
        log.write("\n--- avvio %s ---\n" % time.strftime("%d/%m/%Y %H:%M:%S"))
        log.flush()
        figli.append((nome, porta, subprocess.Popen([PY, script, "--senza-browser"], cwd=os.path.dirname(script),
                                                    env=amb, stdout=log, stderr=log)))
    print("Accensione in corso...")
    limite = time.time() + 90
    while time.time() < limite and not all(risponde(p) for _, p, _ in PAGINE):
        if any(f.poll() is not None for _, _, f in figli):
            break
        time.sleep(0.5)
    ok = True
    for nome, porta, _ in PAGINE:
        if risponde(porta):
            print("  %-28s http://127.0.0.1:%d" % (nome, porta))
        else:
            ok = False
            print("  %-28s NON PARTITA (registro: %s)" % (nome, os.path.join(REGISTRO, "pagina_%d.txt" % porta)))
    if not ok:
        input("\nQualcosa non e' partito. Premi Invio per chiudere.")
        for _, _, f in figli:
            f.terminate()
        return
    for _, porta, _ in PAGINE:
        webbrowser.open("http://127.0.0.1:%d" % porta)
    print("\nPagine aperte nel browser. Disegni e testi salvati in:")
    print("  " + os.path.join(DOCUMENTI, "uscite"))
    print("\nPER SPEGNERE CHIUDI QUESTA FINESTRA.")
    if not figli:
        time.sleep(4)
        return
    try:
        while all(f.poll() is None for _, _, f in figli):
            time.sleep(1)
        print("\nUna pagina si e' fermata (registro in %s)." % REGISTRO)
        input("Premi Invio per chiudere.")
    except KeyboardInterrupt:
        pass
    finally:
        for _, _, f in figli:
            if f.poll() is None:
                f.terminate()


if __name__ == "__main__":
    main()
