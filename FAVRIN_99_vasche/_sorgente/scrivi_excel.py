# -*- coding: utf-8 -*-
"""Scrive regole_VS.xlsx. Il foglio Regole si rifa' da 02_regole.py; Carpenteria e Lavoro, se l'ufficio tecnico
li ha gia' modificati, si conservano come sono."""
import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

CAMPI = ["gruppo", "codice", "descrizione", "um", "quantita", "condizione", "prezzo", "fonte", "stato",
         "f1", "precisione", "richiamo", "err_qta", "n_stampe", "prezzo_anagrafica", "anno_prezzo", "kit"]

CARPENTERIA = [
    # nome, formula, unita, fonte, stato
    ("costo_inox_kg", "3.0", "euro/kg", "Listino Enologia 2026, foglio Vasche_calcolo (C1); fogli a mano 2026: 2,80-3,00", "confermato"),
    ("sp_fiancate", "SPL", "mm", "spessore scritto nell'offerta (2,0 o 2,5); se manca 2,5 per larghezza >= 2800 o bicoclea", "dedotto"),
    ("sp_testate", "SPL", "mm", "come le fiancate (Vasche_calcolo C3 = C4 in tutti i conteggi letti)", "dedotto"),
    ("sv_fiancate", "round((0.79 + 0.09 * (NCO - 1)) * (HS + HO + W), -1)", "mm", "7 conteggi (666_23 x2, 672_23, 714_23, 043_24, 610_26, 154_26): 0,70-0,88 di HS+HO+W, 1,2 su 154_26", "da confermare"),
    ("h_teste", "HO", "mm", "Vasche_calcolo C11 e C12; nei conteggi vicino all'altezza lato opposto", "da confermare"),
    ("larghezza_teste", "W", "mm", "Vasche_calcolo C7", "dedotto"),
    ("n_telai", "max(4, round(L / 700))", "N", "conteggi: 4000 -> 5 o 6, 5000 -> 7, 6000 -> 9", "dedotto"),
    ("t50_contorno", "round((1.1 + 0.15 * (NCO - 1)) * 2 * (HO + W), -1)", "mm per telaio", "conteggi: 10.663-12.300 monococlea, 9.400-15.000 bicoclea (28.900 in 666_23 bi non usato)", "da confermare"),
    ("t100_contorno", "round(1.05 * W, -1)", "mm per telaio", "conteggi: 2.400-4.500 (12.000 in 666_23 non usato)", "da confermare"),
    ("n_long50", "5 + (NCO - 1)", "N", "conteggi: 4-6 (10 nell'esempio del listino)", "da confermare"),
    ("n_long100", "2", "N", "conteggi: 1-3", "da confermare"),
    ("fattore_tubi", "1.12", "", "Vasche_calcolo C24", "confermato"),
    ("lung_tunnel", "600 if CH != 'nessuno' else 0", "mm", "Vasche_calcolo C30; offerte: tunnel 600", "confermato"),
    ("extra_kg", "0", "kg", "telaio rialzato, portellone, rinforzi: kg a mano", "da confermare"),
    ("fattore_bicoclea_kg", "1.77", "", "tarato da 03_prova.py su 7 consuntivi bicoclea 2022-2024: (materiali veri - commerciali) / carpenteria a peso", "dedotto"),
]

LAVORO = [
    ("ore_kg_officina", "0.073", "ore per kg di carpenteria", "tarato da 03_prova.py su 58 consuntivi monococlea 2022-2024 (rapportini / 41,5 euro); fogli a mano 0,094-0,105", "dedotto"),
    ("ore_fisse_officina", "0", "ore", "tarato da 03_prova.py (termine fisso della stessa retta)", "dedotto"),
    ("fattore_bicoclea_ore", "1.36", "", "tarato da 03_prova.py su 7 consuntivi bicoclea 2022-2024: ore vere / ore della retta sui kg della monococlea", "dedotto"),
    ("tariffa_officina", "41.5", "euro/ora", "fogli a mano 2026: 40-42 euro/ora (FAVRIN_89)", "confermato"),
    ("ore_disegno_fuori_griglia", "18", "ore", "fogli a mano 610_26 (20 h), 154_26 (15 h)", "dedotto"),
    ("ore_disegno_in_griglia", "4", "ore", "proposta FAVRIN_99: sezione gia' disegnata, si cambia solo la lunghezza", "da confermare"),
    ("tariffa_disegno", "50", "euro/ora", "fogli a mano 2026: disegni a 50 euro/ora", "confermato"),
    ("ricarico", "1.41", "prezzo / costo", "fogli a mano 2026: +41% ai rivenditori, +42% ai clienti finali (FAVRIN_89)", "confermato"),
]

