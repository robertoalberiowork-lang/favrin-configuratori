# -*- coding: utf-8 -*-
"""Scrive favrin_config\\regole\\regole_COC.xlsx (prima versione delle regole delle coclee COC).

    py -3 -I _sorgente\\03_regole_coc.py [--forza]

Fonti: listino Enologia 2026 foglio COC (prezzi al metro e voci), offerte COC 2024-2026 dell'archivio (volume 48:
potenze, supporti, tronconi per diametro e lunghezza), stampe Onda delle coclee (volume 90: 080-25, 124-25, 288-25,
057_21, 418_21, 472-24) per i codici di spire, tubi, giunzioni, trasmissioni, riduttori, motori.
"""
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(os.path.dirname(QUI), "favrin_config", "regole", "regole_COC.xlsx")

C, D, DC, T, S = "confermato", "dedotto", "da confermare", "da trovare", "stima"

# canala: chiave, tipo, D, P, albero, listino, larg, alt, kg_m (stima), tubo telaio, spira, tubo albero, giunzione con supporto,
#         kit supporto giunzione, giunzione senza supporto, supporto lato scarico, testo larghezza, testo altezza
CANALE = [
    ("U200", "U", 200, 200, 60, "CA1", 370, 350, 14, "40x40", "C-2020-060", "TI304-060-040", "GU-0008-R2", "", "", "TR-0028-R1", 370, 350),
    ("U300_200", "U", 300, 200, 90, "CA2", 468, 490, 20, "40x40", "C-3020-090", "TI304-089-040", "GU-0006-R8", "COC-0021", "TO-BU-0002-R2", "TR-0016-R2", 470, 490),
    ("U300", "U", 300, 300, 90, "CA3", 468, 490, 20, "40x40", "C-3030-090", "TI304-089-040", "GU-0006-R8", "COC-0021", "TO-BU-0002-R2", "TR-0016-R2", 470, 490),
    ("U400_300", "U", 400, 300, 114, "CA4", 588, 594, 26, "50x50", "C-4030-114", "TI304-114-040", "GU-0009-R8", "COC-0023", "GU-0001-R5", "TR-0017-R3", 570, 590),
    ("U400", "U", 400, 400, 114, "CA9", 588, 594, 26, "50x50", "C-4040-114", "TI304-114-040", "GU-0009-R8", "COC-0023", "GU-0001-R5", "TR-0017-R3", 570, 590),
    ("U500", "U", 500, 400, 168, "CA10", 690, 780, 34, "50x50", "C-5040-168", "TI304-168-040", "GU-0012-R1", "COC-0027", "GU-0013", "TR-0025-R2", 670, 690),   # testo: 670x690 in 37 offerte U500 su 93 (2017-2026), 13/12
    ("U600", "U", 600, 400, 168, "CA11", 800, 880, 42, "50x50 e 100x50", "C-6040-168", "TI304-168-040", "GU-0012-R1", "COC-0027", "GU-0013", "TR-0025-R2", 800, 880),
    ("V300", "V", 300, 300, 90, "CA12", 1414, 1000, 40, "50x50", "C-3030-090", "TI304-089-040", "GU-0006-R8", "COC-0021", "TO-BU-0002-R2", "TR-0016-R2", 1250, 1000),   # testo: 1250x1000 in 25 offerte V300 su 125 (1414x1000 in 10), 13/12
    ("V400", "V", 400, 400, 114, "CA13", 1408, 1000, 45, "50x50", "C-4040-114", "TI304-114-040", "GU-0009-R8", "COC-0023", "GU-0001-R5", "TR-0017-R3", 1250, 1000),   # testo: 1250x1000 in 27 offerte V400 strette su 201 (1408x1000 in 14), 13/12
    ("V400G", "V", 400, 400, 114, "CA13G", 1970, 1460, 60, "50x50", "C-4040-114", "TI304-114-040", "GU-0009-R8", "COC-0023", "GU-0001-R5", "TR-0017-R3", 1970, 1460),
    ("V500", "V", 500, 400, 168, "CA14", 1900, 1350, 60, "50x50", "C-5040-168", "TI304-168-040", "GU-0012-R1", "COC-0027", "GU-0013", "TR-0025-R2", 1900, 1350),
    ("B400_300", "bicoclea", 400, 300, 114, "CA15", 1060, 650, 38, "50x50", "C-4030-114", "TI304-114-040", "GU-0009-R8", "COC-0023", "GU-0001-R5", "TR-0017-R3", 1070, 590),   # testo: 1070x590 in 5 offerte B400 p300 su 38 (2017-2026), 3 su 12 dal 2024; 1060x650 una volta. 13/12
    ("B400", "bicoclea", 400, 400, 114, "CA16", 2370, 1245, 70, "50x50", "C-4040-114", "TI304-114-040", "GU-0009-R8", "COC-0023", "GU-0001-R5", "TR-0017-R3", 2370, 1245),   # testo lasciato: B400 p400 ha due famiglie (compatta circa 1000x650, con tramoggia circa 2000x1700-2400), nessuna misura tipo; 2370x1245 mai scritta: si scrive a mano. 13/12
    ("B500", "bicoclea", 500, 400, 168, "CA17", 1300, 780, 80, "50x50", "C-5040-168", "TI304-168-040", "GU-0012-R1", "COC-0027", "GU-0013", "TR-0025-R2", 1270, 690),   # testo: 1270x690 o 1250x690 in 4 offerte B500 su 5 dal 2024 (mediana 1260x695); 1270 e' la piu' recente (647_25); 1300x780 mai scritta. 13/12
]

