# Richiesta a Codex: resa grafica dei fogli coclee COC e nastri NU

Cartella di lavoro: `FAVRIN_98_configuratori\_codex\disegni_coc_nu\` (Codex lavora solo lì).
Preparata da Claude il 13/12/2026. Il testo qui sotto è il prompt mandato a Codex.

---

Sei in una cartella con una copia ridotta del codice che disegna i fogli tecnici di due configuratori di macchine (coclee COC e nastri elevatori NU) di un costruttore italiano di macchine per enologia. Il configuratore vero calcola misure e distinta; questo codice li mette su fogli A3 in DXF (per AutoCAD LT) e in PNG (anteprima identica al DXF). Il lavoro: rendere i fogli da ufficio tecnico, leggibili e stampabili in A3 e in A4 (A3 ridotto), **con le stesse misure e gli stessi dati**.

## File

- `favrin_config\foglio.py`: impaginazione comune (classi Foglio, Vista, Disegno; cornice, cartiglio, tabelle, quote; scrittura DXF con ezdxf e PNG con Pillow). **Si può modificare tutto.**
- `favrin_config\comuni.py`: si può modificare solo `fogli_distinta` (fogli della distinta delle coclee).
- `favrin_config\coc.py`: si possono modificare solo `disegna`, `_foglio_vista`, `_sezione`.
- `favrin_config\nu.py`: si possono modificare solo `disegna`, `_foglio_solidworks`, `_foglio_quotato`, `_foglio_distinta`.
- Il resto di `coc.py` e `nu.py` (parametri, `_ambiente`, `configura`, listino, ore, csv) non si tocca. `base.py`, `anagrafica.py`, `listino.py`, `regole.py`, `__init__.py` non si toccano (qui sono vuoti o ridotti).
- `casi\*.json`: quattro casi già calcolati (parametri `p`, ambiente `amb`, distinta `righe`). Non si toccano.
- `genera.py`: genera DXF e PNG dei casi. `py -3 genera.py --uscite dopo` scrive in `dopo\`.
- `confronta_dxf.py`: `py -3 confronta_dxf.py prima dopo` confronta numeri e testi dei DXF. Non si toccano né questi due né `prima\` (i fogli di oggi, per confronto).
- `favrin_config\dati\viste_nu\NU-MAC-0044.*`: **segnaposto** della tavola SolidWorks che il configuratore vero incolla nel foglio 1 del NU (94.099 segmenti, si importano così come sono). Il segnaposto ha la stessa estensione della tavola vera.

Ambiente: Windows, Python 3.14, ezdxf 1.4.5, Pillow 12.3, numpy 2.4. Nessun pacchetto nuovo, niente internet. Font disponibili: `C:\Windows\Fonts\arial.ttf`, `arialbd.ttf`.

## Vincoli (tutti obbligatori)

1. **Stesse misure e stessi dati.** Ogni quota, ogni valore delle tabelle dati e della distinta, i campi del cartiglio restano quelli di oggi, calcolati nello stesso modo dagli stessi campi di `amb`, `p`, `righe`. Non inventare componenti, misure o quote nuove che non vengano dai dati; non cambiare la geometria quotata (lunghezze, altezze, larghezze, angoli). Le parti schematiche (motore, tramoggia, appoggi) si possono rendere più leggibili senza cambiarne le misure.
2. Formato dei numeri invariato (niente separatore delle migliaia, niente arrotondamenti diversi). La virgola decimale al posto del punto negli angoli è ammessa.
3. Nessun valore troncato: oggi la tabella taglia i testi lunghi con un punto (`tabella`) e `nu._foglio_quotato` taglia a 34 caratteri tramoggia e cavalletto. I valori vanno scritti interi (colonna più larga, testo più stretto o a capo su due righe).
4. Interfaccia invariata: `coc.disegna(p, amb, righe, codice)` ritorna un `Disegno`; `nu.disegna(p, amb, righe, codice)` ritorna `(Disegno, info)`; `Disegno.salva_dxf(path)` e `Disegno.salva_png(path, indice, larghezza_px)` con gli stessi argomenti; numero e ordine dei fogli uguali (COC: vista quotata, distinta; NU: tavola SolidWorks, vista quotata, distinta 1, distinta 2). I metodi di `Foglio` e `Vista` possono avere argomenti nuovi solo facoltativi.
5. `coc.py` non deve importare `nu.py` (c'è un test).
6. La distinta tiene le sette colonne di oggi (Pos, Codice, Descrizione, UM, Q.ta, Prezzo, Stato), in ordine di posizione. Nei casi di prova la colonna Prezzo è vuota; nel configuratore vero è piena e deve restare leggibile (numeri con due decimali e virgola, allineati a destra).
7. La tavola SolidWorks del foglio 1 NU non si scala e non si modifica: si può solo spostare. Il riquadro con i dati della configurazione sopra la tavola si può rifare. Se il foglio 1 non sta in A3 (oggi l'altezza supera 297 mm), dillo nella risposta e scegli la soluzione più pulita senza scalare la tavola.
8. **DXF per AutoCAD LT (niente LISP):** resta R2018, deve passare `doc.audit()` senza errori. Le quote restano geometria più TEXT come oggi (niente entità DIMENSION), così PNG e DXF restano uguali. Layer di oggi mantenuti (1QUOTE, 2ASSI, 3TESTO, 4NASCOSTA, 5SEZIONE, 6CORNICE, CARTIGLIO, DISTINTA, MACCHINA, SOLIDWORKS, TRATTEGGIO); se ne servono altri, aggiungili. Il blocco `CARTIGLIO_FAVRIN_CFG` con gli attributi resta. Spessori di linea assegnati ai layer (lineweight), in modo che la stampa da LT con stili colore normali esca con linee grosse per la macchina e la cornice, sottili per quote, assi e tratteggi. Tipi di linea CENTER e DASHED visibili alla scala del foglio (scala del tipo di linea adatta ai mm di carta). Stile di testo con un font che LT ha sicuramente (Arial TTF o un SHX standard), non OpenSans. Il DXF scritto a mano per i segmenti importati (`salva_dxf`, ramo `grezzi`) deve continuare a funzionare.
9. PNG uguale al DXF: stesse entità, spessori in proporzione ai lineweight, testi della stessa altezza.

## Cosa migliorare (visto sui fogli in `prima\`)

- **Cartiglio** (`Foglio.cornice`): oggi le etichette sono alte 1,4 mm, la scritta FAVRIN esce dal suo riquadro, la riga con l'indirizzo sta sopra il cartiglio senza riquadro. Rifarlo pulito, da ufficio tecnico: riquadri allineati, etichette leggibili, campi Denominazione, Codice, Offerta, Cliente, Data, Scala, Disegno, Revisione, Foglio n di m se ti è comodo. Stessi valori.
- **Altezze di testo**: niente sotto 2,5 mm sul foglio A3 per quote e tabelle (resta leggibile stampato in A4), 3,5-5 mm per i titoli. Le etichette del cartiglio possono stare a 1,8-2 mm.
- **Viste**: oggi la vista laterale della coclea occupa un angolo del foglio, la sezione della canala è piccola e lontana, grandi spazi vuoti. Disporre le viste in modo proporzionato e bilanciato nell'area utile (fuori dal cartiglio e dalle tabelle), con la scala scelta per riempire bene il foglio, titolo di ogni vista con la sua scala (es. «VISTA LATERALE 1:40», «SEZIONE CANALA 1:15»). Se cambi la scala della vista, cambia anche la scala del cartiglio di conseguenza.
- **Quote**: frecce e testi proporzionati, testo che non tocca la linea e non si sovrappone alla macchina o ad altre quote, linee di richiamo con un piccolo distacco dall'oggetto. Angolo d'inclinazione con un arco di quota invece del testo isolato. Il testo «7,5 kW» oggi si sovrappone al motore.
- **NU, foglio 2**: la quota 2150 attraversa la vista dall'alto, le quote dell'interasse e delle altezze sono lontane dall'oggetto, la tabella dati tocca la cornice in alto. Mettere ordine: vista laterale e vista dall'alto allineate, quote vicine e non sovrapposte, tabella dati in un riquadro con margine.
- **Tabelle** (dati della configurazione e distinta): intestazione distinguibile (grassetto o fondo grigio chiaro se lo fai in entrambe le uscite, altrimenti linea più spessa), margini interni, numeri allineati a destra, colonne di larghezza adatta al contenuto, righe di altezza costante. La riga «Dato / Valore» come intestazione si può togliere se il titolo della tabella basta.
- Linee: assi in tratto-punto sottile, parti nascoste tratteggiate sottili, contorni della macchina grossi, cornice grossa.
- Nota in basso «Disegno generato dalle regole: misure da verificare prima della produzione.»: resta, ben posizionata.

## Come controllare prima di consegnare

1. `py -3 genera.py --uscite dopo` senza errori.
2. `py -3 confronta_dxf.py prima dopo`: nessun numero «SOLO PRIMA», a parte la scala se l'hai cambiata (spiegalo). Testi solo dopo ammessi se sono titoli, etichette o valori prima troncati.
3. Guarda tu i PNG in `dopo\` (fogli `_f1`, `_f2`, ...): niente sovrapposizioni, niente testi fuori dai riquadri.
4. Apri ogni DXF con `ezdxf.readfile` e `audit()`: zero errori.

## Risposta

Scrivi nel file di risposta, in italiano, corto: cosa hai cambiato file per file e funzione per funzione; l'esito di `confronta_dxf.py` incollato; cosa non sei riuscito a fare e perché. Lascia `dopo\` con i fogli generati.
