# -*- coding: utf-8 -*-
"""Registro delle famiglie configurabili.

Le famiglie di questo pacchetto (NU, COC) sono moduli interni. Le famiglie fatte da altri volumi
(es. VS e VSS della chat 99) si aggiungono con una riga in famiglie.txt, senza toccare il codice:

    SIGLA ; cartella (relativa alla cartella favrin, o assoluta) ; nome del modulo

La cartella viene messa in sys.path e il modulo importato. Se la cartella non c'e', la famiglia si salta.
"""
import importlib
import os
import sys

from .base import ARCHIVIO, QUI

INTERNE = [("NU", "favrin_config.nu"), ("COC", "favrin_config.coc")]
FILE_ESTERNE = os.path.join(QUI, "famiglie.txt")


def _esterne():
    out = []
    if not os.path.exists(FILE_ESTERNE):
        return out
    with open(FILE_ESTERNE, encoding="utf-8-sig") as f:
        for riga in f:
            riga = riga.strip()
            if not riga or riga.startswith("#"):
                continue
            parti = [p.strip() for p in riga.split(";")]
            if len(parti) >= 3:
                out.append(tuple(parti[:3]))
    return out


def famiglie():
    """Elenco [{"sigla", "nome", "modulo", "disponibile", "errore"}]."""
    out = []
    for sigla, mod in INTERNE:
        out.append(_info(sigla, mod, None))
    for sigla, cartella, mod in _esterne():
        out.append(_info(sigla, mod, cartella))
    return out


def _info(sigla, mod, cartella):
    d = {"sigla": sigla, "modulo": mod, "cartella": cartella, "disponibile": False, "nome": sigla, "errore": ""}
    try:
        m = carica(sigla)
        d["nome"] = getattr(m, "NOME", sigla)
        d["disponibile"] = True
    except Exception as e:  # noqa: BLE001
        d["errore"] = str(e)
    return d


def carica(sigla):
    sigla = sigla.upper()
    if not any(s == sigla for s, _m in INTERNE):
        for s, cartella, mod in _esterne():
            if s.upper() == sigla:
                p = cartella if os.path.isabs(cartella) else os.path.join(ARCHIVIO, cartella)
                if not os.path.isdir(p):
                    raise ImportError("cartella non trovata: %s" % p)
                if p not in sys.path:
                    sys.path.insert(0, p)
                return importlib.import_module(mod)
        raise ImportError("famiglia non registrata: %s" % sigla)
    for s, mod in INTERNE:
        if s == sigla:
            return importlib.import_module(mod)
