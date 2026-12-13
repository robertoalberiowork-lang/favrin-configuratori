# Prepara l'installatore dei Configuratori Favrin (13/12/2026).
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File prepara.ps1 [-Versione 2026.12.13]
# Non scarica niente: usa scaricati\python-3.12.10-embed-amd64.zip (python.org, firmato PSF)
# e i pacchetti del kit del gestionale 102. Esce uscita\Configuratori_Favrin_<versione>.exe.
param([string]$Versione = (Get-Date -Format 'yyyy.MM.dd'))
$ErrorActionPreference = 'Stop'
$qui = $PSScriptRoot
$vol = Split-Path -Parent $qui                      # FAVRIN_98_configuratori
$fav = Split-Path -Parent $vol                      # favrin
$app = Join-Path $qui 'build\app'
$kit = Join-Path $fav 'FAVRIN_102_gestionale\installazione\pacchetti'
$zip = Join-Path $qui 'scaricati\python-3.12.10-embed-amd64.zip'
$iscc = Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe'

if (Test-Path $app) { Remove-Item $app -Recurse -Force }
New-Item -ItemType Directory -Force $app | Out-Null

# 1. Python incorporato, isolato dal resto del PC
Expand-Archive $zip (Join-Path $app 'python')
$pth = Join-Path $app 'python\python312._pth'
Set-Content $pth -Encoding ascii -Value @('python312.zip', '.', 'Lib\site-packages', 'import site')
& py -3.12 -m pip install -q --disable-pip-version-check --no-index --find-links $kit --target (Join-Path $app 'python\Lib\site-packages') openpyxl ezdxf numpy pillow matplotlib
if ($LASTEXITCODE) { throw 'pacchetti non installati' }

# 2. Solo i file che servono a far girare le pagine
function Copia($da, $a, [string[]]$escludiCartelle = @()) {
    $x = @('/E', '/NFL', '/NDL', '/NJH', '/NJS', '/NP', '/XD', '__pycache__') + $escludiCartelle + @('/XF', '*.pyc', '~$*')
    robocopy (Join-Path $fav $da) (Join-Path $app "favrin\$a") @x | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "copia non riuscita: $da" }
}
Copia 'FAVRIN_98_configuratori\favrin_config' 'FAVRIN_98_configuratori\favrin_config'
Copia 'FAVRIN_98_configuratori\demo' 'FAVRIN_98_configuratori\demo'
Copia 'FAVRIN_99_vasche\vs_config' 'FAVRIN_99_vasche\vs_config'
Copia 'FAVRIN_99_vasche\dati' 'FAVRIN_99_vasche\dati'
foreach ($f in @('FAVRIN_99_vasche\demo_vasche.py', 'FAVRIN_99_vasche\regole_VS.xlsx',
                 'LISTINI\Listino_2026\Listino Enologia 2026.xlsx',
                 'FAVRIN_90_ufficio_tecnico\risultati\onda_distinte_righe.csv',
                 'FAVRIN_92_redesign_materiali\dati\commesse_righe.csv')) {
    $d = Join-Path $app "favrin\$f"
    New-Item -ItemType Directory -Force (Split-Path $d) | Out-Null
    Copy-Item -LiteralPath (Join-Path $fav $f) $d
}
New-Item -ItemType Directory -Force (Join-Path $app 'favrin\FAVRIN_99_vasche\uscite') | Out-Null
Copy-Item (Join-Path $qui 'avvia.py') $app
Copy-Item (Join-Path $qui 'favrin.ico') $app

# 3. Prova veloce col Python incorporato, prima di impacchettare
$prova = Join-Path $env:TEMP ('prova_conf_' + [guid]::NewGuid().ToString('N'))
$env:FAVRIN_CONFIG_USCITE = $prova
& (Join-Path $app 'python\python.exe') (Join-Path $qui 'prova_pacchetto.py') (Join-Path $app 'favrin')
$esito = $LASTEXITCODE
Remove-Item Env:FAVRIN_CONFIG_USCITE
Remove-Item $prova -Recurse -Force -ErrorAction SilentlyContinue
if ($esito) { throw 'prova del pacchetto non riuscita' }

# 4. Installatore
& $iscc /Q "/DVersione=$Versione" (Join-Path $qui 'configuratori.iss')
if ($LASTEXITCODE) { throw 'Inno Setup non riuscito' }
Get-ChildItem (Join-Path $qui 'uscita') -Filter "Configuratori_Favrin_$Versione.exe" | ForEach-Object { '{0}  {1:N0} MB' -f $_.FullName, ($_.Length / 1MB) }
