@echo off
rem FAVRIN_99: rifa' regole, chiusura sul 2024, taratura e prova a ritroso, poi le prove automatiche (circa 3 minuti).
rem Le righe del foglio Regole con stato "corretto a mano" si conservano.
cd /d "%~dp0"
py -3 -I 02_regole.py || goto errore
py -3 -I 06_chiudi_regole.py || goto errore
py -3 -I 03_prova.py --scrivi || goto errore
py -3 -I test_vs.py || goto errore
echo.
echo Tutto rifatto. Risultati in ..\dati\prova_riepilogo.txt e ..\dati\chiusura_regole.txt
pause
exit /b 0
:errore
echo.
echo Qualcosa non e' andato: leggere il messaggio sopra.
pause
exit /b 1