# potenza (kW per motore) per tipo, canala, diametro e lunghezza massima: prima versione, mediane delle offerte 2024-2026.
# Se c'e' _sorgente\potenze_supporti.json (scritto da 06_potenze_supporti.py) si usa quello, con il prodotto e la fonte.
POTENZE_PRIMA = [
    ("trasportatore", "U", 200, 3000, 1.5), ("trasportatore", "U", 200, 99999, 2.2),
    ("trasportatore", "U", 300, 2500, 2.2), ("trasportatore", "U", 300, 7000, 3.0), ("trasportatore", "U", 300, 10000, 4.0),
    ("trasportatore", "U", 300, 15000, 5.5), ("trasportatore", "U", 300, 99999, 7.5),
    ("trasportatore", "U", 400, 3000, 3.0), ("trasportatore", "U", 400, 5500, 4.0), ("trasportatore", "U", 400, 8000, 5.5),
    ("trasportatore", "U", 400, 10000, 7.5), ("trasportatore", "U", 400, 13000, 9.2), ("trasportatore", "U", 400, 16000, 11.0),
    ("trasportatore", "U", 400, 20000, 15.0), ("trasportatore", "U", 400, 99999, 18.5),
    ("trasportatore", "U", 500, 4500, 3.0), ("trasportatore", "U", 500, 6500, 7.5), ("trasportatore", "U", 500, 10000, 11.0),
    ("trasportatore", "U", 500, 17000, 18.5), ("trasportatore", "U", 500, 99999, 22.0),
    ("trasportatore", "U", 600, 8000, 9.2), ("trasportatore", "U", 600, 99999, 15.0),
    ("elevatore", "U", 200, 99999, 2.2),
    ("elevatore", "U", 300, 4000, 3.0), ("elevatore", "U", 300, 7500, 4.0), ("elevatore", "U", 300, 14000, 5.5), ("elevatore", "U", 300, 99999, 7.5),
    ("elevatore", "U", 400, 4000, 3.0), ("elevatore", "U", 400, 4500, 4.0), ("elevatore", "U", 400, 5000, 5.5), ("elevatore", "U", 400, 6500, 7.5),
    ("elevatore", "U", 400, 8500, 9.2), ("elevatore", "U", 400, 12000, 11.0), ("elevatore", "U", 400, 15000, 15.0), ("elevatore", "U", 400, 99999, 18.5),
    ("elevatore", "U", 500, 5000, 5.5), ("elevatore", "U", 500, 7500, 9.2), ("elevatore", "U", 500, 12500, 11.0), ("elevatore", "U", 500, 99999, 22.0),
    ("elevatore", "U", 600, 99999, 11.0),
    ("trasportatore", "bicoclea", 300, 8000, 4.0), ("trasportatore", "bicoclea", 300, 99999, 5.5),
    ("trasportatore", "bicoclea", 400, 8000, 5.5), ("trasportatore", "bicoclea", 400, 12000, 7.5), ("trasportatore", "bicoclea", 400, 99999, 15.0),
    ("trasportatore", "bicoclea", 500, 99999, 11.0),
    ("elevatore", "bicoclea", 400, 7000, 5.5), ("elevatore", "bicoclea", 400, 9000, 7.5), ("elevatore", "bicoclea", 400, 99999, 11.0),
    ("elevatore", "bicoclea", 500, 5000, 7.5), ("elevatore", "bicoclea", 500, 99999, 11.0),
]

