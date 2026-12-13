# -*- coding: utf-8 -*-
"""Scrive FAVRIN_98_Domande_disegnatori.xlsx: solo le domande che chiudono le regole NU e COC.

    py -3 -I _sorgente\\04_domande.py

La colonna "Dove va la risposta" dice quale foglio di regole_NU.xlsx o regole_COC.xlsx si aggiorna.
"""
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
OUT = os.path.join(VOL, "FAVRIN_98_Domande_disegnatori.xlsx")

DOMANDE = [
    # (n, famiglia, argomento, domanda, cosa sblocca, cosa c'e' oggi, dove va la risposta)
    ("D01", "NU", "Codici NU 300 e 700",
     "Quali sono i codici dei kit NU 300 e NU 700: carpenteria anteriore e posteriore, kit centrale, telaio, moduli di fondo, "
     "tamburi di tiro e di rinvio, raschiatore, lamiere supporto tappeto, tramoggia standard?",
     "Distinta completa per 72 voci NU su 309 delle offerte 2024-2026 (60 da 300, 12 da 700). Oggi queste righe escono 'da trovare'.",
     "Codici completi solo per il NU 500 (stampa 7556). Del NU 300 c'e' solo lo scivolo rotante (403-24).",
     "regole_NU, foglio Distinta"),
    ("D02", "NU", "Interasse 3500 e moduli di fondo",
     "Con interasse 3500 la parte centrale e' 2500 mm e i moduli di fondo sono da 1500, 2000 e 3000: quale modulo si usa per i 500 mm che mancano? "
     "La parte centrale e' sempre interasse meno 1000?",
     "Fondo corretto per gli interassi che non si chiudono con i moduli (3500, 5500, 6500...).",
     "Regola dedotta dalla 7556 (4500 = 1000 + 3500). La stampa 734-23 (telaio L=6000) non la conferma ne' la smentisce.",
     "regole_NU, foglio Distinta (righe Struttura)"),
    ("D03", "NU", "Codici per le altre lunghezze",
     "Telaio, kit centrale, kit quadro elettrico e tubo passacavi hanno un codice per ogni lunghezza o si disegnano ogni volta? "
     "Se esistono, serve l'elenco per interasse.",
     "Le righe che oggi valgono solo per interasse 4500.",
     "Codici solo per il 4500 (7556) e il telaio L=6000 (734-23).",
     "regole_NU, foglio Distinta"),
    ("D04", "NU", "Cavalletto per interasse",
     "Quale cavalletto si monta per ogni interasse (L=3500, 5500, 7000, rinforzato)? Qual e' il codice del kit cavalletto L=3500?",
     "Scelta automatica del cavalletto e prezzo del kit L=3500.",
     "Regola dedotta: fino a 3500 L=3500, fino a 5000 L=5500, fino a 7500 L=7000, oltre rinforzato (tabella SolidWorks 535-25).",
     "regole_NU, foglio Distinta (righe Cavalletto)"),
    ("D05", "NU", "Motore 2,2 e 3 kW e inverter",
     "Per i NU da 2,2 e 3 kW: riduttore, flangia PAM100 e braccio di reazione sono quelli della riga 2,2 kW del foglio Motori? "
     "Qual e' il codice dell'inverter 2,2 kW?",
     "Motorizzazione dei NU lunghi e quadro con inverter oltre 1,5 kW.",
     "Dedotto dai disegni 346-24 e 293-24; inverter 2,2 kW senza codice.",
     "regole_NU, fogli Motori e Distinta"),
    ("D06", "NU", "Viste SolidWorks NU-MAC",
     "Si puo' esportare in DWG la tavola NU-MAC per tutte le taglie di serie, compreso il NU 700?",
     "Tavola SolidWorks della taglia giusta in ogni offerta; oggi si usa la piu' vicina.",
     "Sette tavole trovate in archivio: NU 300 da 3000, 3500, 4500; NU 500 da 3000, 3500, 5000, 7000. Nessuna del NU 700.",
     "cartella favrin_config\\dati\\viste_nu"),
    ("D07", "NU", "Kit su richiesta",
     "Tramogge diverse dalla standard (maggiorata, ribaltamento, cernita, 1800x1800), cavalletto fisso su ruote o piedini, scivolo rotante per NU 500 e 700: "
     "c'e' un codice kit o si disegnano ogni volta?",
     "Distinta delle varianti piu' frequenti nelle offerte.",
     "Prezzo di listino presente; codici assenti.",
     "regole_NU, foglio Distinta"),
    ("C01", "COC", "Gruppo di comando standard",
     "Per ogni albero (60, 90, 114, 168) e potenza, quale riduttore e quale trasmissione sono lo standard di oggi?",
     "Distinta di motorizzazione: e' la parte che pesa di piu' sul costo e quella con piu' codici mancanti.",
     "Nelle 22 stampe ci sono almeno sei serie diverse (NMRV, B083, B103, B123, S102, H082). Il foglio Motori ha una riga per albero e potenza, "
     "tre righe da confermare e una da trovare.",
     "regole_COC, foglio Motori"),
    ("C02", "COC", "Potenza e supporti",
     "Con quale criterio si sceglie la potenza (lunghezza, inclinazione, portata, prodotto)? E il numero di supporti intermedi?",
     "Regola rifatta il 15/11 sulle offerte 2017-2023 e provata sulle 2024-2026 mai viste: potenza uguale nel 54% dei casi e "
     "entro un gradino nell'86%; supporti uguali nell'81%. Oltre non si va senza il criterio: la portata non e' scritta in nessuna offerta.",
     "Foglio Potenze per tipo, canala, diametro e prodotto (i raspi hanno in media il 16% di potenza in meno, la vinaccia il 9% in piu'); "
     "foglio Supporti per canala e diametro (per U400: primo supporto oltre 4750 mm, poi uno ogni 5250).",
     "regole_COC, fogli Potenze e Supporti"),
    ("C03", "COC", "Senso della spira",
     "Come si sceglie la spira destra o sinistra (lato motore, senso di marcia)?",
     "Codice della spira giusto in distinta.",
     "Oggi la prova non conta il senso SX/DX.",
     "regole_COC, foglio Canale"),
    ("C04", "COC", "Misure U600 e B500",
     "Larghezza, altezza e tubo del telaio della canala U600 e della bicoclea B500.",
     "Disegno quotato e peso della canala per queste due sezioni.",
     "Misure dedotte dalle sezioni vicine.",
     "regole_COC, foglio Canale"),
    ("C05", "COC", "Peso e costo della canala",
     "Quanto pesa al metro la canala di ogni sezione e quanto costa al kg il taglio laser con piega?",
     "Costo della carpenteria della coclea, oggi stimato.",
     "Peso da stima geometrica; prezzo 3,2 euro al kg come la lamiera AISI304 della stampa 7556.",
     "regole_COC, foglio Canale (colonna kg_m) e Distinta"),
    ("C06", "COC", "Tronconi e giunzioni",
     "Lunghezza massima del troncone: 9 m come nel listino o 9,5 m come nelle offerte? "
     "Le giunzioni dell'albero senza supporto sono comprese nel prezzo di listino o vanno aggiunte?",
     "Numero di tronconi e prezzo delle coclee oltre 6 m.",
     "Regola dalle offerte: tronconi 92% uguali con 9,5 m; giunzioni = lunghezza / 6000 arrotondato per eccesso, meno uno.",
     "regole_COC, fogli Listino e Distinta"),
    ("C07", "COC", "Carpenterie a disegno",
     "Coperture, flange di giunzione, tramoggia di carico, scarico, cavalletto, cofano e scivolo: c'e' un codice per sezione o si disegnano ogni volta?",
     "Sette righe di distinta che oggi escono 'da trovare'.",
     "Prezzo di listino presente per quasi tutte; codici assenti.",
     "regole_COC, foglio Distinta"),
    ("C08", "COC", "Supporti non scritti nell'offerta",
     "Quando l'offerta di una coclea lunga non scrive i supporti intermedi, ci sono lo stesso? Il loro prezzo e' gia' dentro quello della canala?",
     "Prezzo giusto delle coclee oltre 5 m e numero di supporti in distinta.",
     "201 voci su 503 del 2024-2026 non li scrivono; il loro prezzo torna meglio contando zero supporti (errore mediano 10,8%) "
     "che contandoli dalla regola (15,5%).",
     "regole_COC, fogli Supporti e Listino"),
]

