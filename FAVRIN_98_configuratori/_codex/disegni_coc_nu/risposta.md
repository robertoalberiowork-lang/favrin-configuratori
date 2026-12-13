# Fogli tecnici COC e NU

- **`foglio.py`** — `Foglio.cornice` rifà il cartiglio e include l’indirizzo nel riquadro. `Foglio.tabella` dimensiona il testo intero e allinea i numeri a destra. `Foglio.quota`, `Foglio.quota_angolare` e `Vista.quota` gestiscono frecce, distacchi, richiami e archi. `Disegno.distinta` impagina le sette colonne con prezzi a due decimali. `salva_dxf`, `_dxf_foglio` e `salva_png` usano Arial, tipi di linea in millimetri di carta e spessori per layer.
- **`comuni.py`** — `fogli_distinta` usa l’impaginazione comune.
- **`coc.py`** — `disegna` mantiene la denominazione per intero. `_foglio_vista` ricolloca le viste, le quote, la potenza del motore e i dati. `_sezione` conserva la geometria della canala.
- **`nu.py`** — `_foglio_solidworks` trasla la tavola e rifà il riquadro superiore. `_foglio_quotato` allinea le viste, quota l’interasse tra gli stessi tamburi in posizione alta, porta la quota trasversale all’esterno, aggiunge gli archi e riporta per intero tramoggia e cavalletto. `_foglio_distinta` usa l’impaginazione comune.

Il primo foglio NU usa un formato dedicato di **420 × 362 mm**. La tavola SolidWorks è alta 301,35 mm già prima di cornice e riquadro, quindi la stampa in A3 richiede una riduzione. Il DXF conserva la scala d’importazione.

## Confronto DXF

Il confronto eseguito dall’utente ha confermato le misure del primo giro. Le variazioni di scala di quel giro sono riportate qui sotto.

| Caso | Vista laterale | Sezione |
|---|---|---|
| COC B400 | 1:30 | 1:50 → 1:30 |
| COC U400 | 1:40 → 1:50 | 1:15 → 1:10 |
| COC V400G | 1:40 → 1:35 | 1:40 → 1:25 |
| NU quotato | 1:30 → 1:35 | |

## Verifiche del primo giro

L’utente ha generato i fogli in `dopo_giro1/` e ha confermato che l’audit dei quattro DXF ha riportato zero errori. Ha inoltre verificato il configuratore con i prezzi in distinta e la tavola SolidWorks completa.

## Secondo giro

- **Cartiglio.** I divisori attraversano le tre righe inferiori alle stesse ascisse. Sul foglio da 420 mm, Offerta, Data e Scala partono dal divisorio a x = 258 mm. La colonna Revisione parte a x = 310 mm. La denominazione occupa la riga intera riservata ai dati.
- **NU, foglio 2.** I due archi di quota partono dall’orizzontale per il centro del tamburo di coda e terminano sugli assi delle due posizioni del nastro. Quello interno riporta 24.7° e quello esterno 42.9°, relativo alla posizione alta tratteggiata. I testi sono sopra l’orizzontale, oltre gli appoggi. «VISTA DALL’ALTO» ha circa 9 mm di distacco dalle ruote nel caso 500×5000, che resta in scala 1:35.
- **COC, foglio 1.** Le viste laterali e le sezioni, con le loro quote e i titoli, sono centrate nello spazio sopra la tabella. Le sezioni sfruttano lo spazio disponibile a destra e passano a 1:25 per B400, 1:5 per U400 e 1:20 per V400G. Le scale laterali dei tre casi restano rispettivamente 1:30, 1:50 e 1:35.
- **Distinte.** L’impaginazione riserva 2,5 mm per lato in ogni cella, anche in testata. Gli ancoraggi di Prezzo e Stato distano 5 mm attraverso il divisorio.

Ho controllato le coordinate in millimetri di carta usando i dati dei casi e i PNG del primo giro. Per questo giro restano da eseguire la generazione dei DXF e dei PNG, il confronto e l’audit. Nel confronto dei COC sono attese le variazioni di scala delle sezioni.
