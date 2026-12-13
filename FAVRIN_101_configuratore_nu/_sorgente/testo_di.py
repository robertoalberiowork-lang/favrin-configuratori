# -*- coding: utf-8 -*-
"""Scrive su file il testo indicizzato (volume 88) dei file il cui percorso contiene una delle stringhe date.

    py -3 -I _sorgente\\testo_di.py <uscita.txt> <pezzo di percorso> [<pezzo> ...]
"""
import os
import sqlite3
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(os.path.dirname(os.path.dirname(QUI)), "FAVRIN_88_indice_archivio", "dati", "testi.sqlite")

con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
with open(sys.argv[1], "w", encoding="utf-8") as out:
    for pezzo in sys.argv[2:]:
        for perc, testo in con.execute("SELECT d.percorso, t.testo FROM doc d JOIN testi t ON t.rowid = d.id WHERE d.percorso LIKE ?",
                                       ("%" + pezzo + "%",)):
            out.write("=" * 20 + " " + perc + "\n" + (testo or "") + "\n\n")