GUIDA = [
    "Regole del configuratore vasche VS e VSS (FAVRIN_99). Si modificano qui, non nel programma.",
    "",
    "Foglio Regole: una riga per codice Onda (o kit). Il configuratore la mette in distinta quando la condizione e' vera.",
    "  quantita e condizione sono formule sulle variabili qui sotto; prezzo vuoto = prezzo d'anagrafica (colonna prezzo_anagrafica),",
    "  oppure una formula (es. la riga dei servizi).",
    "  stato: confermato (codice che c'e' quasi sempre quando la condizione e' vera, >= 10 stampe, e tiene sul 2024),",
    "    dedotto (tenuta sul 2024): ricavata fino al 2023 e giusta sulle stampe 2024; dedotto (peso trascurabile): meno di 30 euro a vasca;",
    "    da confermare (D4 o D6): domanda all'ufficio tecnico, nel volume FAVRIN_99. Colonna verifica: la misura che decide lo stato (06_chiudi_regole.py).",
    "  f1, precisione, richiamo: quanto bene la condizione separa le stampe con e senza quel codice (1 = sempre giusto).",
    "  err_qta: errore medio della formula della quantita' sulle stampe da cui e' ricavata.",
    "Foglio Carpenteria: il calcolatore a peso del listino (Vasche_calcolo) con le misure ricavate dalle misure della vasca.",
    "Foglio Lavoro: ore di officina e di disegno, tariffe e ricarico dei fogli a mano 2026.",
    "Foglio Griglia VSS: le sezioni proposte (05_griglia.py). Una vasca con W, HO e HS di una sezione e' 'in griglia': disegno a 4 ore invece di 18.",
    "Prezzo: il configuratore mostra il prezzo da offerte simili (prezzo vecchio x costo nuovo / costo vecchio, mediana delle 25 piu' vicine",
    "  degli ultimi 2 anni, prima lo stesso cliente) e accanto il costo x ricarico. VSA e VSB: listino 2026 lordo.",
    "",
    "Variabili: L lunghezza utile mm, LM = L/1000, W larghezza max base mm, HS altezza lato scarico, HO altezza lato opposto,",
    "  NCO numero coclee principali (1 o 2), D diametro coclea (300, 400, 500), KW potenza motore coclea, AP coclea antiponte (vero/falso),",
    "  KWAP potenza antiponte, CH chiusino ('pompa', 'centralina', 'manuale', 'nessuno'), SP sponda idraulica, LSP lunghezza sponda mm,",
    "  CENTR centralina 380 V, PROT protezione ('cancello', 'ribaltamento', 'nessuna'), QE quadro elettrico, VAR variatore meccanico,",
    "  INV inverter, GRIGLIA griglia di drenaggio, SCARICO ('lato', 'testa'), TELAI numero telai, SPL spessore lamiera.",
    "Funzioni: ceil, round, max, min, int, abs. Operatori: and, or, not, ==, !=, <, <=, >, >=.",
    "",
    "Le regole del foglio Regole sono ricavate dalle stampe Onda 2020-2024 (02_regole.py); le stampe 2025-2026 servono a provarle (03_prova.py).",
    "Rilanciare 02_regole.py rifa' il foglio Regole: le correzioni a mano vanno segnate nella colonna stato come 'corretto a mano' e si conservano.",
]


def _testata(ws, campi, larg):
    ws.append(campi)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="365F91")
    for i, w in enumerate(larg):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = w
    ws.freeze_panes = "A2"


def _leggi_foglio(path, nome):
    if not os.path.exists(path):
        return None
    try:
        wb = openpyxl.load_workbook(path)
        if nome not in wb.sheetnames:
            return None
        return [list(r) for r in wb[nome].iter_rows(values_only=True)]
    except Exception:  # noqa: BLE001
        return None


def scrivi(path, righe, fino, n_train):
    vecchi = {n: _leggi_foglio(path, n) for n in ("Carpenteria", "Lavoro", "Griglia VSS")}
    manuali = []
    vr = _leggi_foglio(path, "Regole")
    if vr:
        h = vr[0]
        for r in vr[1:]:
            d = dict(zip(h, r))
            if str(d.get("stato") or "").startswith("corretto a mano"):
                manuali.append(d)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Regole"
    _testata(ws, CAMPI, (26, 18, 46, 8, 24, 40, 30, 40, 14, 6, 9, 8, 8, 8, 10, 8))
    codici_man = {d.get("codice") for d in manuali}
    for r in righe:
        if r["codice"] in codici_man:
            continue
        ws.append([r.get(k) for k in CAMPI])
    for d in manuali:
        ws.append([d.get(k) for k in CAMPI])
    for nome, base in (("Carpenteria", CARPENTERIA), ("Lavoro", LAVORO)):
        w2 = wb.create_sheet(nome)
        if vecchi.get(nome):
            for r in vecchi[nome]:
                w2.append(r)
            presenti = {r[0] for r in vecchi[nome] if r}
            for r in base:              # voci nuove del programma che il foglio vecchio non ha
                if r[0] not in presenti:
                    w2.append(list(r))
            for c in w2[1]:
                c.font = Font(bold=True, color="FFFFFF")
                c.fill = PatternFill("solid", fgColor="365F91")
            for i, wd in enumerate((24, 52, 18, 70, 14)):
                w2.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = wd
        else:
            _testata(w2, ["nome", "formula", "unita", "fonte", "stato"], (24, 52, 18, 70, 14))
            for r in base:
                w2.append(list(r))
    if vecchi.get("Griglia VSS"):
        w3 = wb.create_sheet("Griglia VSS", 3)
        for r in vecchi["Griglia VSS"]:
            w3.append(r)
    g = wb.create_sheet("Come si usa")
    for t in GUIDA:
        g.append([t])
    g.append(["Fonte: %d stampe Onda di vasca fino al %d." % (n_train, fino)])
    g.column_dimensions["A"].width = 140
    wb.save(path)
