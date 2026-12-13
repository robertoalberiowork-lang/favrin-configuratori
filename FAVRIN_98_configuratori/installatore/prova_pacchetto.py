# -*- coding: utf-8 -*-
"""Prova del pacchetto: col Python incorporato configura i tre casi veri e controlla DXF e PNG.
Uso: python.exe prova_pacchetto.py <cartella favrin del pacchetto>"""
import os
import sys

FAV = sys.argv[1]
os.environ["FAVRIN_ARCHIVIO"] = FAV
sys.path.insert(0, os.path.join(FAV, "FAVRIN_98_configuratori"))
sys.path.insert(0, os.path.join(FAV, "FAVRIN_99_vasche"))
from favrin_config import carica  # noqa: E402
from vs_config import vs  # noqa: E402

esito = 0
casi = [("COC", {"SEZIONE": "U400_300", "L": 6000, "TIPO": "trasportatore"}),
        ("NU", {"W": 500, "I": 5000, "PROBOSCIDE": True}),
        ("NU", {"W": 500, "I": 4500, "QUADRO": "nessuno"})]
for fam, p in casi:
    r = carica(fam).configura(p)
    ok = bool(r.get("dxf")) and r["listino"]["totale"] > 0
    print(fam, p, "listino", r["listino"]["totale"], "dxf", bool(r.get("dxf")), "OK" if ok else "ERRORE")
    esito |= not ok
r = vs.configura({"SEZIONE": "S04", "L": 7000, "B": 3000}, uscite=os.environ.get("FAVRIN_CONFIG_USCITE"))
ok = bool(r.get("png")) and os.path.exists(r["png"]) and bool(r.get("dxf"))
print("VS S04 prezzo", r["prezzo"]["valore"], "png", bool(r.get("png")), "OK" if ok else "ERRORE")
esito |= not ok
sys.exit(1 if esito else 0)
