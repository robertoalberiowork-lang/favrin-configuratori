# -*- coding: utf-8 -*-
"""Funzioni di uscita comuni alle famiglie: prezzo d'anagrafica di una riga, CSV della distinta, fogli di distinta nel disegno.

Copiate dal modulo NU il 15/11/2026, quando NU e COC sono passati a due chat diverse, perche' il modulo COC
non dipenda piu' da nu.py. Il modulo NU puo' usarle o tenere le sue: il risultato e' lo stesso.
"""
import csv

from . import anagrafica


def prezzo_anagrafica(cod):
    """(prezzo, fonte) di un codice Onda; senza prezzo dice perche'."""
    p, f = anagrafica.prezzo(cod)
    if p is None:
        if anagrafica.esiste(cod):
            return None, "in anagrafica senza prezzo (kit: prezzo nei componenti)"
        return None, "codice non trovato nelle stampe Onda"
    return p, f


def csv_distinta(path, righe):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["pos", "gruppo", "codice", "descrizione", "um", "qta", "prezzo", "importo", "stato", "fonte", "fonte_prezzo"])
        for r in righe:
            w.writerow([r["pos"], r["gruppo"], r["codice"], r["descrizione"], r["um"], str(r["qta"]).replace(".", ","),
                        "" if r["prezzo"] is None else ("%.2f" % r["prezzo"]).replace(".", ","),
                        "" if r["importo"] is None else ("%.2f" % r["importo"]).replace(".", ","), r["stato"], r["fonte"], r["fonte_prezzo"]])
    return path


def fogli_distinta(dis, righe, campi, per=50):
    return dis.distinta(righe, campi, per)
