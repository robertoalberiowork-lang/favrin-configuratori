@echo off
rem Prove automatiche del configuratore vasche FAVRIN_99 (circa 20 secondi). OK in fondo = tutto a posto.
cd /d "%~dp0_sorgente"
py -3 -I test_vs.py
pause
