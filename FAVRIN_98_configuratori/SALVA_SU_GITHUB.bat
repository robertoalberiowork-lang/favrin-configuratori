@echo off
rem Salva su GitHub (repository privato robertoalberiowork-lang/favrin-configuratori)
rem le cartelle 98, 99, 101, il listino 2026 e i due file di dati letti dai configuratori.
rem Cosa entra e cosa resta fuori: _github\configuratori.git\info\exclude (13/12/2026).
setlocal
set "GIT=C:\Program Files\Git\cmd\git.exe"
set "QUI=%~dp0"
set "GD=%QUI%_github\configuratori.git"
set "MSG=%*"
if "%MSG%"=="" set "MSG=Aggiornamento del %DATE%"
"%GIT%" --git-dir="%GD%" add -A
"%GIT%" --git-dir="%GD%" status --short
"%GIT%" --git-dir="%GD%" commit -m "%MSG%"
"%GIT%" --git-dir="%GD%" push
echo.
echo Fatto: https://github.com/robertoalberiowork-lang/favrin-configuratori
pause
