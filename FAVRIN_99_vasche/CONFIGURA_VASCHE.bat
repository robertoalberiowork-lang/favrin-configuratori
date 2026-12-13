@echo off
rem Configuratore vasche VS e VSS (FAVRIN_99): apre la pagina http://127.0.0.1:8799
cd /d "%~dp0"
py -3 -I demo_vasche.py %*
pause
