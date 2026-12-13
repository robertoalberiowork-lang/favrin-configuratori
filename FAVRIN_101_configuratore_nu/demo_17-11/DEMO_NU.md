# Demo del configuratore NU, call del 17/11/2026 ore 9

Interno, per Roberto. Preparata il 16/11/2026 sera.
Il configuratore è quello del volume 101 com'è oggi (`FAVRIN_98_configuratori\favrin_config\nu.py`, `regole\regole_NU.xlsx`): nessuna modifica a regole, codice o testi.
Non serve la VPN: listino, anagrafica Onda e offerte sono già sul PC.

**Il testo d'offerta generato non l'hai ancora riletto.** I file `testo_offerta_generato.txt` sono l'uscita del programma, non un testo approvato.

## In una riga per caso

| Caso | Offerta vera | Prezzo configuratore (intermediario) | Costo d'acquisto contro materiali della commessa |
|---|---|---|---|
| 1 standard | 265-25 Primec, NU 500x4500, 6.950 euro | 7.010 euro, +0,9% | 2.994 contro 3.391, 0,88 |
| 2 con opzioni | 374-26 Tecno.pi, NU 500x5000, 8.000 euro | 8.390 euro, +4,9% | 3.269 contro 4.095, 0,80 |
| 3 lungo | 354-24 Enolazio, NU 500x7000, 8.300 euro | 8.330 euro, +0,4% | 3.648 contro 3.545, 1,03 |

Come ho scelto i casi: NU 500 del 2025-2026 con offerta Word, commessa con consuntivo (volume 46) e opzioni che il configuratore ha già. Sono casi in cui il programma può rispondere. Il quadro intero è nella prova a ritroso del volume 101 (capitolo 2): errore mediano sul prezzo 6,5%, 64% delle offerte entro il 10%. Nessun NU 300 o 700: lì il costo è a metà (vedi "Dove sbaglia").

## Caso 1. Standard: offerta 265-25, Primec, NU 500x4500

