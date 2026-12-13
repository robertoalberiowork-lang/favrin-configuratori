# Configuratori coclee (98), nastri NU (101), vasche (99): stato unico

Aperto il 13/12/2026 dalla chat "Configuratori: punto e uso da parte di Alessandro", su richiesta di Roberto (13/12: «lanciamo una chat dedicata ai configuratori»). Interno per Roberto. Si legge per primo quando si riprendono i configuratori; i volumi 98, 99, 101 restano la fonte dei numeri.
Cartella del progetto: `C:\Users\rober\Desktop\DOCS DA USB\favrin`. I percorsi partono da lì.

## 1. Dove sono

| Famiglia | Codice | Pagina | Volume con i numeri |
|---|---|---|---|
| Coclee COC | `FAVRIN_98_configuratori\favrin_config\coc.py`, `regole\regole_COC.xlsx` | `FAVRIN_98_configuratori\CONFIGURA.bat`, 127.0.0.1:8798 (NU, COC e VS insieme) | `FAVRIN_98_Configuratori_NU_e_coclee.md`, parte 3 |
| Nastri NU | `FAVRIN_98_configuratori\favrin_config\nu.py`, `regole\regole_NU.xlsx` | la stessa 8798 | `FAVRIN_101_Configuratore_NU.md` |
| Vasche VS e VSS | `FAVRIN_99_vasche\vs_config\`, `regole_VS.xlsx` | `FAVRIN_99_vasche\CONFIGURA_VASCHE.bat`, 127.0.0.1:8799 (anche dentro la 8798) | `FAVRIN_99_Configuratore_vasche.md` |
| NLA | solo il disegno del 2024, nessuna regola | nessuna | `FAVRIN_96_Configuratori_NLA_e_NU.md` |

Demo statiche del 16/11 (casi veri, immagini dentro il file): `FAVRIN_98_configuratori\demo_17-11\DEMO_COCLEE.html`, `FAVRIN_101_configuratore_nu\demo_17-11\DEMO_NU.html`, `FAVRIN_99_vasche\demo_17-11\DEMO_VASCHE.html`. Riassunti delle chat di allora in `FAVRIN_130_riassunti_chat\`. Copia dei motori nel gestionale: `FAVRIN_102_gestionale`, voce E1 al 90%.

Codice e regole fermi dal 15/11/2026 (demo del 16/11). Fasi 2-7 di tutti e tre mai fatte.

## 2. Prova sul PC del 13/12/2026 (verificato)

Fatta senza toccare codice né regole. Browser non usato: pagine e calcoli chiamati da script (`scratchpad\prova_casi.py`, temporaneo).

- Test automatici: COC 16 su 16, NU 13 su 13, VS 15 su 15. Python 3.14.8; openpyxl 3.1.5, ezdxf 1.4.5, numpy 2.4.1, Pillow 12.3.0, matplotlib 3.11.2.
- Le due pagine partono e rispondono (8798 e 8799). La 8798 vede le tre famiglie, VS compresa.
- Un caso vero per famiglia, rifatto oggi con gli stessi dati della demo del 16/11: numeri identici.

| Caso | Tempo | Configuratore | Vero (dai file della demo) |
|---|---|---|---|
| NU 354-24 Enolazio 500x7000 | 5,4 s | listino 11.620, acquisti 3.647,96, 88 righe (5 da trovare) | listino 11.620; prezzo intermediario 8.330 contro 8.300 (+0,4%); altezze +1,3% e +1,7%; materiali commessa 8938: 3.545 |
| COC 016-26 Greenmac, V ø400 L 7500 | 1,2 s | listino 21.010, acquisti 4.111,78, 20 righe (2 da trovare) | netto 14.707 contro 14.900 (-1,3%); kW e supporti uguali |
| VS 081_26 Tecno Pi, VSS S04 7000x3000 | 6,9 s | prezzo proposto 28.590, costo 17.050 | offerta 27.800 (+2,8%); a cieco 30.910 (+11,2%) |

Il 28.590 della pagina vasche è più vicino al vero perché la pagina mette tra le "offerte simili" anche l'offerta che si sta rifacendo (difetto visto dalla chat demo del 16/11). Il dato onesto è il 30.910.

File scritti dalla prova: uscite della 8798 nello scratchpad; due file `VSS-7000-3000-2400_1600_prova.*` in `FAVRIN_99_vasche\uscite\`, tolti subito.

## 3. Scarto sulle prove a ritroso (dai volumi, non rifatte oggi)

| Famiglia | Prezzo | Altro |
|---|---|---|
| Coclee | 10,1% mediano su 503 voci 2024-2026 (12,3% con kW, supporti e tronconi scelti dal programma) | potenza uguale 54%, entro un gradino 86%; supporti 81%; tronconi 90%; distinta: 42% dei componenti principali |
| NU | 6,5% mediano senza il cliente (315 voci) | potenza 74%; NU 500 acquisti a 0,89 dei materiali veri su 82 commesse; NU 300 a 0,47 e NU 700 a 0,75: costo non affidabile; ore sbagliate del 43% |
| Vasche | 10,2% su 115 VSS (stimatore 89: 7,8%); bicoclea 3,4% | costo 7,3% su 16 consuntivi; distinta 82% dei codici su 39 stampe |

Nessuno dei tre è più preciso dello stimatore 89 sul prezzo. Il valore in più è la distinta, il costo, il disegno e il testo in pochi secondi.

## 4. Cosa manca

- **Kit NU 300 e 700:** codici non presenti in 401 stampe Onda, 1.894 disegni, 18.129 documenti (101). Si chiedono all'ufficio tecnico (Paolo).
- **Distinta COC:** 42% dei componenti principali; carpenterie senza codice (C07); gruppo di comando standard (C01). Braccio di reazione corretto il 13/12 (punto 8).
- **Domande, nessuna inviata:** `FAVRIN_98_configuratori\FAVRIN_98_Domande_disegnatori.xlsx` (D01-D07 NU, C01-C08 coclee); N01-N09 nel volume 101; D1-D7 ai disegnatori e A1-A3 ad Alessandro nel volume 99.
- **Dati negati sul server:** `Uff_Tecn`, `LAVORI IN ORDINE`, `Costi Materiali`, `A TABELLE\STORICO PROGETTI.xlsx`, `SCHEDE TECNICHE`. Offerte 2013-2020 mai copiate (fase 2, VPN).
- **Difetti ancora aperti:** nessuno dei sei visti nella demo del 16/11 (corretti il 13/12, punto 8). Restano le domande all'ufficio tecnico (proboscide N10, senza quadro, C01, C07).
- Difetti delle vasche e dei testi: corretti il 13/12, punto 8.
- Testi d'offerta generati mai riletti da Roberto.
- La copia dei motori nel gestionale 102 è del 16/11: non ha le correzioni del 13/12 (`manage.py aggiorna_motori` per allinearla, non lanciato).

## 5. Perché i link non andavano al Teams

Verificato sui file: il 17/11 i configuratori non sono stati mostrati in call («Non ho avuto tempo di fargli vedere i configuratori», Roberto). Dopo la call è partito lo zip `FAVRIN_103_punto_call\per_alessandro\FAVRIN_configuratori.zip`: un pptx di tre slide con pulsanti che aprono le tre demo HTML con indirizzo relativo (`demo/DEMO_...html`). Memoria favrin-114: Alessandro ha visto le pagine ma i link non si aprono, Roberto sospetta il cellulare.

Dedotto: i pulsanti funzionano solo dalla cartella estratta su un PC. Dal cellulare, o aprendo il pptx dentro lo zip senza estrarlo, il file `demo\...` non c'è e il link cade. In più quelle erano demo statiche: il configuratore vero gira solo dove ci sono Python e le cartelle, su 127.0.0.1, e nessun link mandato per mail può aprirlo.

## 6. Portarlo sul PC di Alessandro (21-23/12): cosa serve

- Cartelle con la stessa struttura: `FAVRIN_98_configuratori` (63 MB), `FAVRIN_99_vasche` (7 MB), `LISTINI\Listino_2026` (7 MB). Il codice cerca il listino in `..\LISTINI\Listino_2026\Listino Enologia 2026.xlsx` rispetto al volume (variabile `FAVRIN_ARCHIVIO` per cambiarlo).
- Python 3 con openpyxl, ezdxf, numpy, Pillow, matplotlib. Senza internet servono i pacchetti scaricati prima (il 102 lo fa per Python 3.12 in `FAVRIN_102_gestionale\installazione\pacchetti\`).
- Mai provato su un PC pulito. Le scelte (dal PC di Roberto o installato da Alessandro, quali difetti correggere prima, quali domande portare) sono di Roberto.

## 8. Correzioni del 13/12/2026 (Roberto: «correggi i difetti delle vasche e dei testi generati»)

Verificato con i test, la prova a ritroso rifatta e le due pagine vere.

| Difetto | Correzione | File | Esito |
|---|---|---|---|
| Vasche: l'offerta che si rifà entra tra le simili | se il numero d'offerta è scritto, quell'offerta e le successive non entrano (come nella prova a ritroso); se non è scritto e tra le simili c'è un'offerta con stesse misure e stesso costo, esce un avviso | `FAVRIN_99_vasche\vs_config\vs.py` | 081_26 col numero: 28.360 (vero 27.800, +2,0%) |
| Vasche: il prezzo cambiava con la grafia del cliente | il nome si riduce alle lettere senza forma societaria e indirizzo; stesso cliente se un nome contiene l'altro | `vs.py` | "Tecno Pi", "TECNOPI S.R.L.", "Tecnopi srl": stesso prezzo |
| Vasche: menu Sezione con due note dell'Excel | entrano solo le righe con le misure | `vs.py` | 14 sezioni più "libera" |
| VSA e VSB: prezzo proposto = listino lordo | prezzo proposto dalle offerte simili, come le VSS; listino lordo scritto accanto; se non ci sono offerte simili resta il listino | `vs.py` | VSB L4000 132_25: 11.820 (vero 11.900); listino lordo 16.250 |
| Testi: 400 V | 380 V, come in 10.002 testi d'archivio contro 877 | foglio Testo di `favrin_config\regole\regole_COC.xlsx`, `_sorgente\03_regole_coc.py`, pompa a lobi in `vs.py` | nessun "400 V" nei testi |
| Testi: "trasportatore" per un elevatore | **non corretto, non è un difetto:** «Trasportatore realizzato in unico troncone» è la frase di tutte le 211 offerte d'elevatore in archivio, 086-25 compresa | | |

- Prova a ritroso vasche rifatta: prezzo VSS 10,1% su 115 (prima 10,2%), costo 7,3% invariato.
- Test: vasche 20 su 20 (5 nuovi in `FAVRIN_99_vasche\_sorgente\test_vs.py`), coclee 16 su 16, NU 13 su 13.
- La scelta sul prezzo VSA e VSB è di Claude: si torna al listino lordo cambiando tre righe in `vs.py` (cercare «13/12»).
- Prima apertura della pagina 8799: il primo calcolo ha preso 40 secondi, perché ricalcola le 891 offerte simili; i successivi 6-7.
- Copia del foglio COC prima della modifica: `scratchpad\regole_COC_prima.xlsx` (temporanea).

### NU, stesso giorno (Roberto: «correggi anche proboscide e senza quadro del NU»)

| Difetto | Correzione | Esito |
|---|---|---|
| Proboscide solo a listino | riga di distinta "da trovare" (nessun codice in anagrafica Onda: domanda nuova N10) e riga di testo «Proboscide di scarico in PVC» (frase dell'archivio) | 374-26: listino 11.695 come il vero, proboscide in distinta e nel testo |
| Manca "senza quadro" | scelta nuova del campo Quadro: tolte la voce quadro a listino (400) e le righe quadro, kit quadro, staffa, passacavi, tubo D.20; testo con «Dichiarazione di incorporazione per quasi macchina (senza impianto elettrico)» (1.113 offerte NU) al posto di «Documentazione C.E.» | 500x4500: listino 9.370 invece di 9.770 |

- File: `favrin_config\nu.py`; generatore `FAVRIN_101_configuratore_nu\_sorgente\10_regole_nu.py`, poi `regole_NU.xlsx` rigenerato con `--forza` e confrontato cella per cella con la copia di prima (`scratchpad\regole_NU_prima.xlsx`): cambiano solo 6 condizioni del gruppo Quadro, 1 riga di distinta, 3 righe di testo.
- Dedotto, da confermare con l'ufficio tecnico: che senza quadro escano anche kit quadro, staffa, passacavi e tubo D.20 (la 365-26 dice solo «senza impianto elettrico»).
- Caso vero 365-26 Enoveneta (500x5000, tramoggia ribaltabile, 1,5 kW, senza quadro): prezzo intermediario 8.020 contro 9.500 venduto (-15,6%). Prima non si poteva configurare.
- Test NU 15 su 15 (2 nuovi), coclee 16 su 16.

### Coclee, stesso giorno (Roberto: «correggi anche braccio di reazione e misure canala delle coclee»)

| Difetto | Correzione | Esito |
|---|---|---|
| Braccio di reazione senza codice | nelle stampe Onda il braccio c'è solo coi riduttori B083, B103, B123 (MR-B083-BR, MR-B103-BR, MR-B123-BR); con gli epicicloidali STM non c'è mai (360_22, 136-26, 097_21, 697_23): la riga ora esce solo se il riduttore ha il braccio. Riga S102 7,5 kW: MR-B103-BR, come nella stampa 077-25 | 086-25 e 016-26: MR-B123-BR 52,50 confermato; 002-25 pos. K (STM 18,5 kW): nessuna riga vuota |
| Misure canala nel testo | lettore delle offerte corretto (non leggeva «Larghezza max. interno canala»: le V finivano tra le U, 46 voci V e bicoclea diventano 145). Misure del testo prese dalle più frequenti in 1.702 voci COC 2017-2026: U500 670x690 (era 690x780), V300 e V400 1250x1000 (erano 1414 e 1408). Campi nuovi «Larghezza/Altezza max canala nel testo» per scrivere la misura a mano (0 = foglio) | 016-26 con 2000x1000 scritto: testo uguale all'offerta |

- File: `favrin_config\coc.py`, `prove\leggi_offerte_coc.py`, generatore `_sorgente\03_regole_coc.py`, poi `regole_COC.xlsx` rigenerato con `--forza` e confrontato con la copia di prima (`scratchpad\regole_COC_prima_braccio.xlsx`): cambiano solo 3 righe Canale, 1 riga Motori, 1 riga Distinta.
- Prova a ritroso rifatta (`prove\prova_coc.py`): errore mediano prezzo netto 10,1% -> 9,1%, entro 10% da 50% a 54%. Copertura distinte 19% -> 18% (insieme di stampe lette diverso col nuovo lettore). Test coclee 16 su 16.
- Non verificato: le bicoclea restano con le misure di prima (casi troppo sparsi per una misura tipo; vanno scritte a mano).

## 7. Diario

- 13/12/2026: letti CLAUDE.md, regole gravi della memoria, `FAVRIN_00_Stato_progetto.md`, riassunti 98, 101, 99, demo coclee, demo NU, demo vasche, punto call 17/11, testa del 96, voce E1 del 102, promemoria 114. Prova sul PC del punto 2. Punto dato a Roberto in chat. Nessun testo ad Alessandro.
- 13/12/2026, dopo: corretti i difetti delle vasche e la tensione nei testi (punto 8). "Trasportatore" lasciato: è la frase dell'archivio.
- 13/12/2026, dopo: NU proboscide e senza quadro; coclee braccio di reazione e misure canala (punto 8). Copia dei motori nel gestionale 102 non aggiornata. Roberto propone di caricare tutto su GitHub: in attesa della sua decisione (dati Favrin dentro la cartella, vedi risposta in chat).
- 13/12/2026, dopo: Roberto: «Nessuno guarda il mio GitHub, inizia a caricarlo con tutte le informazioni, visibile solo a me». Sul PC mancano git e GitHub CLI: serve il sì a installarli con winget e l'accesso a GitHub fatto da Roberto. Repository previsto: privato, cartelle 98, 99, 101 e `LISTINI\Listino_2026` (circa 130 MB, file più grande 20 MB), con la cartella git fuori dalla radice di `favrin` per non trasformare tutta la cartella in un repository. Lanciate tre chat con Codex sulla resa grafica: pagina web [codex-pagina-config], disegni COC e NU [codex-disegni-coc-nu], disegni vasche [codex-disegni-vasche].