TITOLI = ["N.", "Famiglia", "Argomento", "Domanda", "Cosa sblocca", "Cosa c'e' oggi", "Dove va la risposta", "Risposta", "Chi", "Data"]
LARGHEZZE = [6, 8, 20, 55, 38, 45, 24, 45, 10, 10]


def main():
    wb = Workbook()
    ws = wb.active
    ws.title = "Domande"
    ws.append(["FAVRIN_98 - Domande per l'ufficio tecnico sui configuratori NU e coclee"])
    ws["A1"].font = Font(bold=True, size=13)
    ws.append(["Solo le domande che servono a chiudere le regole. Le risposte vanno nei fogli indicati in regole_NU.xlsx e regole_COC.xlsx."])
    ws.append([])
    ws.append(TITOLI)
    grigio = PatternFill("solid", fgColor="D9D9D9")
    giallo = PatternFill("solid", fgColor="FFF2CC")
    filo = Side(style="thin", color="999999")
    bordo = Border(left=filo, right=filo, top=filo, bottom=filo)
    for c in ws[4]:
        c.font = Font(bold=True)
        c.fill = grigio
        c.border = bordo
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for d in DOMANDE:
        ws.append(list(d) + ["", "", ""])
        for k, c in enumerate(ws[ws.max_row]):
            c.border = bordo
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if k >= 7:
                c.fill = giallo
    for k, w in enumerate(LARGHEZZE):
        ws.column_dimensions[chr(65 + k)].width = w
    ws.freeze_panes = "A5"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "4:4"
    wb.save(OUT)
    print(OUT, len(DOMANDE), "domande")


if __name__ == "__main__":
    main()
