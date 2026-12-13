# -*- coding: utf-8 -*-
"""Avvia la stessa pagina di CONFIGURA_VASCHE.bat (demo_vasche.py, 127.0.0.1:8799) ma con DXF e PNG
salvati in demo_17-11\\pagina invece che in uscite. Il codice del configuratore non cambia."""
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
sys.path.insert(0, BASE)
import demo_vasche  # noqa: E402

demo_vasche.vs.USCITE = os.path.join(QUI, "pagina")
os.makedirs(demo_vasche.vs.USCITE, exist_ok=True)

if __name__ == "__main__":
    demo_vasche.main()
