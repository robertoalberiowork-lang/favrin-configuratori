# -*- coding: utf-8 -*-
"""Configuratore vasche VS e VSS (FAVRIN_99).

Uso diretto: from vs_config import vs; vs.configura({...})
Dal registro della chat 98 (famiglie.txt, riga "VS ; FAVRIN_99_vasche ; vs_config") il pacchetto stesso espone
SIGLA, NOME, parametri() e configura().
"""
from .vs import SIGLA, NOME, parametri, configura  # noqa: F401