# trasmissione per albero e potenza: combinazioni lette nelle stampe Onda delle coclee 2020-2026 (volume 90)
# albero_max, kw_max, riduttore, braccio, trasmissione, stato, fonte
MOTORI = [
    (90, 1.5, "MR-NMRV_P09", "MR-NMRV090-B", "TR-0004-R5", D, "stampe 733_21, 739_21, 520-24 (NMRV090 + TR-0004)"),
    (90, 3.0, "MR-B083-0003", "MR-B083-BR", "TR-0009-R2", C, "stampa 080-25 (B083 + TR-0009); 472-24 e 208_23 usano H082/S103 + TR-0031"),
    (90, 5.5, "MR-B103-0002", "MR-B103-BR", "TR-0019-R4", D, "stampa 555_23 (B103 + TR-0019, 4 kW)"),
    (90, 7.5, "MR-S102-0005", "MR-B103-BR", "TR-0030-R4", D, "stampa 077-25 (S102 + TR-0030; braccio MR-B103-BR, 13/12)"),
    (90, 11.0, "MR-B103-0002", "MR-B103-BR", "TR-0030-R4", DC, "stampa 568_23 (9,2 kW: B103 + TR-0030)"),
    (90, 99.0, "", "", "", T, ""),
    (114, 3.0, "MR-B103-0039", "MR-B103-BR", "TR-0018-R3", DC, "stampa 232-24 (3 kW: B103 + TR-0018)"),
    (114, 4.0, "MR-B103-0002", "MR-B103-BR", "TR-0019-R4", D, "come 555_23"),
    (114, 5.5, "MR-B123-0004", "MR-B123-BR", "TR-0018-R3", C, "stampe 131_23, 189_23, 030_24, 579-26 (B123 + TR-0018)"),
    (114, 7.5, "MR-B123-0022", "MR-B123-BR", "TR-0018-R3", C, "stampa 298_23 (B123 + TR-0018)"),
    (114, 11.0, "MR-B123-0022", "MR-B123-BR", "TR-0066-R1", DC, "stampe 231-25 (11 kW B123 + TR-0066), 585-25 (9,2 kW H123 + TR-0066)"),
    (114, 99.0, "MR-STM-EXB7", "", "TR-0065-R5", D, "stampe 360_22, 136-26 (EXB7 + TR-0065/0037)"),
    (219, 7.5, "MR-B123-0022", "MR-B123-BR", "TR-0018-R3", D, "stampa 287_21 (tubo 168: B123 + TR-0018)"),
    (219, 11.0, "MR-STM-EXB5", "", "TR-0065-R5", C, "stampa 697_23 (11 kW: EXB5 + TR-0065)"),
    (219, 99.0, "MR-STM-EXB7", "", "TR-0065-R5", D, "stampe 097_21, 136-26"),
]
# bicoclea: trasmissione TR-0015 (stampe 465_22, 483_22, 556-25)
TRASM_BICOCLEA = "TR-0015-R4"

