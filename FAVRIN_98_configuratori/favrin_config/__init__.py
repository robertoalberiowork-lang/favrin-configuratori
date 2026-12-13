# -*- coding: utf-8 -*-
"""favrin_config: configuratori di macchina Favrin come moduli del sistema unico (FAVRIN_98).

Una famiglia e' un modulo con:
    SIGLA, NOME
    parametri() -> list[dict]           campi con valori ammessi e predefiniti
    configura(param, uscite=None) -> dict   distinta, costi, ore, listino, DXF, PNG, testo d'offerta

Le regole stanno in Excel (cartella regole\\), modificabili dall'ufficio tecnico senza toccare il codice.
Python puro: openpyxl, ezdxf, numpy, PIL. Nessun legame con Django: il sistema unico li importa cosi' come sono.

    import favrin_config
    fam = favrin_config.carica("NU")
    ris = fam.configura({"W": 500, "I": 4500})
"""
from .registro import famiglie, carica  # noqa: F401

VERSIONE = "1.0 (15/11/2026)"
