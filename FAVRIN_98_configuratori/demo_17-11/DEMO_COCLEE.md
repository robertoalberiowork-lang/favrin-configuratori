# Demo configuratore coclee COC, call del 17/11/2026

Cartella preparata il 16/11/2026 per Roberto. Interno, non va girata così com'è.

- Il configuratore è quello del volume 98 com'è oggi, fase 1 chiusa il 15/11. Regole, codice e testi non sono stati toccati.
- I tre casi sono offerte vere del 2025-2026, tutte a intermediari. Ogni numero dell'offerta vera ha la fonte nella tabella e in `confronto.json` del caso.
- Il testo d'offerta generato **Roberto non l'ha ancora riletto**. Qui è riportato com'esce dal configuratore, senza correzioni.
- La demo non usa la VPN: tutto gira sul PC, i file Favrin sono già copiati in `_server_favrin`.

## In breve

| Caso | Offerta vera | Configuratore, netto del foglio (listino -30%) | Scarto | Cosa sbaglia |
|---|---|---|---|---|
| 1. Elevatore U ø400 p300, 6 m | 086-25 Enoveneta, 13.000 | 15.414 | +18,6% | Scivolo: listino L=1500 da 2.950 contro rotante L=1000 da 750. Senza scivolo: 13.349 contro 12.600, +5,9% |
| 2. Trasportatore ø400 in canala larga, 7,5 m | 016-26 Greenmac, 14.900 | 14.707 | -1,3% | Lo scarto piccolo è un caso. Senza l'extra del collo (1.450, che il configuratore non conosce): 14.707 contro 13.500, +8,9%. Canala alta 1460 contro 1000 |
| 3. Trasportatore U ø400 p400, 26,8 m, 3 tronconi | 002-25 R2 pos. K Barison, 35.400 | 36.000 | +1,7% | Giusto per compensazione: motore 18,5 kW contro 11, 5 supporti contro 4. Con 11 kW e 4 supporti: 33.515, -5,3% |

Potenza, supporti e tronconi scelti da soli dal configuratore: giusti nei casi 1 e 2; nel caso 3 giusti i tronconi, sbagliati motore (18,5 contro 11 kW) e supporti (5 contro 4).

Fonte dei numeri del configuratore: `confronto_tre_casi.json`, scritto da `script\genera_casi.py`.

## Dove sono i file

```
demo_17-11\
  DEMO_COCLEE.md                 questo file
  DEMO_COCLEE.html               pagina per Alessandro, un file solo: si apre con doppio clic, senza server né internet
                                 (rifatta da script\pagina_html.py; schermate 5 e 6 in schermate\)
  confronto_tre_casi.json        i tre confronti in un file
  schermate\                     4 schermate della pagina (caso 1)
  pagina_uscite\                 file scritti dalla pagina durante le schermate
  script\genera_casi.py          rifà i tre casi: py -3 -I -B script\genera_casi.py
  script\rendi_dwg_favrin.py     legge i DWG d'offerta con il lettore del volume 81
  caso1_086-25_elevatore_U\
  caso2_016-26_trasportatore_canala_larga\
  caso3_002-25_K_trasportatore_26m\
```

In ogni cartella caso:

| Sottocartella | File | Cosa c'è |
|---|---|---|
| `configuratore\` | `*.dxf` | disegno da aprire in AutoCAD LT |
| | `*_f1.png` | foglio 1: vista quotata, sezione canala, dati |
| | `*_f2.png` | foglio 2: distinta nel cartiglio |
| | `*_distinta.csv` | distinta con codici Onda, prezzi d'anagrafica, stato e fonte di ogni riga |
| | `*_distinta_leggibile.md` | la stessa distinta in tabella |
| | `*_listino_2026.csv` | voci del foglio COC del listino 2026 |
| | `*_prezzo_per_canale.csv` | lordo, netto del foglio, prezzo per canale |
| | `*_testo_offerta.txt` | testo d'offerta generato, non riletto da Roberto |
| | `*_risultato.json` | tutto il risultato, avvisi e regole usate compresi |
| `favrin\` | `*_pag*.png` | pagine del PDF dell'offerta vera: testo, foglio a mano, richiesta o schizzo |
| | `*_dwg_*.png` | DWG della pratica, letto con il lettore del volume 81 |
| | `confronto.json` (nella cartella caso) | configuratore e offerta vera fianco a fianco, con le fonti |

I PNG dei DWG vengono dal lettore interno del volume 81. Le quote sono disegnate ma il loro testo no. Il lettore è stato verificato su un solo file del 2018 (memoria FAVRIN_81).

## Caso 1. Elevatore a coclea U ø400 p300, 6 m, vinaccia esausta (086-25)

**Fonti.**
- Testo della voce: `FAVRIN_48_stimatore_prezzi\uscite\archivio_righe.csv`, riga 086_25 elevatore; originale `_server_favrin\W_Offerte\Offerte_2025\086-25\086-25.doc`.
- Foglio a mano: `086-25.pdf` pagina 4, copia in `favrin\086-25_pag4.png`.
- Richiesta Enoveneta del 03/02/2025: stesso PDF, pagina 3.
- DWG: `086-25.dwg`.

**Campi messi nella pagina:** elevatore, U ø400 p300, L 6000, inclinazione 50°, cofano, ingresso flangiato, scarico in basso, scivolo manuale, copertura in lamiera, cavalletto, vinaccia esausta. Potenza, supporti e tronconi su "auto".

| Voce | Configuratore | Offerta vera 086-25 | Fonte del dato vero |
|---|---|---|---|
| Potenza | 7,5 kW (foglio Potenze, 193 offerte nel gruppo) | 7,5 kW | testo e foglio a mano |
| Motoriduttore | vite senza fine (voce M10) | testo: assi ortogonali; foglio a mano: NMRV, cioè vite senza fine | testo, foglio a mano |
| Supporti intermedi | 1 | 1 | testo e foglio a mano |
| Tronconi | 1 | non scritti, pezzo unico da 6 m | testo |
| Carico | ingresso flangiato (TR3, 820) | testo: tramoggia per la vinaccia del trasportatore; foglio a mano: ingresso flangiato | testo, foglio a mano |
| Scivolo | SC1, L=1500 regolabile a mano, 2.950 di listino | rotante L=1000 a mano, "tipo NU", 750 | foglio a mano |
| Listino lordo | 22.020 | | |
| Netto del foglio (-30%) | 15.414 | 13.000 | testo; foglio a mano: 12.600 + 750, cerchiato 13.000 (la somma fa 13.350) |
| Prezzo canale intermediario (0,693) | 15.260 | 13.000 | |
| Senza scivolo, tutte e due le parti | 13.349 | 12.600 | foglio a mano |
| Acquisti da distinta | 3.382 | non c'è nel PDF | |
| Ore stimate | 55 h, 2.310 | non c'è nel PDF | |
| Distinta | 23 righe: 11 confermate, 5 dedotte, 1 stima, 6 da trovare | non c'è nel PDF | |
| Disegno | vista quotata a 50°, sezione canala, distinta | il DWG disegna solo la sezione a V del trasportatore che porta la vinaccia all'elevatore; l'elevatore non è disegnato | `086-25.dwg`, `favrin\086-25_dwg_sezione_trasportatore_V.png` |

**Dove sbaglia.**
- Lo scivolo pesa da solo 2.200 euro di listino in più dell'offerta. Il listino ha solo lo scivolo L=1500; quello rotante "tipo NU" da 750 non c'è.
- Senza scivolo resta +5,9%.
- Il testo generato dice "motore 400 V". Il testo vero dice 380 V.
- Il testo generato scrive "Trasportatore realizzato in unico troncone" anche se è un elevatore.
- Le 6 righe "da trovare" sono carpenteria senza codice in anagrafica: copertura, ingresso, scarico, cavalletto, cofano, scivolo (domanda C07).

**Visto nel foglio a mano, sulla stessa pagina.** Il trasportatore della stessa offerta è scritto "Coc. V ø400 + 2 supp. coclea ... List. Sc. 30%", 12.000. È a canala V: lo conferma il DWG. La prova a ritroso del volume 98 lo legge come canala U, perché la regola che cerca la larghezza non riconosce "Larghezza max. interno canala" (`prove\leggi_offerte_coc.py`, riga 65). Non corretto qui: è fuori da questo lavoro.

## Caso 2. Trasportatore a coclea ø400 in canala larga, 7,5 m, scarti di filtrazione (016-26)

**Fonti.**
- Testo della voce: `archivio_righe.csv`, riga 016_26; originale `_server_favrin\W_Offerte\Offerte_2026\016-26\016-26.doc`.
- Offerta in PDF: `OFF-016-26.pdf`.
- Foglio a mano: `016-26.pdf` pagina 3.
- Schizzo con la portata: `016-26.pdf` pagina 4.
- DWG: `016-26.dwg`.

**Campi messi nella pagina:** trasportatore, V grande ø400 p400, L 7500, nessuna copertura, nessun carico, scarico assiale con flangia, cavalletto, scarti di filtrazione. Potenza, supporti e tronconi su "auto".

| Voce | Configuratore | Offerta vera 016-26 | Fonte del dato vero |
|---|---|---|---|
| Potenza | 5,5 kW (foglio Potenze, V ø400, prodotto "tutti", 29 offerte) | 5,5 kW | testo e foglio a mano |
| Motoriduttore | assi ortogonali (M7) | assi ortogonali | testo |
| Supporti intermedi | 1 | 1 intermedio e terminale; foglio a mano "2 supp." | testo, foglio a mano |
| Tronconi | 1 | non scritti | testo |
| Canala | V grande, 1970 x 1460 h (voce CA13G) | larghezza 2000, altezza 1000 | testo e schizzo |
| Extra | nessuno | collo della vasca, sviluppo 3500 invece di 2500: 1.450 | foglio a mano |
| Appoggi | cavalletto in tubo 50x50 (CV1) | cavalletto con piedini regolabili | testo |
| Listino lordo | 21.010 | | |
| Netto del foglio (-30%) | 14.707 | 14.900 | testo; foglio a mano 13.500 + 1.450 (la somma fa 14.950) |
| Prezzo canale intermediario | 14.560 | 14.900 | |
| Senza l'extra del collo | 14.707 | 13.500 | foglio a mano |
| Acquisti da distinta | 4.112 | | |
| Ore stimate | 81,2 h | | |
| Distinta | 20 righe: 11 confermate, 6 dedotte, 1 stima, 2 da trovare | | |
| Portata | il configuratore non ha il campo | 180 q.li/h di fanghetto da filtropressa, circa 300 kg/min | schizzo, pagina 4 |
| Disegno | vista quotata e sezione a V | il DWG mostra una sezione a due coclee in una vasca larga circa 3800 (quote lette nel file: 3800, 1749, 1700); l'offerta scritta è a una coclea | `016-26.dwg`, `favrin\016-26_dwg_sezione_due_coclee.png` |

**Dove sbaglia.**
- Lo scarto di -1,3% è fortunato: il configuratore non conosce l'extra di 1.450. Contro la sola coclea è +8,9%.
- La canala del listino è alta 1460. Quella dell'offerta è alta 1000. Il testo generato scrive 1460.
- Lo schizzo propone anche "doppia coclea ø300 o doppia da 400". Il DWG disegna proprio quella variante. Il configuratore la farebbe come bicoclea, una voce diversa.

## Caso 3. Trasportatore a coclea U ø400 p400, 26,8 m, 3 tronconi, vinaccia esausta (002-25 R2, posizione K)

**Fonti.**
- Testo della voce: `archivio_righe.csv`, riga 002_25 pos. K, revisione 2; originale `_server_favrin\W_Offerte\Offerte_2025\002-25\R2\002-25-R2.doc`.
- Foglio a mano: `002-25-R2.pdf` pagina 4.
- DWG: `002-25-R2_Barison.dwg`. È la pianta dell'impianto del cliente, con testi in cirillico. Della coclea non c'è un disegno Favrin.

**Campi messi nella pagina:** trasportatore, U ø400 p400, L 26800, copertura in grigliato, nessun carico, scarico assiale, cavalletto, vinaccia esausta. Potenza, supporti e tronconi su "auto".

| Voce | Configuratore | Offerta vera 002-25 R2, pos. K | Fonte del dato vero |
|---|---|---|---|
| Potenza | 18,5 kW (foglio Potenze, U ø400 vinaccia oltre l'ultima lunghezza, 306 offerte) | 11 kW | testo e foglio a mano |
| Motoriduttore | epicicloidale (M15, 9.900 di listino) | assi ortogonali | testo |
| Supporti intermedi | 5 (primo dopo 4750, poi ogni 5250) | testo: 4 intermedi e terminale; foglio a mano: "5 supp. coclea" | testo, foglio a mano |
| Tronconi | 3 (uno ogni 9,5 m) | 3; foglio a mano: "N°02 giunt. canala" | testo, foglio a mano |
| Canala | U 588 x 594 (CA9); il testo generato scrive 590 x 570 | altezza max 700, larghezza max 650 | testo |
| Appoggi | cavalletto in tubo 50x50 (CV1) | piedi di sostegno regolabili | testo |
| Listino lordo | 51.428 | | |
| Netto del foglio (-30%) | 36.000 | 35.400 | testo e foglio a mano |
| Prezzo canale intermediario | 35.640 | 35.400 | |
| Con 11 kW, 4 supporti, 3 tronconi presi dall'offerta | 33.515, -5,3% | 35.400 | |
| Acquisti da distinta | 8.091, senza il motore | | |
| Ore stimate | 159 h | | |
| Distinta | 20 righe: 7 confermate, 7 dedotte, 1 stima, 5 da trovare | | |

**Dove sbaglia.**
- Motore: 18,5 kW contro 11. È l'errore più grosso dei tre casi. Il foglio Potenze per trasportatore U ø400 vinaccia dà 11 kW fino a 16 m, 15 kW fino a 21 m e 18,5 kW oltre. Favrin a 26,8 m ha messo 11 kW. Il criterio vero lo deve dire l'ufficio tecnico (domanda C02).
- Il prezzo torna solo perché il motore sbagliato compensa il resto. Con i dati veri il configuratore sta sotto del 5,3%.
- Nella distinta il motore da 18,5 kW è "da trovare", senza prezzo. Il braccio di reazione esce con il codice "None" e senza prezzo (foglio Motori). Gli acquisti (8.091) sono quindi bassi.
- Il testo generato scrive "N°05 Supporto intermedio" e misure di canala 590 x 570, diverse dall'offerta (700 x 650).

**Visto nei tre fogli a mano: come si contano i supporti.** Quando il testo scrive "supporti intermedi e supporto terminale", il foglio a mano conta un supporto in più degli intermedi: 2 contro 1 nei trasportatori di 086-25 e 016-26, 5 contro 4 in 002-25 K. Nell'elevatore 086-25 il testo non cita il terminale e il foglio dice 1. Sono tre fogli, non una regola. Riguarda la domanda C08 (`FAVRIN_98_Domande_disegnatori.xlsx`).

## Schermate

Fatte sul caso 1 con la pagina dei configuratori, la stessa di `CONFIGURA.bat`. Per non scrivere in `uscite\` del volume e non urtare la demo NU aperta in un'altra sessione, la pagina è stata lanciata sulla porta 8797, con le uscite in `pagina_uscite\` (variabili `FAVRIN_CONFIG_PORTA` e `FAVRIN_CONFIG_USCITE` già previste da `favrin_config\base.py` e `demo\server.py`). Il calcolo in pagina: 2,5 secondi.

| File | Cosa mostra |
|---|---|
| `schermate\1_compilazione_caso1_086-25.png` | campi compilati: elevatore, U ø400 p300, 6000, 50°, cofano |
| `schermate\2_risultato_caso1_086-25.png` | riepilogo: 22.020 lordo, 15.414 netto, 3.382 acquisti, 55 h; avvisi con la riga di regola usata |
| `schermate\3_disegno_caso1_086-25.png` | foglio 1 (vista e sezione) e inizio del foglio 2 (distinta) |
| `schermate\4_prezzo_caso1_086-25.png` | voci del listino 2026 e prezzo per canale |

Il pannello del browser interno era piccolo: le schermate sono larghe 800 pixel.

## Traccia per farla dal vivo, 3-4 minuti

Prima della call: doppio clic su `CONFIGURA.bat` (porta 8798), famiglia "Coclea COC". Tenere aperta la cartella `caso1_086-25_elevatore_U\favrin\`.

1. **L'offerta vera (30 s).** Aprire `favrin\086-25_pag4.png`: il foglio a mano dell'elevatore, 6 m, ø400 p300, 1 supporto, 7,5 kW, scivolo rotante, 13.000.
2. **Compilare (40 s).** Elevatore, U ø400 p300, 6000, 50°, cofano, ingresso flangiato, scarico in basso, scivolo manuale, vinaccia esausta. Potenza, supporti e tronconi restano su "auto". Configura: 2-3 secondi.
3. **Il risultato (40 s).** 7,5 kW e 1 supporto come nell'offerta; il riquadro "Da sapere" dice da quale riga del foglio Potenze viene il motore. Netto 15.414 contro 13.000.
4. **Dove sbaglia (40 s).** Scheda "Prezzo e costi": lo scivolo SC1 da 2.950 contro i 750 del rotante. Senza scivolo 13.349 contro 12.600, +5,9%. Il rotante "tipo NU" nel listino coclee non c'è.
5. **Disegno e distinta (40 s).** Scheda "Disegno": foglio 1 con vista a 50° e sezione; foglio 2 con la distinta. Il DXF si apre in AutoCAD LT. Scheda "Distinta": 11 righe confermate da stampe Onda, 6 da trovare (carpenteria senza codice, domanda C07).
6. **Il caso lungo (30 s, senza compilare).** Aprire `caso3_002-25_K_trasportatore_26m\configuratore\*_f1.png`: 26,8 m, 3 tronconi giusti. Motore 18,5 kW contro 11 dell'offerta: è il punto dove serve il criterio dell'ufficio tecnico (domanda C02).

Se la pagina non parte: i PNG, i CSV e i testi di tutti e tre i casi sono già in cartella.

## Cosa la demo non dimostra

- Tre casi non sono una misura. La misura è la prova a ritroso su 503 voci 2024-2026: 10,1% di errore mediano sul prezzo con i dati dell'offerta, 12,3% con potenza, supporti e tronconi scelti dal configuratore; potenza uguale nel 54% dei casi (volume `FAVRIN_98_Configuratori_NU_e_coclee.md`, parte 3).
- Gli scarti di prezzo sono sul netto del foglio COC (listino -30%). Lo sconto è quello scritto in fondo al foglio, non una politica nuova.
- Il disegno è un disegno di regole, non un disegno di produzione: lo scrive il cartiglio stesso.