DISTINTA = [
    ("Motorizzazione", "{MOTORE}", "MOTORE IE3 {KWT} KW 4P B5", "PZ", "N_MOT", "", "codice dalla potenza (anagrafica MMEIE3)", "{'confermato' if KW in (1.5, 2.2, 3.0, 4.0, 5.5, 7.5, 9.2, 11.0, 15.0) else 'da trovare'}", ""),
    ("Motorizzazione", "{MOT['riduttore']}", "RIDUTTORE PER {KWT} KW ({GIRI} g/min)", "PZ", "N_MOT", "", "foglio Motori: rapporto da scegliere per i giri", "{MOT['stato']}", ""),
    ("Motorizzazione", "{MOT['braccio']}", "BRACCIO DI REAZIONE", "PZ", "N_MOT", "MOT.get('braccio')",
     "foglio Motori; i riduttori epicicloidali STM non hanno braccio (stampe 360_22, 136-26, 097_21, 697_23)", "{MOT['stato']}", ""),
    ("Motorizzazione", "{TRASM}", "TRASMISSIONE ALBERO COCLEA", "PZ", "N_MOT", "", "foglio Motori (bicoclea: TR-0015, stampe 465_22, 483_22, 556-25)", "{MOT['stato']}", ""),
    # componenti della TR-0009 come in 080-25 (la trasmissione esce a valore zero, i pezzi sono a parte)
    ("Trasmissione", "9000A-R2", "FLANGIA ALBERO VASCHE SP. 10.0", "PZ", "3 * N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "9000M", "BLOCCO BR DE40 DI9 SP.4.0", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "9002DU", "RONDELLA BLOCCAGGIO MOTORE", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "M-C-14-160-09", "CHIAVETTA 14*160*9.0", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "MC-AT-0028", "ANELLO TENUTA VITON 65/80/8", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "MC-AT-0063", "ANELLO TENUTA 50/70/10 AS NBR", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "MC-C-0005", "CUSCINETTO FAG 51110", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "MC-S-0013", "SUPPORTO FY50TF SKF", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "TO-AL-0015-R1", "ALBERO RID. D45 CON SUPPORTO E CUSCINETTO", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "TO-FL-0002", "FLANGIA DE.220 DI.52 SP.50 PER SKF FY50TF", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "TO-PE-0006", "PERNO BR PER TR-0008", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "V-00008", "DADO MEDIO M16 INOX", "PZ", "4 * N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "V-00051", "RONDELLA PIANA M16 INOX", "PZ", "8 * N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "V-00136", "VITE A2-70 TE M16*90 UNI 5737", "PZ", "4 * N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "V-00078", "VITE A2-70 TE M8*15 UNI 5739", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "V-00090", "VITE A2-70 TE M10*20 UNI 5739", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "V-00340", "INGRASSATORE M8", "PZ", "N_MOT", "TRASM == 'TR-0009-R2'", "stampa 080-25", C, ""),
    ("Trasmissione", "TO-AL-0002-R1", "ALBERO COLLEGAMENTO RIDUTTORE D114", "PZ", "N_MOT", "ALBERO >= 114 and TRASM in ('TR-0018-R3', 'TR-0019-R4')", "stampa 288-25", D, ""),
    ("Trasmissione", "TO-FL-0007-R1", "FLANGIA SP.15.0 MOT. VS. TUBO D114", "PZ", "N_MOT", "ALBERO >= 114 and TRASM in ('TR-0018-R3', 'TR-0019-R4')", "stampa 288-25", D, ""),
    ("Trasmissione", "{CAN['supp_scarico']}", "SUPPORTO LATO SCARICO TUBO D{ALBERO}", "PZ", "N_COC", "", "anagrafica TR-0016/0017/0025/0028", D, ""),
    # coclea
    ("Coclea", "{CAN['spira']}-SX", "COCLEA {D}*{P}*{ALBERO} SX {MAT}", "MT", "round(L / 1000, 1)", "N_COC >= 1", "stampe 080-25, 124-25, 288-25 (a metro)", C, ""),
    ("Coclea", "{CAN['spira']}-DX", "COCLEA {D}*{P}*{ALBERO} DX {MAT} (seconda coclea)", "MT", "round(L / 1000, 1)", "N_COC == 2", "canala bicoclea: una SX e una DX", D, ""),
    ("Coclea", "{CAN['tubo'].replace('TI304', 'TI316') if INOX316 else CAN['tubo']}", "TUBO INOX D.{ALBERO} SP. 4.0 (albero coclea)", "MT", "round(N_COC * L / 1000, 1)", "", "stampe 080-25, 124-25, 288-25", C, ""),
    ("Coclea", "MP-0001-R1", "POLIETIL. COCLEE FRESATO 30*17 PE30 (profilo antiusura)", "MT", "round(N_COC * L / 1000, 1)", "PROFILO", "stampe 124-25, 288-25", C, ""),
    # giunzioni
    ("Giunzioni", "{CAN['giunz_supp']}", "GIUNZIONE ALBERO D{ALBERO} CON SUPPORTO", "PZ", "N_COC * SUPPORTI", "", "stampa 080-25 (D90), anagrafica (D114, D168)", D, ""),
    ("Giunzioni", "{CAN['kit_supp']}", "KIT CARPENTERIA SUPPORTO GIUNZIONE D{ALBERO}", "PZ", "N_COC * SUPPORTI", "", "stampa 080-25", D, ""),
    ("Giunzioni", "COC-0022", "KIT CARPENTERIA SUPPORTO GIUNZIONE D90 PE", "PZ", "N_COC * SUPPORTI", "ALBERO == 90", "stampa 080-25", C, ""),
    ("Giunzioni", "TO-AL-0005-R2", "ALBERO GIUNZ. COCLEA D90 CON SUPP.", "PZ", "N_COC * SUPPORTI", "ALBERO == 90", "stampa 080-25", C, ""),
    ("Giunzioni", "TO-BU-0029-R3", "BUSSOLA PER GIUNZIONE TEFLON CAR.VETRO", "PZ", "N_COC * SUPPORTI", "ALBERO == 90", "stampa 080-25", C, ""),
    ("Giunzioni", "9000K-R1", "TAPPO GIUNZIONE ALBERO D90", "PZ", "N_COC * SUPPORTI", "ALBERO == 90", "stampa 080-25", C, ""),
    ("Giunzioni", "{CAN['giunz_libera']}", "GIUNZIONE ALBERO D{ALBERO} SENZA SUPPORTO", "PZ", "N_COC * GIUNZ_LIBERE", "", "stampe 124-25, 288-25 (una ogni barra di tubo da 6 m)", D, ""),
    ("Giunzioni", "V-00004", "DADO MEDIO M8 INOX", "PZ", "4 * N_COC * SUPPORTI", "", "stampa 080-25", C, ""),
    ("Giunzioni", "V-00007", "DADO MEDIO M14 INOX", "PZ", "2 * N_COC * SUPPORTI", "", "stampa 080-25", C, ""),
    ("Giunzioni", "V-00047", "RONDELLA PIANA M8 INOX", "PZ", "4 * N_COC * SUPPORTI", "", "stampa 080-25", C, ""),
    ("Giunzioni", "V-00126", "VITE A2-70 TE M14*110 UNI 5737", "PZ", "2 * N_COC * SUPPORTI", "", "stampa 080-25", C, ""),
    ("Giunzioni", "V-00080", "VITE A2-70 TE M8*25 UNI 5739", "PZ", "4 * N_COC * SUPPORTI", "", "stampa 080-25", C, ""),
    # carpenteria
    ("Carpenteria", "", "CANALA {CANALA} {LARG}x{ALT} L={L} lamiera {MAT} sp. {SP} e tubo {CAN['tubo_telaio']} (laser c/l, peso stimato)", "KG",
     "round(CAN['kg_m'] * L / 1000)", "", "peso: stima geometrica (domanda C05); materiale a kg come la lamiera AISI304 della stampa 7556", S, "3.2"),
    ("Carpenteria", "", "COPERTURA {COPERTURA.upper()} L={L}", "M", "round(L / 1000, 1)", "COPERTURA != 'nessuna'", "", T, ""),
    ("Carpenteria", "", "FLANGE DI GIUNZIONE CANALA (tronconi {TRONCONI})", "PZ", "2 * (TRONCONI - 1)", "TRONCONI > 1", "", T, ""),
    ("Carpenteria", "", "TRAMOGGIA / INGRESSO DI CARICO {CARICO.replace('_', ' ').upper()}", "PZ", "1", "CARICO != 'nessuno'", "", T, ""),
    ("Carpenteria", "", "SCARICO {SCARICO.upper()}", "PZ", "1", "", "", T, ""),
    ("Carpenteria", "", "CAVALLETTO {CAV_DES}", "PZ", "1", "CAVALLETTO", "", T, ""),
    ("Carpenteria", "", "COFANO MOTORIZZAZIONE", "PZ", "N_MOT", "COFANO", "", T, ""),
    ("Carpenteria", "", "SCIVOLO DI SCARICO {SCIVOLO.upper()}", "PZ", "1", "SCIVOLO != 'nessuno'", "", T, ""),
    ("Appoggi", "MC-0929", "PIEDINO BASE STAMP. M16", "PZ", "4 + 2 * (TRONCONI - 1)", "TIPO == 'trasportatore' and not RUOTE", "stampa 080-25", D, ""),
    ("Appoggi", "RU-125-G-0002", "RUOTA D.125 GIREVOLE", "PZ", "4", "RUOTE", "stampa 080-25", C, ""),
]

