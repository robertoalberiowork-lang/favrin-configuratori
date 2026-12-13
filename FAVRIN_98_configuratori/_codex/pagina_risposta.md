Ho aggiornato **`pagina.html`** e **`demo_vasche.py`** con gruppi di campi più leggibili, modulo a scorrimento indipendente, cifre principali in evidenza e tabelle con numeri allineati a destra e intestazioni fisse. La stampa è predisposta per mostrare il risultato completo, con un foglio di disegno per pagina.

**Unica parola nuova**

Stampa

**Illustrazioni**

Ho generato e incorporato tre WebP da 800 × 600 pixel, tutti sotto 80 KB.

- **Coclea** — vista da `COC_2.jpg`, finitura inox da `COC_3.jpg`.
- **Nastro NU** — `NU.jpg`, macchina in primo piano.
- **Vasca** — vista da `VSS.png`, finitura inox da `VSA_VSB_2.png`.

Ho confrontato visivamente inquadratura, proporzioni e componenti visibili con i riferimenti. La verifica è visiva.

**Prove**

Ho verificato le API con `prova/server_finto.mjs`, i testi delle quattro schede rispetto all’originale, i link e i WebP incorporati. Per le vasche ho confrontato le espressioni Python e i segnaposto di formato. Python non era disponibile per eseguire il file.

Chrome senza finestra non è partito e la richiesta di autorizzazione non è andata a buon fine. Restano da verificare la resa a 1366 × 768 e 1280 × 720 e il PDF. I temporanei sono rimasti in `prova/.locale` perché anche la richiesta di rimozione è fallita.