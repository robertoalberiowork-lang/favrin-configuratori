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

### Resa grafica disegni COC e NU (Codex)

Fatta da Codex (gpt-6.2-sol, impegno alto, due giri), controllata e installata da Claude il 13/12. Toccate solo le funzioni di disegno: `favrin_config\foglio.py`, `comuni.fogli_distinta`, in `coc.py` `disegna`, `_foglio_vista`, `_sezione`, in `nu.py` `_foglio_solidworks`, `_foglio_quotato`, `_foglio_distinta` (controllato sul codice: il resto dei moduli è identico).

- Cosa cambia: cartiglio nuovo a griglia allineata, titoli delle viste con la scala, viste più grandi e bilanciate, quote con richiami e archi d'angolo (anche le due inclinazioni del NU), tabelle con margini e numeri a destra, prezzi in distinta con due decimali, testi non più troncati. DXF R2018: font Arial TTF, spessori sui layer, CENTER e DASHED in mm di carta, layer tutti colore 7 (i colori di prima non ci sono più: scelta di Codex). Scale nuove: U400 1:50 e sezione 1:5, V400G 1:35 e 1:20, B400 1:30 e 1:25, NU 1:35. Foglio 1 NU 420x362 (la tavola SolidWorks è alta 301 mm: in A3 si stampa ridotta).
- Verificato: stesse misure e stessi valori nei DXF prima/dopo (cambiano solo i numeri di scala), anche sui tre casi veri 086-25, 016-26, 374-26 col configuratore vero; audit DXF a zero errori; test COC 16 su 16, NU 15 su 15.
- Non verificato: apertura in AutoCAD LT vero (solo ezdxf); la pagina 8798 già accesa mostra i disegni nuovi solo dopo il riavvio.
- Cartella: `_codex\disegni_coc_nu\` (richiesta in `_codex\disegni_coc_nu_richiesta.md`; fogli `prima\` e `dopo\` senza cliente, offerta e prezzi; `genera.py`, `confronta_dxf.py`). Copie dei file di prima: `_codex\disegni_coc_nu_originali\`. Codex non ha visto prezzi, clienti né la tavola SolidWorks vera (segnaposto).
- Visto e non toccato: la sezione della bicoclea B400 ha canala 2370x1245 nel foglio Canale e il disegno la mostra con pareti strette e coperchio largo (era così anche prima).

### Resa grafica pagina (Codex)

Fatta da Codex (gpt-6.2-sol, impegno alto, un giro), controllata e installata da Claude il 13/12. Toccati solo `demo\pagina.html` (8798) e, in `FAVRIN_99_vasche\demo_vasche.py` (8799), la costante `CSS`, l'HTML di `modulo()`, `risultato()`, `pagina()` e una costante nuova `ILLUSTRAZIONE_VASCA`.

- Cosa cambia: testata scura con illustrazione piccola della famiglia; modulo che scorre da solo con Configura sempre visibile; cifre principali in riquadri (listino e prezzo proposto in evidenza); tabelle con numeri a destra e intestazioni ferme; pulsante «Stampa» (unica parola nuova). In stampa esce solo il risultato: tutte e quattro le schede, un foglio di disegno per pagina, distinta intera (prima uscivano il modulo e 6 righe di distinta).
- Illustrazioni: fatte con la generazione d'immagini di Codex (`image_generation`, attiva), dalle foto del sito in `FAVRIN_33_deck_sorgente\foto\` (COC_2 e COC_3, NU, VSS e VSA_VSB_2). Guardate da Claude accanto alle foto: stessa vista e stessi pezzi. Incorporate nelle pagine (base64); i file in `_codex\pagina\illustrazioni\`.
- Verificato: stessi id, chiamate `/api/...`, nomi dei campi e testi (confronto file contro file; logica Python di `demo_vasche.py` uguale a parte le stringhe); testo visibile del risultato identico, numeri compresi, sui casi 086-25, 374-26, 081_26 in tutte le schede della 8798 e nella 8799; test COC 16 su 16, NU 15 su 15, VS 20 su 20.
- Non verificato: altre larghezze oltre 1366 px; stampa da Chrome vero (provata solo come PDF da Chrome senza finestra). Codex non ha potuto vedere le pagine (Chrome non partiva nella sua sandbox): le ha viste solo Claude.
- Cartella: `_codex\pagina\` (richiesta in `_codex\pagina_richiesta.md`, risposta in `_codex\pagina_risposta.md`, impronte dei file di prima in `_codex\pagina_impronte_prima.txt`; copie dei file di prima in `_codex\pagina\originali\`; schermate e PDF di stampa in `_codex\pagina\prima_dopo\`). Codex ha avuto solo codice della pagina, schermate con costi, clienti e numeri d'offerta nascosti, e le foto del sito.
- Le prove hanno scritto 71 righe in `uscite\registro_demo.csv` (13/12 dalle 16:17 alle 16:51): non sono tempi di persone.

### Resa grafica disegni vasche (Codex)

Codex (gpt-6.2-sol, impegno alto) ha riscritto `FAVRIN_99_vasche\vs_config\disegno_vs.py`. Claude ha controllato il risultato e corretto due cose. Nient'altro toccato (`vs.py`, dati e pagina no). Lavoro in `FAVRIN_99_vasche\_codex\`: richiesta `disegni_richiesta.md`, risposta `disegni_risposta.md`, originale `disegno_vs_originale.py`, casi `genera_casi.py`, prima e dopo dei tre casi (VSS S04 7000x3000, VSA L4000, VSB L4000) in `disegni\prima\` e `disegni\dopo\`. A Codex sono andati solo il codice di disegno e i dati d'ingresso dei tre casi, senza prezzi, cliente e numero d'offerta. Nella sua sandbox Python non partiva: tutti i controlli li ha fatti Claude.

- Cosa cambia: tavola A3 con cornice, cartiglio grande (stessi 8 attributi), viste allineate sulla linea di terra, scritte con richiamo e senza sovrapposizioni, dati e distinta in tabelle. La distinta mostra tutte le righe fino a 96 (prima circa 57, con descrizioni troncate a 44 caratteri). Stile di quota `FAVRIN` con `dimscale` = scala. Spessori sui layer (0,50 contorni, 0,18 quote e assi, 0,70 cornice). Caratteri Arial. PNG a 200 dpi, circa 7 s a caso.
- Verificato, numeri: le 6 quote di ogni caso sono uguali per testo e per misura vera. Ora le quote scrivono `<>`, cioè la misura la calcola AutoCAD (prima il numero era forzato nel testo), e infatti in un confronto a testo le quote "perdono" un numero. Cartiglio uguale. I numeri in più vengono dalle descrizioni intere della distinta. Script: `_codex\disegni\controlla_numeri.py`.
- Verificato, geometria: raggi e lunghezze di tutti gli elementi della macchina uguali prima e dopo (`_codex\controlla_geometria.py`); due elementi spostati sul layer nuovo DETTAGLI. DXF R2018, audit ezdxf senza errori, solo entità standard, nessun proxy.
- Correzioni di Claude: (1) Codex aveva messo tutti i layer in colore 7: ripristinati i colori di prima (quote 1, assi 4, nascoste 8, sezione 3, cornice e cartiglio 5), che in AutoCAD servono anche per le penne di stampa. (2) Oltre 96 righe la nota «altre N righe» finiva sopra il titolo della distinta: ora sta sotto «(generata dalle regole, da verificare)».
- Provati anche una bicoclea con sponda idraulica (L8000), una vasca lunga 12 m (scala 1:75, 97 righe) e una corta senza chiusino: fogli puliti.
- Test vasche 20 su 20. `uscite\`: tolti i due file di prova `..._081_26` del 13/12; restano le due demo del 15/11.
- Non verificato: apertura e stampa in AutoCAD LT (non c'è sul PC di Roberto). Dedotto: dovrebbe andare, perché ci sono solo entità standard e caratteri Arial. La tavola è nello spazio modello, quindi si stampa su A3 alla scala scritta nel cartiglio.
- Visto di passaggio, fuori da questo lavoro: nella distinta della VSB L4000 esce «KIT CANCELLO MANUALE VS L=6000» e nella VSS 12 m «CANCELLO VS L=7000». Sono le regole della distinta (`regole_VS.xlsx`), non il disegno.

## 7. Diario

- 13/12/2026: letti CLAUDE.md, regole gravi della memoria, `FAVRIN_00_Stato_progetto.md`, riassunti 98, 101, 99, demo coclee, demo NU, demo vasche, punto call 17/11, testa del 96, voce E1 del 102, promemoria 114. Prova sul PC del punto 2. Punto dato a Roberto in chat. Nessun testo ad Alessandro.
- 13/12/2026, dopo: corretti i difetti delle vasche e la tensione nei testi (punto 8). "Trasportatore" lasciato: è la frase dell'archivio.
- 13/12/2026, dopo: NU proboscide e senza quadro; coclee braccio di reazione e misure canala (punto 8). Copia dei motori nel gestionale 102 non aggiornata. Roberto propone di caricare tutto su GitHub: in attesa della sua decisione (dati Favrin dentro la cartella, vedi risposta in chat).
- 13/12/2026, dopo: Roberto: «Nessuno guarda il mio GitHub, inizia a caricarlo con tutte le informazioni, visibile solo a me». Sul PC mancano git e GitHub CLI: serve il sì a installarli con winget e l'accesso a GitHub fatto da Roberto. Repository previsto: privato, cartelle 98, 99, 101 e `LISTINI\Listino_2026` (circa 130 MB, file più grande 20 MB), con la cartella git fuori dalla radice di `favrin` per non trasformare tutta la cartella in un repository. Lanciate tre chat con Codex sulla resa grafica: pagina web [codex-pagina-config], disegni COC e NU [codex-disegni-coc-nu], disegni vasche [codex-disegni-vasche].
- 13/12/2026, dopo: installati Git 2.56.1 e GitHub CLI 2.106.1 (sì di Roberto in chat: «sì, installali»); accesso a GitHub fatto da Roberto (account robertoalberiowork-lang). Repository **privato** https://github.com/robertoalberiowork-lang/favrin-configuratori, ramo `main`: 366 file (98, 99, 101, `LISTINI\Listino_2026`, `onda_distinte_righe.csv` del 90, `commesse_righe.csv` del 92). La cartella git è `FAVRIN_98_configuratori\_github\configuratori.git` (la radice di `favrin` non è un repository); cosa entra è in `info\exclude`. Fuori le cartelle `_codex` finché le chat Codex lavorano. Per salvare una versione nuova: doppio clic su `FAVRIN_98_configuratori\SALVA_SU_GITHUB.bat`. Domande aperte come segnalazioni (issues) 1-7 sul repository.
- 13/12/2026, dopo (Roberto, riportato dalla chat del punto call: «manda avanti tutto, sblocca tutte le chat»):
  - chat vasche ripresa per finire i controlli sul disegno nuovo (numeri 5739, 8216 ecc. nel DXF: quote nuove o formato).
  - **Bicoclea**: misure del testo dalle offerte 2017-2026: B400 p300 1070x590 (era 1060x650, scritta 1 volta su 38), B500 1270x690 (era 1300x780, mai scritta). B400 p400 lasciata 2370x1245: due famiglie (compatta circa 1000x650, con tramoggia circa 2000x1700-2400), nessuna misura tipo; si scrive a mano. `regole_COC.xlsx` rigenerato e confrontato: cambiano solo le due righe. Test coclee 16 su 16.
  - **Prova su PC pulito** (simulata): copia nuova del repository, Python 3.12 senza pacchetti, pacchetti solo da `FAVRIN_102_gestionale\installazione\pacchetti` (niente scaricato). Coclee 16/16 e NU 15/15, casi 086-25 e 374-26 con DXF e PNG. Vasche 19/20: manca **matplotlib** nel kit del 102, senza il PNG del disegno vasche non esce (prezzo e DXF sì). Per chiuderla: aggiungere matplotlib e dipendenze ai pacchetti (download da PyPI, da chiedere a Roberto) oppure disegno PNG senza matplotlib. Python 3.14 del PC di Roberto non provato pulito.
  - Copia dei motori nel gestionale 102: fatta dopo la chiusura della chat vasche (`manage.py aggiorna_motori`, 8 file cambiati: coc.py, comuni.py, foglio.py, nu.py, regole_COC.xlsx, regole_NU.xlsx, disegno_vs.py, vs.py). Test del 102 `test_motori`: numero dei campi COC portato da 21 a 23 (LARG_T, ALT_T).
  - Release GitHub `v2026.12.13` «Configuratori al 13/12/2026» sul commit b18bffc, con le note delle correzioni (Roberto: «Non vedo nessuna release»). Le versioni successive: nuova release con la data.
  - **Installatore per Alessandro** (Roberto: «sì, scarica e prepara l'installatore … niente prompt, niente scarica questo, scarica quell'altro. E attenzione a roba che magari fa scattare gli allarmi di Kaspersky»): `FAVRIN_98_configuratori\installatore\uscita\Configuratori_Favrin_2026.12.13.exe`, 45 MB, allegato anche alla release GitHub. Dentro: Python 3.12.10 incorporato (python.org, firma PSF valida), pacchetti del kit 102, solo i file che servono alle pagine. Si installa per utente in `%LOCALAPPDATA%\Programs\Configuratori Favrin`, senza amministratore, crea l'icona sul desktop e nel menu Start; l'icona accende 8798 e 8799 e apre il browser; per spegnere si chiude la finestra nera. Disegni e testi in `Documenti\Configuratori Favrin\uscite` (le vasche dalla 8799 restano nella cartella del programma). Si rifà con `installatore\prepara.ps1 -Versione AAAA.MM.GG` (Inno Setup 6 installato per utente con winget). Provato su questo PC: installazione silenziosa 33 s, uscita 0, icona creata, pagine accese, NU e VS con DXF e PNG; Kaspersky Small Office Security (attivo sul PC) sull'installatore: 6.043 oggetti, 0 minacce, 0 sospetti; nessun blocco all'avvio. Non provato: un PC senza i nostri programmi, e la schermata di Windows SmartScreen per un file non firmato scaricato da internet (non scatta se arriva da chiavetta o cartella di rete). Il programma resta installato su questo PC per prova. Roberto: «mettilo sul Drive di Alessandro»: caricato nel Drive di allegri73, `Favrin\ORTOFRUTTA\CONFIGURATORI` (cartella id `1VI03HMDWRl1FaB4pMJ9iHGlKPFjGyFnK`, file id `1VpQ8nkgIYLPGcetk6UJq7yaeg4i1hnnW`, 46.981.216 byte come l'originale). ORTOFRUTTA è l'unica cartella del Drive di Alessandro dove Roberto può scrivere; Alessandro la può spostare. Passato da G:\ perché il connettore Drive carica al massimo circa 7 MB. Nessuna mail né notifica ad Alessandro.
- 15/12/2026: riavvio deciso da Roberto («riavvia tutto in Opus Medio»). Nessun CODEX_ESITO nelle cartelle 98, 99, 101: Codex non ha lavorato qui. Codex non lanciato da questa chat (ordine di delega del 15/12 superato dal riavvio). Lavoro dei configuratori chiuso; restano le domande all'ufficio tecnico (segnalazioni GitHub 1-4) e il difetto del cancello nella distinta VS (segnalazione 8). Testo per Alessandro incollato da Roberto in chat il 15/12: non inviato, nessuna bozza caricata.
  - matplotlib: Roberto in chat «sì, scarica». Scaricati da PyPI per Python 3.12 nel kit `FAVRIN_102_gestionale\installazione\pacchetti` 6 wheel, 9,4 MB (matplotlib 3.11.2, contourpy 1.4.0, cycler 0.12.1, kiwisolver 1.5.1, packaging 26.4, python-dateutil 4.0.0), aggiunti con versione fissa a `FAVRIN_102_gestionale\app\requirements.txt`. Prova su PC pulito rifatta: coclee 16/16, NU 15/15, vasche con PNG. Resta rosso solo il test che confronta le date di `regole_VS.xlsx` e della prova a ritroso: dopo una copia nuova le date sono quelle della copia, non conta per il funzionamento.
- 13/12/2026, sera: disegni delle vasche rifatti da Codex e controllati da Claude (punto 8, «Resa grafica disegni vasche»). Quote, cartiglio e geometria sono uguali; colori dei layer e nota della distinta corretti da Claude; test 20 su 20. Non provato in AutoCAD LT.
- 13/12/2026, dopo: resa grafica dei disegni COC e NU fatta da Codex, controllata e installata (punto 8, «Resa grafica disegni COC e NU (Codex)»). Test verdi.
- 13/12/2026, dopo: resa grafica delle pagine 8798 e 8799 fatta da Codex, con un'illustrazione per famiglia dalla sua generazione d'immagini; controllata e installata (punto 8, «Resa grafica pagina (Codex)»). Test verdi.