# voci del listino COC 2026: codice listino, quantita, condizione
LISTINO = [
    ("{CAN['listino']}", "L / 1000", "", "canala al metro (coclea compresa)"),
    ("CO1", "L / 1000", "COPERTURA == 'lamiera' and CANALA == 'U' and D < 600", ""),
    ("CO4", "L / 1000", "COPERTURA == 'lamiera' and CANALA == 'U' and D >= 600", ""),
    ("CO2", "L / 1000", "COPERTURA == 'grigliato' and CANALA == 'U'", ""),
    ("CO3", "L / 1000", "COPERTURA == 'rete' and CANALA == 'U'", ""),
    ("CO5", "L / 1000", "COPERTURA == 'policarbonato' and CANALA == 'U'", ""),
    ("CO5_V", "L / 1000", "COPERTURA == 'lamiera' and CANALA == 'V'", ""),
    ("CO6_V", "L / 1000", "COPERTURA == 'grigliato' and CANALA == 'V'", ""),
    ("CO8_V", "L / 1000", "COPERTURA == 'policarbonato' and CANALA in ('V', 'bicoclea')", ""),
    ("CO7_V", "L / 1000", "COPERTURA == 'lamiera' and CANALA == 'bicoclea'", ""),
    ("{MCOD}", "N_MOT", "MCOD", "motorizzazione: dispari 30 g/min trasportatore, pari 90 g/min elevatore"),
    ("{GSUP}", "N_COC * SUPPORTI", "SUPPORTI > 0", "supporti intermedi"),
    ("{GLIB}", "N_COC * GIUNZ_LIBERE", "GIUNZ_LIBERE > 0 and LISTINO_GIUNZ_LIBERE", "giunzioni senza supporto"),
    ("{'F1' if CANALA == 'U' else 'F2'}", "TRONCONI - 1", "TRONCONI > 1", "giunzioni flangiate della canala"),
    ("{'T1' if SCARICO == 'assiale' else 'T2'}", "1", "", "scarico"),
    ("TR1", "1", "CARICO == 'tramoggia'", ""),
    ("TR2", "1", "CARICO == 'tramoggia_grande'", ""),
    ("TR3", "1", "CARICO in ('flangiato', 'tunnel')", ""),
    ("CV1", "1", "CAVALLETTO and TIPO == 'trasportatore'", ""),
    ("{'CV2' if L <= 2000 else 'CV3' if L <= 4000 else 'CV4' if L <= 7000 else 'CV5'}", "1", "CAVALLETTO and TIPO == 'elevatore'", ""),
    ("{'CO1_COF' if MNUM <= 6 else 'CO2_COF' if MNUM <= 12 else 'CO3_COF'}", "N_MOT", "COFANO and MNUM", ""),
    ("G8", "N_COC * L / 1000", "PROFILO", "profilo in polietilene al metro di coclea"),
    ("SC1", "1", "SCIVOLO == 'manuale'", ""),
    ("SC2", "1", "SCIVOLO == 'motorizzato'", ""),
    ("TL1_LAV", "1", "LAVAGGIO", ""),
    ("SC2_LAV", "L / 1000", "LAVAGGIO", ""),
    ("PO1", "PORTE", "PORTE > 0", ""),
    ("SGR1", "1", "SGRONDO", ""),
]