Offerta: `_server_favrin\W_Offerte\Offerte_2025\265-25\265-25.doc` (14/04/2025). Commessa 8888 (NU_38 del 2025).
Uscite: `caso_1_standard_265-25\`.

| Voce | Configuratore | Favrin, vero | Fonte del dato vero |
|---|---|---|---|
| Potenza | 1,5 kW | 1,5 kW | offerta 265-25 |
| Altezza di scarico | 1833 - 3010 mm | non scritta nell'offerta | |
| Tavola NU-MAC | NU-MAC-0043 (disegno d'offerta) | nessun disegno nella cartella dell'offerta | `cerca.py --offerta 265-25` |
| Listino 2026 | 9.770 (nastro 7.000, tramoggia 570, cavalletto 1.800, quadro 400) | lordo 9.770 | prova C del volume 101 |
| Prezzo intermediario | 7.010 (0,717 del listino) | 6.950 | offerta 265-25 |
| Prezzo senza il cliente nel rapporto | 6.858, -1,3% | 6.950 | `prove\risultati\C_prezzi.csv` |
| Venduto | | 7.500 | commessa 8888, `D_costi_commesse.csv` |
| Costo d'acquisto | 2.994 | materiali 3.391 (0,88) | commessa 8888 |
| Lavoro | 13,4 ore x 42 = 563 euro | rapportini 429 euro (+31%) | commessa 8888 |
| Distinta | 90 righe, 82 confermate, 0 da trovare | | |

Cosa notare:
- È l'unica taglia con tutti i codici: 0 righe da trovare. Il costo resta sotto del 12%.
- Il foglio 1 del disegno usa la vista SolidWorks della NU-MAC-0044 (500x5000), perché della 0043 non c'è la vista. Il foglio lo scrive. Le quote vere sono al foglio 2.
- L'offerta vera aveva due voci in più a parte: inverter +700 e proboscide +100. Il configuratore fa una configurazione alla volta e non scrive le opzioni a parte.
- Il venduto della commessa è 7.500, non 6.950. Quale opzione sia entrata non risulta dai dati letti.

## Caso 2. Con opzioni: offerta 374-26, Tecno.pi, NU 500x5000

Offerta: `_server_favrin\W_Offerte\Offerte_2026\374-26\374-26.doc` (03/06/2026): variatore meccanico, tramoggia maggiorata, proboscide in PVC, quadro ON-OFF. Commessa 9354 (NU_38 del 2026).
Uscite: `caso_2_opzioni_374-26\`. È il caso da fare dal vivo.

| Voce | Configuratore | Favrin, vero | Fonte del dato vero |
|---|---|---|---|
| Potenza | 1,5 kW | 1,5 kW con variatore | offerta 374-26 |
| Altezza di scarico | 2040 - 3354 mm | non scritta nell'offerta | |
| Tavola NU-MAC | NU-MAC-0044 R6 (tavola vera) | nessun disegno nella cartella dell'offerta | `cerca.py --offerta 374-26` |
| Listino 2026 | 11.695 (nastro 7.500, maggiorata 1.170, cavalletto 1.800, quadro 400, proboscide 175, variatore 650) | lordo 11.695 | prova C del volume 101 |
| Prezzo intermediario | 8.390 | 8.000 | offerta 374-26 |
| Prezzo senza il cliente nel rapporto | 8.201, +2,5% | 8.000 | `C_prezzi.csv` |
| Venduto | | 8.000 | commessa 9354 |
| Costo d'acquisto | 3.269 | materiali 4.095 (0,80) | commessa 9354 |
| Lavoro | 13,9 ore = 584 euro | rapportini 452 euro (+29%) | commessa 9354 |
| Distinta | 86 righe, 71 confermate, 4 da trovare, 1 da confermare | | |

Dove sbaglia:
- **Costo sotto del 20%.** La tramoggia maggiorata NU-0232 è "da confermare" e non ha prezzo. Kit centrale, telaio, kit quadro e tubo passacavi del 5000 non hanno codice (domanda D03).
- **La proboscide è nel listino ma non nella distinta e non nel testo d'offerta.** L'offerta vera la scrive.
- Il variatore in distinta (MV-TXF010-000VAR) è quello con flangia PAM90, dedotto dalla stampa 024_20 (motore 1,1 kW). Va confermato per il 1,5 kW.
- Il testo scrive il variatore come riga a sé. L'offerta vera lo mette nella riga del motore.

## Caso 3. Lungo: offerta 354-24, Enolazio, NU 500x7000

Offerta: `_server_favrin\W_Offerte\Offerte_2024\354-24\354-24.doc`, che è la conferma d'ordine del 21/07/2025. Nella cartella c'è la tavola `NU-MAC-0048-R7.pdf` e `.DWG`. Commessa 8938 (NU_45 del 2025).
Uscite: `caso_3_lungo_354-24\`.

| Voce | Configuratore | Favrin, vero | Fonte del dato vero |
|---|---|---|---|
| Potenza | 2,2 kW | 2,2 kW | conferma 354-24 |
| Altezza di scarico | 2887 - 4678 mm | 2850 - 4600 mm (+1,3%, +1,7%) | conferma 354-24 |
| Tavola NU-MAC | NU-MAC-0048, vista R7 | NU-MAC-0048-R7 nella cartella | `cerca.py --offerta 354-24` |
| Listino 2026 | 11.620 (nastro 8.850, tramoggia 570, cavalletto 1.800, quadro 400) | lordo 11.620 | prova C |
| Prezzo intermediario | 8.330 | 8.300 | conferma 354-24 |
| Prezzo senza il cliente nel rapporto | 8.156, -1,7% | 8.300 | `C_prezzi.csv` |
| Venduto | | 8.300 | commessa 8938 |
| Costo d'acquisto | 3.648 | materiali 3.545 (1,03) | commessa 8938 |
| Lavoro | 15,9 ore = 668 euro | rapportini 696 euro (-4%) | commessa 8938 |
| Distinta | 88 righe, 69 confermate, 5 da trovare, 3 da confermare | | |

Cosa notare:
- La tavola abbinata è la stessa che l'ufficio tecnico ha messo nella cartella dell'offerta.
- Il costo torna a 1,03 con 5 righe senza codice: kit centrale, telaio, kit quadro, passacavi del 7000 e flangia PAM100. Nel caso 1 i kit con codice hanno comunque prezzo vuoto in anagrafica: il costo sta nei componenti (colonna fonte_prezzo della distinta). Quindi il costo può reggere, ma non so dire se 1,03 sia un risultato o una coincidenza.
- Motore 2,2 kW, riduttore P075 e braccio di reazione sono "da confermare" (domanda N05).
- Il disegno quotato (foglio 2) è uno schema. Tramoggia e cavalletto sono disegnati a linee. Il foglio scrive "misure da verificare prima della produzione".

## Dove sbaglia, oltre i tre casi

Da tenere pronto se Alessandro chiede. Tutto dal volume 101, capitolo 2, e da `prove\risultati\`.

| Caso | Cosa succede | Fonte |
|---|---|---|
| NU 300, commessa 9322 (offerta 348-26, 300x2500) | costo 1.053 contro materiali 2.477: 0,43. Mancano i codici dei kit del 300 | `D_costi_commesse.csv` |
| NU 700, commessa 9369 (offerta 283-26, 700x4000) | costo 1.611 contro 3.392: 0,48 | `D_costi_commesse.csv` |
| Interasse 8000, offerta 172-25 Enochemical | fuori listino: prezzo prolungato, campo oltre il massimo 7500. Costo 2.969 contro 4.667: 0,64 | `D_costi_commesse.csv`, commessa 8735 |
| Offerta 052-25 Puleo, 500x5500 | prezzo previsto 8.303 contro 11.350: -26,8% | `C_prezzi.csv` |
| Offerta 339-26 Primec, 500x7000 | l'offerta dice 1,5 kW, il configuratore 2,2 kW (tavole). Quale sia la regola lo dice l'ufficio tecnico (N08) | `B_testi_offerte.csv` |
| Offerta 365-26 Enoveneta | quasi macchina senza impianto elettrico: il configuratore non ha la scelta "senza quadro" | `365-26.doc`, campi di `nu.py` |
| Ore di lavoro, tutte le larghezze | sotto i rapportini del 22% mediano, errore assoluto 43%. Non affidabili | volume 101, prova D |

## Traccia dal vivo, 3-4 minuti

Prima della call: doppio clic su `FAVRIN_98_configuratori\CONFIGURA.bat` (pagina 127.0.0.1:8798). Se la demo coclee l'ha già aperta, si usa quella. Tenere aperti `374-26.doc` e questa cartella.

1. **(20 s)** "Offerta vera di giugno, Tecno.pi, NU 500x5000 con variatore, tramoggia maggiorata e proboscide." Mostrare il Word 374-26.
2. **(40 s)** Famiglia NU. Interasse 5000, tramoggia maggiorata, variatore, proboscide, numero offerta e cliente. Configura. Il calcolo dura circa 5 secondi (registro: 5,1 s).
3. **(40 s)** Riquadro "Da sapere" e scheda Disegno: foglio 1 è la tavola NU-MAC-0044 vera, foglio 2 il disegno quotato con le altezze. Il DXF si apre in AutoCAD LT.
4. **(40 s)** Scheda Prezzo e costi: listino 2026 voce per voce, 11.695. Intermediario 8.390 contro 8.000 dell'offerta vera. Il rapporto 0,72 è misurato sulle offerte passate, non è una regola di sconto: gli sconti li decide Alessandro.
5. **(40 s)** Scheda Distinta: 86 righe con codici Onda, 71 confermate. Le 4 da trovare sono i kit del 5000: è la prima cosa da chiedere all'ufficio tecnico. Costo 3.269 contro 4.095 della commessa 9354.
6. **(30 s)** Scheda Testo d'offerta, accanto al Word: manca la proboscide. Chiudere con la tabella in alto: tre casi, prezzo entro il 5%, costo da 0,80 a 1,03, NU 300 e 700 non ancora prezzabili a costo.

## File

Cartella: `FAVRIN_101_configuratore_nu\demo_17-11\`

- `caso_N_...\` per ogni caso:
  - `NU-CFG-...dxf`: disegno per AutoCAD LT, circa 16 MB.
  - `..._f1.png` vista SolidWorks NU-MAC, `_f2.png` disegno quotato, `_f3.png` e `_f4.png` distinta.
  - `..._distinta.csv`: distinta con codici Onda, prezzi, stato e fonte di ogni riga.
  - `riepilogo.txt`: listino 2026 voce per voce, prezzo per canale, costo, ore, potenza, altezze, tavola, avvisi.
  - `testo_offerta_generato.txt`: uscita del programma, non riletta.
  - `risultato.json`: tutto l'output del programma.
- `DEMO_NU.html`: pagina da mostrare ad Alessandro, un file solo (917 kB), si apre con doppio clic senza server. Si rifà con `py -3 -I FAVRIN_101_configuratore_nu\demo_17-11\_sorgente\pagina_html.py`.
- `schermate\`: da 1 a 4 la pagina del configuratore col caso 374-26 (campi, disegno, listino e prezzo per canale, testo); da 5 a 7 la pagina HTML.
- `_sorgente\lancia_casi.py`: rifà i tre casi. Comando: `py -3 -I FAVRIN_101_configuratore_nu\demo_17-11\_sorgente\lancia_casi.py`.

Effetto della prova sulla pagina: la configurazione del 374-26 fatta dal browser ha scritto i suoi file in `FAVRIN_98_configuratori\uscite\` (`NU-CFG-500x5000_374-26.*`) e una riga in `uscite\registro_demo.csv` alle 21:48 del 16/11. È il comportamento normale della pagina. Il tempo di compilazione di quella riga (14 s) è mio, non di una persona.
