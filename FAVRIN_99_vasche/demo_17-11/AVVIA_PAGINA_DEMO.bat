@echo off
rem Demo 17/11: la pagina del configuratore vasche (come CONFIGURA_VASCHE.bat), uscite in demo_17-11\pagina
cd /d "%~dp0"
py -3 -I avvia_pagina_demo.py %*
pause