TESTO = [
    (10, "", "N°{'%02d' % QTA} {TIPO.capitalize()} a {'bicoclea' if N_COC == 2 else 'coclea'}{(' per ' + PRODOTTO) if PRODOTTO else ''} interamente realizzato in {MAT} con le seguenti caratteristiche:"),
    (20, "", "Lunghezza utile: {L} mm."),
    (30, "", "Altezza max. {ALT} mm."),
    (40, "", "Largh. Max. {LARG} mm."),
    (50, "TIPO == 'elevatore' and INCL", "Inclinazione di lavoro: {INCL}°"),
    (60, "", "Carpenteria in lam. Sp. {SP} e tubo {CAN['tubo_telaio']}"),
    (70, "SUPPORTI > 0", "{'N°02 ' if N_COC == 2 else ''}Coclea ø{D} p{P} con albero ø{ALBERO} con N°{'%02d' % SUPPORTI} Supporto intermedio con bussola in teflon"),
    (71, "SUPPORTI == 0", "{'N°02 ' if N_COC == 2 else ''}Coclea ø{D} p{P} con albero ø{ALBERO}"),
    (75, "PROFILO", "Profilo in polietilene antiusura sulla cresta della coclea per tutta la lunghezza"),
    (80, "SCARICO == 'basso'", "Scarico della canalina verso il basso"),
    (81, "SCARICO == 'assiale'", "Scarico assiale con flangia"),
    (90, "", "{'N°02 ' if N_MOT == 2 else ''}Motorizzazione con motoriduttore {RID_DES} e motore 380 V. {KWT} kW.{' Cad.' if N_MOT == 2 else ''}{' Con cofano di protezione' if COFANO else ''}"),
    (100, "CARICO == 'tramoggia'", "Tramoggia di carico"),
    (101, "CARICO == 'tramoggia_grande'", "Tramoggia di carico dim. 1200x1200 mm."),
    (102, "CARICO == 'flangiato'", "Ingresso flangiato"),
    (103, "CARICO == 'tunnel'", "Tunnel di carico con flangia di giunzione"),
    (110, "TRONCONI > 1", "Trasportatore realizzato in N°{'%02d' % TRONCONI} tronconi con flangia di giunzione"),
    (111, "TRONCONI == 1", "Trasportatore realizzato in unico troncone"),
    (120, "CAVALLETTO and TIPO == 'elevatore'", "Cavalletto di sostegno con staffe per fissaggio a terra"),
    (121, "CAVALLETTO and TIPO == 'trasportatore'", "Cavalletto di sostegno in tubo 50x50 mm."),
    (122, "RUOTE", "N°04 Ruote girevoli per spostamento"),
    (130, "COPERTURA == 'lamiera'", "Pannelli di copertura della coclea in lamiera imbullonati alla canalina"),
    (131, "COPERTURA == 'grigliato'", "Copertura della coclea in grigliato"),
    (132, "COPERTURA == 'rete'", "Copertura della coclea in rete maglia 30x30"),
    (133, "COPERTURA == 'policarbonato'", "Pannelli di copertura della coclea in policarbonato sp. 10.0 mm. con microinterruttori di sicurezza"),
    (140, "SCIVOLO == 'manuale'", "Scivolo di scarico L=1500 mm. regolabile manualmente"),
    (141, "SCIVOLO == 'motorizzato'", "Scivolo di scarico L=1500 mm. motorizzato"),
    (150, "LAVAGGIO", "Sistema di lavaggio coclea"),
    (160, "PORTE > 0", "N°{'%02d' % PORTE} Porta laterale per ispezione con microinterruttore di sicurezza"),
    (170, "SGRONDO", "Lamiera asolata per sgrondo acqua con vasca di raccolta removibile"),
    (200, "", "Dichiarazione di incorporazione per quasi macchina (senza impianto elettrico)"),
]

