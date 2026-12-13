Lavori solo dentro la cartella di lavoro in cui ti trovi. Non leggere né cercare altri file del computer. Non serve il web.

# Richiesta: resa grafica delle pagine dei configuratori

## Cosa sono

Due pagine web locali, usate su un PC da un ufficio commerciale di un'azienda che costruisce macchine in acciaio inox (coclee, nastri elevatori, vasche a coclea). La persona sceglie la macchina, scrive le misure, preme Configura e ottiene prezzi, costi, distinta, disegno e testo d'offerta.

File in questa cartella:

- `pagina.html`: pagina con tre famiglie (nastro NU, coclea COC, vasca VS). Il contenuto si costruisce in JavaScript con le risposte del server. **Da migliorare.**
- `demo_vasche.py`: seconda pagina, solo vasche, fatta in Python: il CSS è nella costante `CSS`, l'HTML nelle funzioni `modulo()`, `risultato()`, `pagina()`. **Da migliorare solo CSS e HTML**, vedi sotto.
- `server_riferimento.py`: il server di `pagina.html`. Solo da leggere, per capire le risposte JSON. Non modificarlo.
- `originali\`: copia dei due file com'erano. Non modificarla.
- `schermate_esempio\`: schermate delle pagine di oggi a 1366 px di larghezza (`*_portatile.png` = solo la parte visibile su un portatile, le altre = pagina intera), e l'HTML generato della pagina vasche (`8799_*.html`). Costi, clienti e numeri d'offerta sono stati nascosti (•••, "nascosto", 000-00): nella pagina vera ci sono numeri.
- `riferimenti_foto\`: foto vere delle macchine (dal sito pubblico dell'azienda), per il punto 3.

## 1. Obiettivo

Pagina più leggibile e professionale per un ufficio commerciale:

- **Gruppi di campi chiari**: i fieldset del modulo ben distinti, etichette leggibili, campi allineati, sì/no ben riconoscibili.
- **Risultato in evidenza**: le cifre principali (prezzo, listino, netto) si vedono subito; gli avvisi "Da sapere" visibili ma non invadenti; tabelle con numeri allineati a destra, righe leggibili, intestazioni ferme quando si scorre.
- **Uso su schermo portatile** (1366×768 e 1280×720): il modulo è lungo, quindi la colonna del modulo deve poter scorrere da sola (o restare fissa) mentre il risultato resta visibile; niente scorrimento orizzontale della pagina.
- **Stampa pulita** (`@media print`): si stampa il risultato, non il modulo né i comandi; tabelle che non si spezzano a metà riga, intestazioni ripetute; ogni foglio di disegno su una pagina; colori sobri.
- Stile sobrio, industriale, colori pochi (il blu di oggi va bene come colore principale), buon contrasto, carattere di sistema (Segoe UI). Nessuna libreria esterna, nessun font scaricato: le pagine devono funzionare senza internet.

## 2. Cosa non deve cambiare (verrà controllato file contro file)

In `pagina.html`:

- gli `id` usati dal codice: `famiglia`, `modulo`, `vai`, `stato`, `risultato`, i campi `p_<nome>`, i fogli `f0`, `f1`...;
- le chiamate: `GET /api/famiglie`, `GET /api/parametri?f=...`, `POST /api/configura` con il corpo `{famiglia, parametri, secondi_compilazione}`; i link `url_dxf`, `url_csv`, `url_testo`, `url_png`;
- la logica: come si leggono i valori dei campi, il tempo di compilazione (`T_COMPILA`), i calcoli di formato (`euro`, `num`, `esc`), quali dati si mostrano e in che ordine dentro ogni scheda;
- le quattro schede (Disegno, Distinta, Prezzo e costi, Testo d'offerta) e il pulsante per copiare il testo;
- **tutti i testi visibili, parola per parola** (etichette, titoli delle colonne, frasi come "listino 2026 lordo", "Dato misurato sulle offerte passate, non una regola di sconto.", "Da sapere", ecc.). Puoi aggiungere al massimo poche parole di interfaccia nuove (per esempio "Stampa"), elencate nella risposta.
- Puoi cambiare struttura HTML, classi e CSS, aggiungere un pulsante Stampa (`window.print()`), mettere le cifre in una disposizione diversa.

In `demo_vasche.py`:

- tocca solo la costante `CSS` e le stringhe HTML dentro `modulo()`, `risultato()`, `pagina()`;
- restano uguali: il modulo `GET /configura`, i `name` dei campi, il campo nascosto `_inviato`, i link `/file?n=...`, tutte le espressioni Python che calcolano o formattano i valori (`euro(...)`, `r[...]`, cicli, condizioni), la classe `Gestore`, `main()`, gli import;
- stessi testi visibili, parola per parola, come sopra;
- il file deve restare Python valido (se non puoi eseguire Python, controlla con attenzione apici e `%`: ogni `%s` deve restare abbinato al suo valore).

## 3. Illustrazione per famiglia (generazione d'immagini)

Se hai lo strumento di generazione d'immagini, usalo per fare **un'illustrazione per famiglia**:

- coclea: riferimento `riferimenti_foto\COC_2.jpg` (elevatore a coclea) e `COC_3.jpg` (trasportatore a coclea in vasca);
- nastro NU: `riferimenti_foto\NU.jpg` (nastro elevatore con tappeto blu);
- vasca: `riferimenti_foto\VSS.png` (vasca a coclea, disegno 3D) e `VSA_VSB_2.png`.

Regole:

- **La macchina non deve cambiare forma**: stesse proporzioni, stessi pezzi (telaio, gambe, ruote, tramoggia, motore, coclea, tappeto), stessa vista. Niente pezzi inventati, niente pezzi tolti.
- Stile illustrazione tecnica pulita, acciaio inox, sfondo chiaro uniforme, senza testo, senza marchi, senza persone.
- Salva in `illustrazioni\` come WebP: `coclea.webp`, `nastro_nu.webp`, `vasca.webp`, circa 800×600, sotto 80 KB ciascuna.
- Mostrale piccole nella pagina, vicino al nome della famiglia scelta (in `pagina.html` cambia con la famiglia; in `demo_vasche.py` la vasca), senza togliere spazio ai dati; nascoste in stampa.
- Le pagine non possono leggere file a parte: incorporale come `data:image/webp;base64,...` (in `pagina.html` dentro il file; in `demo_vasche.py` in una costante nuova accanto a `CSS`).
- **Se lo strumento di generazione d'immagini non c'è o non funziona, scrivilo chiaramente nella risposta** e non sostituirlo con disegni fatti a mano o SVG: lascia le pagine senza illustrazione.

## 4. Prove

- Per provare `pagina.html` senza il server vero puoi fare in `prova\` un piccolo server finto (per esempio in Node) che risponde con dati inventati della stessa forma (vedi `server_riferimento.py` e le schermate). Non mettere dati inventati dentro `pagina.html`.
- Guarda il risultato a 1366×768, 1280×720 e in anteprima di stampa (PDF), se puoi con Chrome senza finestra, e lascia le schermate in `prova\`.

## 5. Risposta finale

In italiano, in Markdown, breve:

1. cosa hai cambiato nelle due pagine;
2. le parole nuove di interfaccia, una per riga;
3. generazione d'immagini: c'era o no, con che riferimento hai fatto ogni illustrazione, cosa hai controllato perché la macchina non cambi forma;
4. le prove fatte e cosa non hai potuto provare.
