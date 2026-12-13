; Installatore dei Configuratori Favrin (13/12/2026). Si compila con prepara.ps1.
; Per utente, senza amministratore: nessuna finestra di permessi, niente servizi, niente avvio automatico.
#ifndef Versione
  #define Versione "2026.12.13"
#endif

[Setup]
AppId={{6B1E0C52-6F4E-4C1B-9E2A-FA5B1C2D9813}
AppName=Configuratori Favrin
AppVersion={#Versione}
AppVerName=Configuratori Favrin {#Versione}
AppPublisher=Favrin S.r.l.
DefaultDirName={localappdata}\Programs\Configuratori Favrin
PrivilegesRequired=lowest
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
DisableWelcomePage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=uscita
OutputBaseFilename=Configuratori_Favrin_{#Versione}
SetupIconFile=build\app\favrin.ico
UninstallDisplayIcon={app}\favrin.ico
UninstallDisplayName=Configuratori Favrin
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=no

[Languages]
Name: "it"; MessagesFile: "compiler:Languages\Italian.isl"

[Files]
Source: "build\app\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{userdesktop}\Configuratori Favrin"; Filename: "{app}\python\python.exe"; Parameters: """{app}\avvia.py"""; WorkingDir: "{app}"; IconFilename: "{app}\favrin.ico"
Name: "{userprograms}\Configuratori Favrin"; Filename: "{app}\python\python.exe"; Parameters: """{app}\avvia.py"""; WorkingDir: "{app}"; IconFilename: "{app}\favrin.ico"

[Run]
Filename: "{app}\python\python.exe"; Parameters: """{app}\avvia.py"""; WorkingDir: "{app}"; Description: "Apri i Configuratori Favrin"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