ORE = [
    ("tariffa_oraria", 42, "euro/ora: fogli dei conti a mano 2026 (volume 89)"),
    ("ore_base", 25, "ore fisse (testa, coda, montaggio motore): da confermare"),
    ("ore_per_metro", 5, "ore per metro di canala: con 25 + 5 a metro una coclea di 7 m fa 60 ore, come la mediana dei rapportini (2.620 euro / 42)"),
    ("fattore_bicoclea", 1.6, "da confermare"),
    ("fattore_V", 1.3, "da confermare"),
    ("mm_supporto", 5500, "riserva se il foglio Supporti non ha una riga: supporti = max(0, ceil((L - 5000) / mm_supporto))"),
    ("mm_troncone", 9500, "tronconi = ceil(L / mm_troncone): rifa' uguali 515 offerte su 568 del 2017-2026 che scrivono i tronconi (06_potenze_supporti.py); il listino scrive fino a 9 m un troncone"),
    ("mm_barra_tubo", 6000, "giunzioni dell'albero = ceil(L / mm_barra_tubo) - 1; quelle oltre i supporti sono senza supporto"),
    ("listino_giunzioni_libere", 0, "1 = mette in prezzo anche le giunzioni senza supporto (G5-G7); 0 = no (prova a ritroso)"),
]

LEGGIMI = [
    "Regole del configuratore COC (coclee: trasportatori ed elevatori). Si cambiano qui, senza toccare il programma.",
    "Canale: misure, codice di listino e codici Onda per ogni canala (U, V, bicoclea) e diametro/passo.",
    "Potenze: kW per motore secondo tipo, canala, diametro, prodotto e lunghezza massima. Si cerca prima il prodotto, poi la riga 'tutti';",
    "   per V e bicoclea senza righe proprie si usa la canala a U. Fonte: potenza piu' frequente nelle offerte di lunghezza vicina (06_potenze_supporti.py).",
    "Supporti: supporti intermedi = il primo dopo primo_dopo mm, poi uno ogni 'ogni' mm; per canala e diametro, poi canala, poi tutte.",
    "   Fonte: le offerte che scrivono i supporti (06_potenze_supporti.py); uguali_pct = quante offerte la regola rifa' uguali."
    "Motori: riduttore, braccio e trasmissione per albero e potenza (prima riga con ALBERO <= albero_max e KW <= kw_max). Il motore e' MMEIE3-<kW>KW.",
    "Distinta: una riga per pezzo; Listino: le voci del foglio COC del listino 2026 che entrano nel prezzo; Testo: righe d'offerta; Ore: tariffa e regole numeriche.",
    "Variabili: TIPO, CANALA, D, P, ALBERO, L, N_COC (1 o 2), N_MOT, KW, KWT, SUPPORTI, GIUNZ_LIBERE, TRONCONI, SCARICO, CARICO, COPERTURA, CAVALLETTO, COFANO, PROFILO,",
    "   SCIVOLO, LAVAGGIO, PORTE, SGRONDO, RUOTE, INOX316, MAT, SP, LARG, ALT, INCL, PRODOTTO, CLASSE (classe del prodotto), QTA, CAN (riga di Canale), MOT (riga di Motori), MCOD/MNUM (voce M).",
    "stato: confermato = codice letto in una stampa Onda; dedotto; da confermare; da trovare = manca il codice; stima = riga senza codice con prezzo calcolato.",
]

