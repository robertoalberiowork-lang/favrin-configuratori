# Richiesta: resa grafica dei disegni schematici delle vasche a coclea (DXF e PNG)

Lavori nella cartella corrente. Contiene:

- `disegno_vs.py`: il codice che disegna la tavola (DXF con ezdxf, anteprima PNG con matplotlib). **È l'unico file che puoi modificare.**
- `casi.json`: i dati d'ingresso di tre casi reali (vasca su misura VSS 7000x3000, vasca di listino VSA L4000, vasca di listino VSB L4000), cioè gli argomenti che il programma passa a `disegna(p, v, righe, carpe, codice, out_dxf)`.
- `prima\`: i tre DXF e PNG prodotti oggi dal codice attuale. Guardali: sono il punto di partenza.
- `prova_disegni.py`: disegna i tre casi in `out\` con il tuo `disegno_vs.py`.
- `controlla_numeri.py`: confronta i numeri dei DXF di `prima\` e `out\` (quote, cartiglio, numeri dei testi).

Non modificare `casi.json`, `prima\`, `prova_disegni.py`, `controlla_numeri.py`. Non creare file fuori da questa cartella. Niente rete, niente pacchetti nuovi: solo Python standard, ezdxf, matplotlib, numpy.

## Obiettivo

Oggi i fogli sono schemi poco leggibili: testi minuscoli o sovrapposti (distinta, "lato opposto"/"lato scarico", la riga sopra il cartiglio), cartiglio piccolo, nessuno spessore di linea, quote deboli, PNG a bassa risoluzione. Li vogliamo come **tavole A3 da ufficio tecnico**, leggibili a video e stampate su A3:

1. **Cornice e cartiglio.** Cornice A3 con margini regolari (bordo 10 mm, 20 mm a sinistra per la rilegatura se vuoi), eventuale riquadro di riferimento. Cartiglio in basso a destra ben proporzionato e leggibile: tutte le voci di oggi (DENOMINAZIONE, CODICE, REVISIONE, OFFERTA, COMMESSA, DATA, SCALA, DISEGNO) restano attributi del blocco cartiglio con gli stessi nomi e gli stessi valori; puoi aggiungere testi fissi (formato A3, unità mm, "disegno schematico, non costruttivo", proiezione). La riga "FAVRIN S.r.l. - Bigolino di Valdobbiadene (TV)" resta.
2. **Quote.** Stile di quotatura dedicato (per esempio `FAVRIN`) con frecce chiuse o tratti obliqui, testo 2,5-3,5 mm sulla carta, linee di richiamo staccate dal pezzo, scala del dimstyle (`dimscale`) pari alla scala del foglio, così in AutoCAD le quote nuove escono uguali. Le quote non si sovrappongono a testi o linee.
3. **Spessori di linea.** Per layer: contorni macchina e sezione 0,50 mm; dettagli 0,35; testi 0,25; quote, assi, nascoste 0,18; cornice 0,70; cartiglio 0,35/0,50. Tipi di linea CENTER per gli assi e DASHED per le nascoste, con scala del tipo di linea coerente con la scala del foglio (si devono vedere i tratti, non una linea piena).
4. **Viste.** Vista laterale e sezione alla stessa scala, allineate (stessa linea di terra), distanziate in modo regolare, titoli delle viste sotto ciascuna e centrati. Le scritte di servizio ("lato opposto", "lato scarico", "chiusino idraulico", "coclea antiponte", "protezione a cancello", kW del motore) leggibili e non sovrapposte; se serve, con una linea di richiamo (leader).
5. **Dati e distinta.** Il blocco dei dati (lamiera, carpenteria, telai, nota "non costruttivo") e la distinta come tabelle con righe e colonne (pos, codice, descrizione, q.tà), testo almeno 1,8 mm sulla carta, colonne che non si accavallano. Oggi la distinta mostra solo una parte delle righe e scrive "... altre N righe": **devi mostrare almeno tutte le righe che si vedono oggi, meglio tutte**; se proprio non entrano, mantieni la riga "... altre N righe nella distinta del configuratore" con N giusto.
6. **PNG.** Anteprima su fondo bianco, linee nere (o grigio per quote e assi), con gli spessori di linea visibili, proporzione A3, risoluzione circa 200 dpi, tempo per caso sotto i 10 secondi.

## Vincoli che non si toccano

- **Stesse misure.** Tutte le misure sono quelle di oggi: L utile, W, altezze HO e HS, altezza totale (650 + HO), diametro della coclea, posizioni di telai, motore, tunnel di scarico, antiponte. Non cambiare le costanti geometriche (650 da terra, 900 motoriduttore, 600 tunnel, raggio della canala D/2+25, ecc.) né i dati d'ingresso. Ogni quota di oggi deve restare, con lo stesso numero, e il numero scritto deve coincidere con la misura vera della quota (niente testo forzato diverso dalla geometria). Puoi aggiungere quote nuove solo se calcolate dagli stessi dati (per esempio 650 del telaio, la lunghezza del tunnel).
- **Stessi testi e numeri.** Il contenuto dei testi resta (puoi cambiarne posizione, altezza, impaginazione e anche togliere il troncamento delle descrizioni); i numeri che compaiono oggi nei testi devono comparire anche dopo.
- **Interfaccia.** `disegna(p, v, righe, carpe, codice, out_dxf)` restituisce un dizionario con almeno la chiave `"scala"` (intero, il denominatore della scala); `anteprima(dxf, png)` scrive il PNG. Il chiamante non cambia. Le scale ammesse restano quelle normalizzate (1:20 ... 1:75, puoi aggiungere 1:100).
- **AutoCAD LT senza LISP.** Il DXF deve aprirsi e restare modificabile in AutoCAD LT: formato R2018 (o R2013), tutto nello spazio modello come oggi (cornice e cartiglio scalati), nessun oggetto proxy, nessun dato che serva a un programma esterno. Solo entità standard: LINE, LWPOLYLINE, CIRCLE, ARC, TEXT, MTEXT semplice, DIMENSION con stile di quotatura, LEADER o MULTILEADER semplice, INSERT con ATTRIB, HATCH se serve. Stili di testo con caratteri presenti in ogni AutoCAD/Windows (per esempio `isocp.shx`, `romans.shx` o Arial), nessun file di carattere esterno. I layer di oggi restano con i loro nomi (`1QUOTE`, `2ASSI`, `3TESTO`, `4NASCOSTA`, `5SEZIONE`, `6CORNICE`, `CARTIGLIO`, `DISTINTA`, `MACCHINA`); puoi aggiungerne altri. Spessori di linea impostati sui layer (e `$LWDISPLAY` attivo).
- Niente nomi di clienti né numeri d'offerta inventati: il campo OFFERTA prende il valore che arriva in `p`.

## Come verificare

```
py -3 -I prova_disegni.py
py -3 -I controlla_numeri.py prima out
```

`controlla_numeri.py` deve finire con `ESITO: OK`. Guarda i tre PNG in `out\` accanto a quelli di `prima\` e correggi finché sono puliti (nessuna scritta sovrapposta, niente fuori cornice). Se nella tua sandbox Python non parte, dillo chiaramente nella risposta: i controlli li rifaccio io.

## Risposta

Alla fine scrivi in breve: cosa hai cambiato, l'esito di `controlla_numeri.py` (copiato), le quote aggiunte, i punti che non sei riuscito a sistemare, e ogni scelta che può dare fastidio in AutoCAD LT.
