# Demo del configuratore vasche VS e VSS: call del 17/11/2026 ore 9

Interno, per Roberto. Il configuratore gira com'è a fine fase 1 (15/11): regole, codice e testi non toccati. Tutto è sul PC: regole `regole_VS.xlsx`, listino `LISTINI\Listino_2026`, offerte simili `dati\ancore_vs.csv`. La VPN non serve: la pagina ha girato stasera con questi soli file.

**I testi d'offerta generati non li ha ancora riletti Roberto.** Stanno nei file `testo_offerta.txt` così come li scrive il configuratore.

## Ogni caso in una riga

| Caso | Configuratore | Cosa ha fatto Favrin davvero |
|---|---|---|
| 1. VSS monococlea S04, offerta 081_26 Tecno Pi | costo 17.050, prezzo 28.590 (30.910 senza vedere l'offerta stessa) | prezzo 27.800; stampa 3523 commerciali 5.819 contro 6.047 |
| 2. VSS bicoclea, offerta 610_26 Puleo | costo 23.129, prezzo 32.100 (31.950 a cieco) | foglio a mano: costo 19.600, prezzo 29.000 |
| 2b. Controprova bicoclea con consuntivo, 603_24 Drusian (commessa 8638) | costo 29.110 senza disegno, prezzo 40.800 a cieco | consuntivo 27.352, venduto 42.000 |
| 3. VSB L=4000 di listino (132_25 Zambelli; consuntivo commessa 9220 Enoveneta) | listino lordo 17.400; costo 9.008 senza disegno | offerte vere 10.600-12.000; consuntivo 8.050, venduto 10.200 |

## Due trappole da conoscere prima della call

1. **La pagina si copia da sola sulle offerte vecchie.** Nelle "offerte simili" la pagina prende anche l'offerta che stiamo rifacendo, perché è già in archivio. Per la 081_26 è la prima della lista (schermata 02, riga 081_26). Il prezzo onesto è quello "a cieco", con le sole offerte precedenti, come nella prova a ritroso (`dati\prova_prezzo.csv`). Lo script `fai_casi.py` li calcola tutti e due.
2. **Il prezzo cambia col nome del cliente.** Sulla 081_26, a cieco: 30.910 col campo cliente vuoto, 28.360 scrivendo "TECNOPI S.R.L." (tre offerte simili diventano "stesso cliente"). Scrivendo "Tecno Pi" torna 30.910. Nella demo il campo cliente resta vuoto: i numeri di questo file sono tutti col cliente vuoto.

Altre cose che si vedono a schermo:
- nel menu "Sezione VSS" ci sono due righe in fondo che non sono sezioni ("Sezione: W larghezza..." e "Copertura con tolleranza..."): sono le note del foglio Excel lette come voci. Non sceglierle;
- "Regolazione velocità" parte da "variatore": per i casi 1 e 2 va messa su "fissa", come nel testo d'offerta vero. Con il variatore la 081_26 sale a costo 17.682 e prezzo 28.250;
- la prima apertura della pagina impiega una decina di secondi (ricalcola le offerte simili); poi ogni calcolo 4-6 secondi (schermate: 4,9 s, 3,8 s, 4,2 s).

## Caso 1. VSS monococlea nella sezione S04: offerta 081_26

Offerta 081_26 del 7/2/2026 a TECNOPI S.R.L., una VSS L=7000, sezione 3000x2400/1600, esattamente la S04 della griglia. Antiponte, bavero antionda, chiusino a pompa manuale, cancello, senza quadro. Nessun ordine trovato (`FAVRIN_89_base_offerte\uscite\base_prezzi.csv`). Stampa Onda in `_server_favrin\W_Offerte\Offerte_2026\081-26\vss_70.pdf`.

| Voce | Configuratore | Favrin | Fonte del dato Favrin |
|---|---|---|---|
| Prezzo vasca | 28.590 in pagina; 30.910 a cieco (+11,2%) | 27.800 | offerta 081-26.doc, riga 1 |
| Prezzo da costo x 1,41 | 26.250 (-5,6%) | | |
| Stimatore 89 | 27.476 (-1,2%) | | `dati\prova_prezzo.csv` |
| Commerciali (stampa 3523) | 6.047, 96 righe | 5.819 | `vss_70.pdf` |
| Codici: viteria esclusa | ritrova 93% dei codici della stampa | 57 codici | `dati\prova_distinta.csv` |
| Carpenteria | 1.792 kg x 3,00 = 5.375 | non c'è | |
| Ore | 135 (officina 131, disegno 4 in griglia) | non c'è | |
| Costo totale | 17.050 | nessun consuntivo | |

Dove sbaglia o differisce, dal file `confronto_stampa.csv`:
- riduttore: la stampa usa MR-B123-0005 (rapporto 89,9, 1.104 euro), il configuratore MR-B123-0055 (rapporto 89,87, 980 euro). Il codice del riduttore non si ricava dalle misure: è la domanda D4;
- kit chiusino VS-0007-R3: 598 euro nel configuratore, 25 nella stampa, dove i pezzi del kit sono contati uno per uno;
- motori: stesso prezzo, codice diverso (in stampa la versione servoventilata);
- servizi 620 euro nel configuratore, assenti in stampa.
- Le offerte simili, a costo quasi uguale (rapporto 0,95-1,05), vanno da 21.600 a 43.800 euro (schermata 02). Il prezzo da offerte simili è la mediana di questa nuvola.

File in `1_VSS_S04_081_26\`: DXF e PNG, `distinta.csv`, `costo.txt`, `offerte_simili.csv`, `confronto_stampa.csv`, `testo_offerta.txt`.

## Caso 2. VSS bicoclea: offerta 610_26

Offerta 610_26 del 26/10/2026 per Puleo (mail Puleo del 26/10/2026 nel PDF dell'offerta): bicoclea L=6000, 2800x2000/1200, due motoriduttori da 3 kW, bavero antionda. Fuori griglia. Alessandro ha fatto il conto a mano: pagina 3 di `_server_favrin\W_Offerte\Offerte_2026\610-26\610-26.pdf`, letta nel volume 89 (`FAVRIN_89_base_offerte\uscite\lettura_fogli_campione.csv`).

| Voce | Configuratore | Foglio di Alessandro |
|---|---|---|
| Commerciali | 7.231 (51 righe) | 6.900 |
| Carpenteria | 2.815 kg x 3,00 = 8.445 (di cui 1.225 kg per il fattore bicoclea 1,77) | 1.700 kg x 3,00 = 5.100 |
| Disegno | 18 ore, 900 | 20 ore, 1.000 |
| Officina | 158 ore, 6.553 | 160 ore, 6.600 |
| **Costo** | **23.129** | **19.600** (21.200 cancellato e riscritto) |
| Ricarico | x 1,41 = 34.500 da costo | +41% = 27.650 |
| Antionda | 1.890 da listino 2026 (6 m x 315) | +1.300 |
| **Prezzo** | **32.100 in pagina, 31.950 a cieco (+10,2%)** | **29.000** |
| Stimatore 89 | 26.159 (-9,8%) | |

Dove sbaglia o differisce:
- ore e commerciali quasi coincidono; la differenza sta tutta nella carpenteria: 8.445 contro 5.100;
- il fattore 1,77 sulla carpenteria viene da 7 consuntivi bicoclea 2022-2024 e comprende tutto quello che una bicoclea consuma in più (volume 99, fase 1). Chi ha ragione su questa vasca lo dice solo il consuntivo, che non c'è;
- il prezzo a cieco sta 10% sopra quello di Alessandro. Sulle 19 bicoclea 2025-2026 l'errore mediano è 3,4% (`dati\prova_riepilogo.txt`): questa è una delle peggiori.

File in `2_VSS_bicoclea_610_26\`.

### 2b. Controprova con consuntivo: 603_24 Drusian, commessa 8638

Bicoclea L=8000, 2850x2250/1400, sponda idraulica, chiusino a centralina. Offerta a 51.000 più quadro 3.900 il 21/11/2024, poi 42.000 il 30/12/2024; venduta a 42.000 (`base_prezzi.csv`). Consuntivo nello storico vasche (`FAVRIN_82_stime_per_Alessandro\03_puleo_bicoclea_consuntivi\_sorgente\vasche_consuntivi.csv`).

| Voce | Configuratore | Favrin |
|---|---|---|
| Materiali (commerciali + carpenteria) | 9.417 + 11.089 = 20.506 | 18.848 (movimenti + servizi) |
| Ore d'officina | 207 | 205 (8.505 euro / 41,5) |
| Costo senza disegno | 29.110 (+6,4%) | consuntivo 27.352 |
| Prezzo | 40.800 a cieco (-2,9%); 44.830 da costo | 42.000 venduto |
| Commerciali stampa 3523 | 9.417 | 12.219 (-22,9%) |

Dove sbaglia: la stampa ha un quadro Marcolin da 3.270 che il configuratore non mette (il testo d'offerta da 42.000 non ha il quadro). E il configuratore mette un riduttore STM con trasmissione da 1.752 euro su una vasca a due motoriduttori: altra riga dei riduttori da confermare (D4). Questa stampa è del 2024, quindi è servita a ricavare le regole: sulla distinta non è una prova cieca. Il consuntivo invece è del 2025 ed è cieco.

File in `2b_VSS_bicoclea_603_24_Drusian\`.

## Caso 3. VSB L=4000 di listino

Misure del listino 2026: VSB L=4000, 2000x1650/900, 3 kW con variatore, chiusino a pompa, cancello, quadro. Configurazione presa dal testo dell'offerta 132_25 a Zambelli Enotech ("trattativa quasi chiusa" in `dati\prova_prezzo.csv`). Consuntivo della stessa vasca: commessa 9220 Enoveneta del 2026 (storico vasche, offerta Onda 514_25).

| Voce | Configuratore | Favrin | Fonte |
|---|---|---|---|
| Prezzo proposto in pagina | 17.400 = listino 2026 lordo (vasca 14.900, cancello 1.350, quadro 1.150) | | Listino Enologia 2026, foglio VS |
| Offerte vere della stessa vasca | | 11.900 Zambelli 132_25; 11.600 DM 623_25; 11.800 Enoveneta 089_24; 12.000 Tecnopi 339_24 | `ancore_vs.csv`, schermata 04 |
| Prezzo da offerte simili | 11.820 a cieco (-0,7% su 132_25) | | non compare nei riquadri della pagina, solo nella tabella |
| Prezzo da costo x 1,41 | 12.980 (+9,1%) | | |
| Costo senza disegno | 9.008 (+11,9%) | consuntivo 8.050 | commessa 9220 |
| Materiali | 4.826 + 2.081 = 6.907 | 5.777 | commessa 9220 |
| Ore d'officina | 51 | 55 | commessa 9220 |
| Venduto | | 10.200 | commessa 9220 |

Dove sbaglia o differisce:
- il riquadro "Prezzo proposto" mostra il listino lordo. Le offerte vere stanno fra il 67% e il 69% del lordo (11.600-12.000 su 17.400). Lo sconto il configuratore non lo applica e lo dice in nota;
- il costo sta 12% sopra il consuntivo, tutto nei materiali (+20%); le ore sono giuste.

File in `3_VSB_L4000_132_25\`.

## La griglia delle 14 sezioni

![Griglia di 14 sezioni](schermate/05_griglia_14_sezioni.png)

Fonte: foglio "Griglia VSS" di `regole_VS.xlsx` e `dati\griglia_riepilogo.txt`. VSA e VSB sono di listino; S03-S14 sono proposte da confermare con l'ufficio tecnico. Coprono il 60% delle offerte 2020-2026, il 77% se il lato scarico resta libero dentro lo stesso disegno. In griglia il configuratore conta 4 ore di disegno, fuori griglia 18: anche le 4 ore sono da confermare (`regole_VS.xlsx`, foglio Lavoro).

## Schermate

- `schermate\01_pagina_vuota.png`: la pagina all'apertura.
- `schermate\02_caso1_S04_081_26.png`: S04 calcolata, riquadri, costo, offerte simili (in testa la 081_26 stessa).
- `schermate\03_caso2_bicoclea_610_26.png`: pagina intera della bicoclea: avviso fuori griglia, disegno, testo d'offerta, distinta con lo stato di ogni riga.
- `schermate\04_caso3_VSB_L4000.png`: VSB con listino lordo e offerte vere della stessa vasca.
- `schermate\05_griglia_14_sezioni.png`: la griglia.

![S04 calcolata](schermate/02_caso1_S04_081_26.png)

## Traccia dal vivo, 3-4 minuti

Prima della call: doppio clic su `demo_17-11\AVVIA_PAGINA_DEMO.bat` (è la stessa pagina di `CONFIGURA_VASCHE.bat`, ma salva DXF e PNG in `demo_17-11\pagina` invece che in `uscite`). Si apre su http://127.0.0.1:8799. Lasciare aperta la finestra nera. Le due .bat non vanno lanciate insieme: usano la stessa porta.

Prima di ogni caso tornare alla pagina vuota (http://127.0.0.1:8799/): il modulo tiene le scelte del caso prima (sezione S04, bavero, regolazione) e le porterebbe nel caso dopo. I passi sotto partono sempre dai valori della pagina vuota.

1. **La pagina (20 s).** A sinistra le misure in quattro gruppi, a destra il risultato. Si sceglie la serie e, per le VSS, la sezione della griglia.
2. **Caso S04 (60 s).** Sezione "S04 3000x2400/1600", lunghezza 7000, regolazione "fissa", spunta antiponte e bavero antionda, cliente vuoto, Configura. In 5 secondi: costo 17.050, prezzo 28.590, 135 ore, "in griglia". Offerta vera: 27.800. Dire subito che in testa alle offerte simili c'è la 081_26 stessa; a cieco il prezzo è 30.910.
3. **Cosa esce (40 s).** Scorrere: disegno DXF scaricabile, testo d'offerta, distinta Onda con 96 righe, ognuna con stato (confermato, dedotto, da confermare) e fonte del prezzo. Contro la stampa 3523 vera: 6.047 contro 5.819.
4. **Bicoclea 610_26 (50 s).** Pagina vuota; larghezza 2800, sponde 2000 e 1200 (la lunghezza 6000 è già quella), 2 coclee, motore 3.0, 2 motoriduttori, regolazione fissa, spunta bavero antionda. Avviso fuori griglia: 18 ore di disegno, 990 euro a prezzo, il sovrapprezzo lo decide Alessandro. Costo 23.129 contro il suo foglio 19.600: ore uguali, carpenteria 8.445 contro 5.100. Domanda ad Alessandro: quanto pesa davvero una bicoclea così.
5. **VSB L=4000 (30 s).** Pagina vuota; serie VSB, lunghezza 4000, spunta quadro elettrico (il variatore è già quello). Misure, coclea e lamiera le mette il listino. Prezzo 17.400 di listino lordo; le offerte vere della stessa vasca sono a 11.600-12.000. Il costo 9.008 contro il consuntivo 8.050 della commessa 9220.
6. **La griglia (20 s).** Immagine `05_griglia_14_sezioni.png`: 14 sezioni coprono il 60% delle offerte. Le S03-S14 sono da confermare con l'ufficio tecnico.

Se la pagina non risponde: le schermate 01-05 e i PNG dei disegni nelle cartelle dei casi raccontano gli stessi passi.

## Cosa c'è nella cartella

| File | Cosa |
|---|---|
| `fai_casi.py` | rifà i quattro casi col calcolo vero del modulo (`vs.configura`), in modo pagina e a cieco, e scrive le cartelle; `py -3 -I fai_casi.py`, circa 30 s |
| `riepilogo_casi.json` | i numeri dei quattro casi |
| `DEMO_VASCHE.html`, `fai_html.py` | pagina statica da mostrare ad Alessandro: un file solo, prezzi solo a cieco e cliente vuoto; `py -3 -I -B fai_html.py` la rifà |
| `avvia_pagina_demo.py`, `AVVIA_PAGINA_DEMO.bat` | la pagina con le uscite in `pagina\` |
| `griglia_14_sezioni.py` | rifà l'immagine della griglia dal foglio Excel |
| `1_...`, `2_...`, `2b_...`, `3_...` | un caso per cartella |
| `pagina\` | DXF e PNG salvati dalla pagina durante le schermate |
| `schermate\` | le cinque immagini |