# rapporto mediano prezzo d'offerta / listino 2026 lordo, offerte COC 2024-2026 (prova a ritroso, prove\risultati): un dato, non una politica
CANALI = [
    ("intermediario", 0.693, 453, "rivenditori, agenti, integratori (canale del volume 46)"),
    ("cliente finale", 0.832, 4, "pochi casi: da leggere con cautela"),
    ("non indicato", 0.707, 46, "offerte senza canale nel volume 46"),
]


def _da_06():
    """Tabelle Potenze e Supporti di 06_potenze_supporti.py; se mancano, la prima versione."""
    import json
    f = os.path.join(QUI, "potenze_supporti.json")
    if os.path.exists(f):
        with open(f, encoding="utf-8") as h:
            d = json.load(h)
        pot = [(r["tipo"], r["canala"], r["D"], r["prodotto"], r["L_max"], r["kw"], r["offerte_gruppo"], r["fonte"]) for r in d["Potenze"]]
        sup = [(r["canala"], r["D"], r["primo_dopo"], r["ogni"], r["offerte"], r["uguali_pct"], r["fonte"]) for r in d["Supporti"]]
        return pot, sup
    pot = [r[:3] + ("tutti",) + r[3:] + (None, "mediane delle offerte 2024-2026 (prima versione)") for r in POTENZE_PRIMA]
    return pot, [("tutte", "tutti", 5000, 5500, None, None, "offerte 2024-2026 (prima versione)")]


def scrivi(dest, forza=False):
    import openpyxl
    from openpyxl.styles import Font, PatternFill
    if os.path.exists(dest) and not forza:
        print("esiste gia', non sovrascrivo (usa --forza):", dest)
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    wb = openpyxl.Workbook()

    def foglio(nome, testa, righe, larg):
        ws = wb.create_sheet(nome)
        ws.append(testa)
        for r in righe:
            ws.append(list(r))
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="365F91")
        for i, w in enumerate(larg):
            ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = w
        ws.freeze_panes = "A2"

    ws = wb.active
    ws.title = "Leggimi"
    for r in LEGGIMI:
        ws.append([r])
    ws.column_dimensions["A"].width = 150
    foglio("Canale", ["chiave", "canala", "D", "P", "albero", "listino", "larg", "alt", "kg_m", "tubo_telaio", "spira", "tubo", "giunz_supp",
                      "kit_supp", "giunz_libera", "supp_scarico", "testo_larg", "testo_alt"], CANALE,
           (10, 9, 6, 6, 7, 8, 7, 7, 6, 14, 13, 15, 13, 10, 14, 13, 10, 10))
    pot, sup = _da_06()
    foglio("Potenze", ["tipo", "canala", "D", "prodotto", "L_max", "kw", "offerte_gruppo", "fonte"], pot, (14, 10, 6, 20, 8, 6, 14, 90))
    foglio("Supporti", ["canala", "D", "primo_dopo", "ogni", "offerte", "uguali_pct", "fonte"], sup, (10, 8, 11, 8, 9, 11, 80))
    foglio("Motori", ["albero_max", "kw_max", "riduttore", "braccio", "trasmissione", "stato", "fonte"], MOTORI, (10, 8, 15, 15, 13, 14, 70))
    foglio("Distinta", ["gruppo", "codice", "descrizione", "um", "quantita", "condizione", "fonte", "stato", "prezzo"], DISTINTA,
           (14, 30, 60, 5, 26, 50, 40, 14, 8))
    foglio("Listino", ["codice", "quantita", "condizione", "nota"], LISTINO, (40, 20, 60, 60))
    foglio("Testo", ["ordine", "condizione", "testo"], TESTO, (8, 34, 130))
    foglio("Ore", ["voce", "valore", "nota"], ORE, (24, 8, 120))
    foglio("Canali", ["canale", "rapporto", "voci", "nota"], CANALI, (16, 10, 8, 70))
    wb.save(dest)
    print("scritto", dest, len(DISTINTA), "righe di distinta")


if __name__ == "__main__":
    scrivi(DEST, "--forza" in sys.argv)
