# -*- coding: utf-8 -*-
"""Scrive favrin_config\\regole\\regole_NU.xlsx (prima versione delle regole del nastro NU).

    py -3 -I _sorgente\\02_regole_nu.py [--forza]

Senza --forza non sovrascrive un file esistente: dopo la prima volta le regole si cambiano in Excel.
Fonti: stampe Onda 7556 (offerta 325_23, NU_17 Quality Wine), 593-24, 150_22, 024_20, 734_23, 403-24,
tabella SolidWorks del cavalletto L=3000/3500 (residuo in 600_23.dwg), tabella SolidWorks NU 500 di 535-25,
schede tecniche NU300/500/700_2024, viste NU-MAC, listino NU 2026.
"""
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(os.path.dirname(QUI), "favrin_config", "regole", "regole_NU.xlsx")

S7556 = "stampa Onda commessa 7556 (325_23, NU_17)"
C = "confermato"
D = "dedotto"
DC = "da confermare"
T = "da trovare"

# gruppo, codice, descrizione, um, quantita, condizione, fonte, stato, prezzo (solo per righe senza codice)
DISTINTA = [
    # --- motorizzazione: codici dal foglio Motori
    ("Motorizzazione", "{MOT['motore']}", "MOTORE {MOT['kw']} KW {MOT['pam']} B5 4 POLI", "PZ", "1", "", "foglio Motori", "{MOT['stato']}", ""),
    ("Motorizzazione", "{MOT['riduttore']}", "{MOT['des_riduttore']}", "PZ", "1", "", "foglio Motori", "{MOT['stato']}", ""),
    ("Motorizzazione", "{MOT['flangia']}", "FLANGIA ALBERO MOTORE+BUSSOL. {MOT['pam']} B5", "PZ", "1", "", "foglio Motori", "{MOT['stato']}", ""),
    ("Motorizzazione", "{MOT['braccio']}", "BRACCIO REAZIONE {MOT['taglia']}", "PZ", "1", "", "foglio Motori", "{MOT['stato']}", ""),
    # --- struttura
    ("Struttura", "NU-0131-R3", "KIT CARPENTERIA ANTERIORE NU 500", "PZ", "1", "W == 500", S7556, C, ""),
    ("Struttura", "", "KIT CARPENTERIA ANTERIORE NU {W} (per il 500: NU-0131-R3)", "PZ", "1", "W != 500", "", T, ""),
    ("Struttura", "NU-0127-R4", "KIT CARPENTERIA POSTERIORE NU 500", "PZ", "1", "W == 500", S7556, C, ""),
    ("Struttura", "", "KIT CARPENTERIA POSTERIORE NU {W} (per il 500: NU-0127-R4)", "PZ", "1", "W != 500", "", T, ""),
    ("Struttura", "NU-0200-R3", "KIT CENTRALE NU 500 L=4500", "PZ", "1", "W == 500 and I == 4500", S7556, C, ""),
    ("Struttura", "NU-0137-R4", "KIT CARPENTERIA CENTRALE NU 500 L=4500", "PZ", "1", "W == 500 and I == 4500", S7556, C, ""),
    ("Struttura", "", "KIT CENTRALE + CARPENTERIA CENTRALE NU {W} L={I}", "PZ", "1", "not (W == 500 and I == 4500)", "", T, ""),
    ("Struttura", "TRA-TU-0184-R", "TELAIO NU500 L=4500", "PZ", "1", "W == 500 and I == 4500", S7556, C, ""),
    ("Struttura", "TRA-TU-0187-R", "TELAIO NU500 L=6000", "PZ", "1", "W == 500 and I == 6000", "stampa 734_23 (NU con porte pneumatiche)", DC, ""),
    ("Struttura", "", "TELAIO NU{W} L={I}", "PZ", "1", "not (W == 500 and I in (4500, 6000))", "", T, ""),
    ("Struttura", "TFV9003U-R1", "TELAIO CENTRALE NU 500", "PZ", "1", "W == 500", S7556, C, ""),
    ("Struttura", "NU-0143-R1", "KIT CARPENTERIA MONTANTE NU", "PZ", "2 * math.ceil(LC / 1000)", "", S7556 + ": 8 per I=4500", D, ""),
    ("Struttura", "TI304-025025-02", "TUBO INOX QUADRO 304 25*25*2.0", "MT", "round(2.4 * I / 1000, 1)", "", S7556 + ": 10,8 m per I=4500", D, ""),
    ("Struttura", "9003EV", "TAPPO TUBO 25x25", "PZ", "4", "", S7556, C, ""),
    ("Struttura", "TRA-LM-0040", "FONDO L=3000 NU 500", "PZ", "MOD[3000]", "W == 500", "stampa 734_23", D, ""),
    ("Struttura", "TRA-LM-0043", "FONDO L=2000 NU 500", "PZ", "MOD[2000]", "W == 500", S7556, C, ""),
    ("Struttura", "TRA-LM-0041", "FONDO L=1500 NU 500", "PZ", "MOD[1500]", "W == 500", S7556, C, ""),
    ("Struttura", "", "FONDO NU {W} (moduli 1500/2000/3000)", "PZ", "MOD[1500] + MOD[2000] + MOD[3000]", "W != 500", "", T, ""),
    ("Struttura", "TRA-LM-0038", "BANDELLA LATERALE L=3000 NU", "PZ", "2 * MOD[3000]", "", "stampa 734_23", D, ""),
    ("Struttura", "TRA-LM-0030", "BANDELLA LATERALE L=2000 NU", "PZ", "2 * MOD[2000]", "", S7556, C, ""),
    ("Struttura", "TRA-LM-0039", "BANDELLA LATERALE L=1500 NU", "PZ", "2 * MOD[1500]", "", S7556, C, ""),
    ("Struttura", "", "FONDO E BANDELLE PER IL TRATTO MANCANTE DI {RESTO} mm (nessun modulo da {RESTO})", "PZ", "1", "RESTO > 0", "domanda D02", T, ""),
    ("Struttura", "9003DL", "BANDELLA DI PROTEZIONE NU 500", "PZ", "2", "W == 500", S7556, C, ""),
    ("Struttura", "9003EW", "COPERCHIO FINESTRA LAVAGGIO NU", "PZ", "2", "", S7556, C, ""),
    ("Struttura", "MP-0810", "GUARNIZIONE IN GOMMA ALIMENTARE PER LAVAGGIO NU", "PZ", "2", "", S7556 + "; tabella 535-25", C, ""),
    ("Struttura", "R-GCDIN80", "GIRELLA CIECA DN 80 INOX304", "PZ", "1", "", S7556, C, ""),
    ("Struttura", "R-GR-DN80", "GUARNIZIONE RACCORDO DN80", "PZ", "1", "", S7556, C, ""),
    ("Struttura", "", "LAMIERA AISI304 PER PARTICOLARI (servizio a kg)", "KG", "round(45 * I / 4500)", "", S7556 + ": 45 kg a 3,20", "stima", "3.2"),
    # --- tamburi e tappeto
    ("Tamburi e tappeto", "NU-0012-R6", "KIT TAMBURO TIRO NU 500", "PZ", "1", "W == 500 and I <= 7500", S7556 + ", 593-24, 024_20", C, ""),
    ("Tamburi e tappeto", "NU-0011-R4", "KIT TAMBURO RINVIO NU 500", "PZ", "1", "W == 500 and I <= 7500", S7556 + ", 593-24, 024_20", C, ""),
    ("Tamburi e tappeto", "", "KIT TAMBURO TIRO NU {W} (per il 500: NU-0012-R6)", "PZ", "1", "W != 500 and I <= 7500", "", T, ""),
    ("Tamburi e tappeto", "", "KIT TAMBURO RINVIO NU {W} (per il 500: NU-0011-R4)", "PZ", "1", "W != 500 and I <= 7500", "", T, ""),
    ("Tamburi e tappeto", "", "KIT TAMBURI D.219 TIRO E RINVIO NU {W} (dischi FVR2659 in 535-25)", "PZ", "1", "I > 7500", "listino NU 2026 (rif. OFF 676/22); tabella 535-25", T, ""),
    ("Tamburi e tappeto", "MC-T-0227", "TAPPETO PVC BLU 500X9456", "PZ", "1", "W == 500 and I == 4500", S7556, C, ""),
    ("Tamburi e tappeto", "", "TAPPETO PVC BLU {W}X{2*I+456}", "PZ", "1", "not (W == 500 and I == 4500)", "sviluppo 2 x interasse + 456 (7556); prezzo a metro da MC-T-0227", "stima", "round(416.11 / 9.456 * (2 * I + 456) / 1000 * W / 500, 2)"),
    ("Tamburi e tappeto", "NU-0128-R1", "KIT RASCHIATORE NU 500", "PZ", "1", "W == 500", S7556, C, ""),
    ("Tamburi e tappeto", "", "KIT RASCHIATORE NU {W}", "PZ", "1", "W != 500", "", T, ""),
    ("Tamburi e tappeto", "MC-S-0002", "SUPPORTO CHIUSO UCFL 205 C STAGNO CON PARAOLIO", "PZ", "2", "", S7556, C, ""),
    ("Tamburi e tappeto", "MP-0306-R1", "GUARNIZ. GOMMA ALIMENTARE PER UCFL 205", "PZ", "2", "", S7556 + ", 024_20", C, ""),
    ("Tamburi e tappeto", "MP-0115-R1", "GUARNIZ. IN GOMMA RIGIDA PER TAMBURO ANT", "PZ", "2", "", S7556, C, ""),
    ("Tamburi e tappeto", "MP-0116", "GUARNIZIONE IN GOMMA ALIMENTARE PER TAMBURO", "PZ", "1", "", S7556, C, ""),
    ("Tamburi e tappeto", "NU-0082", "KIT CARPENTERIA PIASTRA TIRANTE POSTERIORE", "PZ", "1", "", S7556 + ", 593-24", C, ""),
    ("Tamburi e tappeto", "9003DD", "STAFFA TIRANTE ANTERIORE NU", "PZ", "2", "", S7556, C, ""),
    ("Tamburi e tappeto", "TRA-BF-0006", "BARRA FILETTATA M12 L=110", "PZ", "1", "", S7556, C, ""),
    ("Tamburi e tappeto", "M-C-08-110-07", "CHIAVETTA 8*110*7.0", "PZ", "1", "", S7556, C, ""),
    ("Tamburi e tappeto", "9003AP", "LAM POSTERIORE SUPPORTO TAPPETO 500", "PZ", "1", "W == 500", S7556, C, ""),
    ("Tamburi e tappeto", "9003AT", "LAM ANTERIORE SUPPORTO TAPPETO 500", "PZ", "1", "W == 500", S7556, C, ""),
    ("Tamburi e tappeto", "", "LAMIERE SUPPORTO TAPPETO ANT. E POST. {W}", "PZ", "2", "W != 500", "", T, ""),
    ("Tamburi e tappeto", "NU-0090-R1", "KIT CARPENTERIA PIASTRA TIRANTE TAMB. ANT.", "PZ", "1", "not SGANCIO", "stampe 593-24, 024_20 (testa senza sgancio rapido)", D, ""),
    ("Tamburi e tappeto", "NU-0091", "KIT CARPENTERIA PIASTRA TIRANTE TAMBURO", "PZ", "1", "not SGANCIO", "stampe 593-24, 024_20", D, ""),
    ("Tamburi e tappeto", "MC-S-0024", "SUPPORTO CHIUSO UCF 206 C STAGNO CON PARAOLIO", "PZ", "2", "not SGANCIO", "stampa 024_20", D, ""),
    ("Tamburi e tappeto", "MP-0204", "GUARNIZ. GOMMA ALIMENTARE PER UCFL 206", "PZ", "2", "not SGANCIO", "stampa 024_20", D, ""),
    ("Viteria testa e telaio", "V-00004", "DADO MEDIO M8 INOX", "PZ", "20", "", S7556, C, ""),
    ("Viteria testa e telaio", "V-00005", "DADO MEDIO M10 INOX", "PZ", "4", "", S7556, C, ""),
    ("Viteria testa e telaio", "V-00006", "DADO MEDIO M12 INOX", "PZ", "4", "", S7556, C, ""),
    ("Viteria testa e telaio", "V-00047", "RONDELLA PIANA M8 INOX", "PZ", "8", "", S7556, C, ""),
    ("Viteria testa e telaio", "V-00048", "RONDELLA PIANA M10 INOX", "PZ", "4", "", S7556, C, ""),
    ("Viteria testa e telaio", "V-00049", "RONDELLA PIANA M12 INOX", "PZ", "4", "", S7556, C, ""),
    ("Viteria testa e telaio", "V-00184", "RONDELLA M8 INOX FASCIA LARGA D.8x24", "PZ", "12", "", S7556, C, ""),
    ("Viteria testa e telaio", "V-00354", "VITE A2-70 TE M8*16 FLANGIATA", "PZ", "5", "", S7556, C, ""),
    # --- tramoggia
    ("Tramoggia", "NU-0132-R1", "KIT TRAMOGGIA STANDARD NU 500", "PZ", "1", "W == 500 and TRAM == 'standard'", S7556, C, ""),
    ("Tramoggia", "9003AV", "LAM BLOCCAGGIO PALETTA TRAMOGGIA NU500", "PZ", "1", "W == 500 and TRAM == 'standard'", S7556, C, ""),
    ("Tramoggia", "MP-0121", "PALETTA GOMMA TRAMOGGIA NU500", "PZ", "1", "W == 500 and TRAM == 'standard'", S7556, C, ""),
    ("Tramoggia", "", "KIT TRAMOGGIA {TRAM.upper()} NU {W}", "PZ", "1", "not (W == 500 and TRAM == 'standard')", "", T, ""),
    ("Tramoggia", "V-00003", "DADO MEDIO M6 INOX", "PZ", "3", "", S7556, C, ""),
    ("Tramoggia", "V-00046", "RONDELLA PIANA M6 INOX", "PZ", "3", "", S7556, C, ""),
    ("Tramoggia", "V-00066", "VITE A2-70 TE M6*15 UNI 5739", "PZ", "3", "", S7556, C, ""),
    ("Tramoggia", "V-00334", "DADO MEDIO M8 INOX FLANGIATO", "PZ", "9", "", S7556, C, ""),
    ("Tramoggia", "V-00354", "VITE A2-70 TE M8*16 FLANGIATA", "PZ", "9", "", S7556, C, ""),
    # --- cavalletto idraulico: tre taglie, comuni a NU 300 e 500 (stessa carreggiata 1608 nelle viste NU-MAC)
    ("Cavalletto", "", "KIT CAVALLETTO NU L=3500", "PZ", "1", "CAV == 'idraulico' and CAVL == 3500", "domanda D04", T, ""),
    ("Cavalletto", "NU-0095", "KIT CARPENTERIA TRAVERSO CAVALLETTO NU L=3000", "PZ", "1", "CAV == 'idraulico' and CAVL == 3500", "tabella SolidWorks L=3000 (600_23.dwg)", D, ""),
    ("Cavalletto", "NU-0160", "CILINDRO IDRAULICO NU L=3000", "PZ", "1", "CAV == 'idraulico' and CAVL == 3500", "tabella SolidWorks L=3000 (600_23.dwg)", D, ""),
    ("Cavalletto", "NU-0219", "KIT CARP. LONGARONE DX CAVALLETTO NU L=3500", "PZ", "1", "CAV == 'idraulico' and CAVL == 3500", "tabella SolidWorks L=3000 (600_23.dwg)", D, ""),
    ("Cavalletto", "NU-0220", "KIT CARP. LONGARONE SX CAVALLETTO NU L=3500", "PZ", "1", "CAV == 'idraulico' and CAVL == 3500", "tabella SolidWorks L=3000 (600_23.dwg)", D, ""),
    ("Cavalletto", "NU-0112-R4", "KIT CAVALLETTO NU L=5500", "PZ", "1", "CAV == 'idraulico' and CAVL == 5500", S7556 + " (usato con I=4500)", C, ""),
    ("Cavalletto", "NU-0178-R2", "KIT CARP. LONGARONE DX CAVALLETTO NU L=5500", "PZ", "1", "CAV == 'idraulico' and CAVL == 5500", S7556, C, ""),
    ("Cavalletto", "NU-0179-R2", "KIT CARP. LONGARONE SX CAVALLETTO NU L=5500", "PZ", "1", "CAV == 'idraulico' and CAVL == 5500", S7556, C, ""),
    ("Cavalletto", "NU-0107-R2", "KIT CARPENTERIA TRAVERSO CAVALLETTO NU L=5500", "PZ", "1", "CAV == 'idraulico' and CAVL == 5500", S7556, C, ""),
    ("Cavalletto", "NU-0124-R5", "KIT CAVALLETTO NU L=7000", "PZ", "1", "CAV == 'idraulico' and CAVL == 7000", "stampe 593-24, 150_22", C, ""),
    ("Cavalletto", "NU-0184-R2", "KIT CARP. LONGARONE DX CAVALLETTO NU L=7000", "PZ", "1", "CAV == 'idraulico' and CAVL == 7000", "stampa 150_22", C, ""),
    ("Cavalletto", "NU-0185-R2", "KIT CARP. LONGARONE SX CAVALLETTO NU L=7000", "PZ", "1", "CAV == 'idraulico' and CAVL == 7000", "stampa 150_22", C, ""),
    ("Cavalletto", "NU-0119-R2", "KIT CARPENTERIA TRAVERSO CAVALLETTO NU L=7000", "PZ", "1", "CAV == 'idraulico' and CAVL == 7000", "stampa 150_22", C, ""),
    ("Cavalletto", "NU-0120-R2", "CILINDRO IDRAULICO NU L=6000 (ALES 60 STELO 40 CORSA 690)", "PZ", "1", "CAV == 'idraulico' and CAVL in (5500, 7000)", S7556 + ", 593-24, 150_22", C, ""),
    ("Cavalletto", "", "CAVALLETTO RINFORZATO NU L={I} (ruote RU-160-G, come 535-25)", "PZ", "1", "CAV == 'idraulico' and CAVL == 0", "tabella SolidWorks 535-25", T, ""),
    ("Cavalletto", "", "TRAVERSO CAVALLETTO NU 700 (carreggiata +200 mm da scheda NU700_2024)", "PZ", "1", "CAV == 'idraulico' and W == 700", "scheda NU700_2024", T, ""),
    ("Cavalletto", "9003I-R2", "STAFFA FISSAGGIO POSTERIORE NU CAVALLETTO", "PZ", "1", "CAV != 'fisso_piedini'", S7556 + ", 593-24, 150_22", C, ""),
    ("Cavalletto", "NU-0079-R1", "KIT CARPENTERIA STAFFA PISTONE SU NASTRO", "PZ", "1", "CAV == 'idraulico'", S7556 + ", 593-24, 150_22", C, ""),
    ("Cavalletto", "MC-I-0152", "POMPA MAN.IDR.PAM-T25 - S.E. 25CC LT.3", "PZ", "1", "CAV == 'idraulico'", S7556 + ", 593-24, 150_22", C, ""),
    ("Cavalletto", "MC-I-0048", "REGOLATORE DI FLUSSO UNIDIREZIONALE 1/4\"", "PZ", "1", "CAV == 'idraulico'", S7556 + ", 593-24, 150_22", C, ""),
    ("Cavalletto", "MC-I-0014", "NIPLES 1/4\" - 1/4\"", "PZ", "2", "CAV == 'idraulico'", S7556 + ", 593-24, 150_22", C, ""),
    ("Cavalletto", "MC-I-0053", "PROLUNGA GAS M/F 1/4 1/4 L=22", "PZ", "1", "CAV == 'idraulico'", S7556 + ", 593-24, 150_22", C, ""),
    ("Cavalletto", "MC-I-0104", "CURVA 90 F 1/4\" F 1/4\"", "PZ", "1", "CAV == 'idraulico'", S7556 + ", 593-24, 150_22", C, ""),
    ("Cavalletto", "MC-I-0063", "TUBO 1/4 R2", "MT", "1", "CAV == 'idraulico'", "stampe 593-24, 150_22", C, ""),
    ("Cavalletto", "RU-150-G", "RUOTA D.150 GIREVOLE", "PZ", "4", "CAV != 'fisso_piedini'", S7556 + ", 593-24, 150_22", C, ""),
    ("Cavalletto", "TO-PE-0049", "PERNO D20 L.229 CAVALLETTO NU", "PZ", "2", "CAV != 'fisso_piedini'", S7556 + ", 593-24, 150_22", C, ""),
    ("Cavalletto", "9003A", "PIASTRA SUPPORTO RUOTA FVR258F", "PZ", "2", "CAV != 'fisso_piedini'", S7556, C, ""),
    ("Cavalletto", "", "CAVALLETTO {CAV.replace('_', ' ').upper()} NU L={I}", "PZ", "1", "CAV != 'idraulico'", "", T, ""),
    ("Viteria cavalletto", "V-00005", "DADO MEDIO M10 INOX", "PZ", "18", "CAV == 'idraulico'", S7556 + ", 593-24, 150_22, tabella 600_23", C, ""),
    ("Viteria cavalletto", "V-00006", "DADO MEDIO M12 INOX", "PZ", "8", "CAV == 'idraulico'", "idem", C, ""),
    ("Viteria cavalletto", "V-00007", "DADO MEDIO M14 INOX", "PZ", "2", "CAV == 'idraulico'", "idem", C, ""),
    ("Viteria cavalletto", "V-00047", "RONDELLA PIANA M8 INOX", "PZ", "4", "CAV == 'idraulico'", "idem", C, ""),
    ("Viteria cavalletto", "V-00048", "RONDELLA PIANA M10 INOX", "PZ", "4", "CAV == 'idraulico'", "idem", C, ""),
    ("Viteria cavalletto", "V-00049", "RONDELLA PIANA M12 INOX", "PZ", "8", "CAV == 'idraulico'", "idem", C, ""),
    ("Viteria cavalletto", "V-00050", "RONDELLA PIANA M14 INOX", "PZ", "2", "CAV == 'idraulico' and CAVL == 7000", "stampe 593-24, 150_22", C, ""),
    ("Viteria cavalletto", "V-00083", "VITE A2-70 TE M8*40 UNI 5739", "PZ", "4", "CAV == 'idraulico'", "idem", C, ""),
    ("Viteria cavalletto", "V-00089", "VITE A2-70 TE M10*15 UNI 5739", "PZ", "16", "CAV == 'idraulico'", "idem", C, ""),
    ("Viteria cavalletto", "V-00099", "VITE A2-70 TE M10*80 UNI 5737", "PZ", "2", "CAV == 'idraulico'", "idem", C, ""),
    ("Viteria cavalletto", "V-00111", "VITE A2-70 TE M12*70 UNI 5737", "PZ", "8", "CAV == 'idraulico' and CAVL != 7000", S7556 + ", tabella 600_23", C, ""),
    ("Viteria cavalletto", "V-00112", "VITE A2-70 TE M12*80 UNI 5737", "PZ", "8", "CAV == 'idraulico' and CAVL == 7000", "stampe 593-24, 150_22", C, ""),
    ("Viteria cavalletto", "V-00118", "VITE A2-70 TE M14*35 UNI 5739", "PZ", "2", "CAV == 'idraulico'", "idem", C, ""),
    ("Viteria cavalletto", "V-00323", "SEGER PER ESTERNI D.20 INOX", "PZ", "4", "CAV == 'idraulico'", "idem", C, ""),
    # --- quadro
    ("Quadro elettrico", "ME-KB4A", "QUADRO ELETTRICO KLINGER BORN 4 AMPERE", "PZ", "1", "QUADRO == 'onoff'", S7556, C, ""),
    ("Quadro elettrico", "ME-INV-0014", "INVERTER 1.5KW (MOTOVARIO) 400 V 3 PH", "PZ", "1", "QUADRO == 'inverter' and KW <= 1.5", "stampa 001-26", C, ""),
    ("Quadro elettrico", "", "INVERTER 2,2KW (MOTOVARIO)", "PZ", "1", "QUADRO == 'inverter' and KW == 2.2", "disegno 293-24", T, ""),
    ("Quadro elettrico", "ME-INV-0022", "INVERTER 4.0KW (MOTOVARIO) 400V", "PZ", "1", "QUADRO == 'inverter' and KW >= 3", "tabella SolidWorks 535-25", D, ""),
    ("Quadro elettrico", "NU-0024-R2", "KIT QUADRO ELETTRICO NU L=4500", "PZ", "1", "I == 4500", S7556, C, ""),
    ("Quadro elettrico", "", "KIT QUADRO ELETTRICO NU L={I}", "PZ", "1", "I != 4500", "", T, ""),
    ("Quadro elettrico", "9003AL-R2", "STAFFA QUADRO ELETTRICO NU", "PZ", "1", "", S7556, C, ""),
    ("Quadro elettrico", "TRA-TU-0042-R", "TUBO PASSACAVI NU L=4500", "PZ", "1", "I == 4500", S7556, C, ""),
    ("Quadro elettrico", "", "TUBO PASSACAVI NU L={I}", "PZ", "1", "I != 4500", "", T, ""),
    ("Quadro elettrico", "TI304-020-015", "TUBO INOX 304 D. 20*1.5", "MT", "round(0.48 * I / 1000, 2)", "", S7556 + ": 2,14 m per I=4500", D, ""),
    # --- sgancio rapido
    ("Sgancio rapido", "NU-0052-R4", "KIT ANTERIORE NU SGANCIO RAPIDO TAMBURO", "PZ", "1", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "NU-0209", "KIT CARPENTERIA PIASTRA DX SGANCIO RAPIDO", "PZ", "1", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "NU-0210", "KIT CARPENTERIA PIASTRA SX SGANCIO RAPIDO", "PZ", "1", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "NU-0211", "KIT CARPENTERIA BARRA FILETTATA SGANCIO RAPIDO", "PZ", "2", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "9003BY-R1", "BRACCETTO SGANCIO RAPIDO NU", "PZ", "4", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "9003BW", "STAFFA TIRANTE SU TESTA SGANCIO RAPIDO", "PZ", "2", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "9003BZ", "SPESSORE LEVA SGANCIO RAPIDO NU", "PZ", "4", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "9003AA-R1", "DISCHETTO BR NU", "PZ", "1", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "MC-S-0024", "SUPPORTO CHIUSO UCF 206 C STAGNO CON PARAOLIO", "PZ", "1", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "MC-S-0043", "SUPPORTO APERTO UCF 206 C STAGNO CON PARAOLIO", "PZ", "1", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "V-00005", "DADO MEDIO M10 INOX", "PZ", "8", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "V-00013", "DADO MEDIO M8 INOX AUTOBLOCCANTE", "PZ", "6", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "V-00047", "RONDELLA PIANA M8 INOX", "PZ", "1", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "V-00048", "RONDELLA PIANA M10 INOX", "PZ", "8", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "V-00080", "VITE A2-70 TE M8*25 UNI 5739", "PZ", "1", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "V-00082", "VITE A2-70 TE M8*35 UNI 5739", "PZ", "4", "SGANCIO", S7556, C, ""),
    ("Sgancio rapido", "V-00084", "VITE A2-70 TE M8*45 UNI 5739", "PZ", "2", "SGANCIO", S7556, C, ""),
    # --- scivolo rotante (stampa 403-24, NU 300)
    ("Scivolo rotante", "NU-0034-R4", "KIT SCIVOLO ROTANTE NU 300", "PZ", "1", "SCIVOLO == 'rotante' and W == 300", "stampa 403-24", C, ""),
    ("Scivolo rotante", "9003BE-R1", "TRAMOGGIA SCARICO NU 300", "PZ", "2", "SCIVOLO == 'rotante' and W == 300", "stampa 403-24", C, ""),
    ("Scivolo rotante", "9003BI-R2", "SCIVOLO TRAMOGGIA SCARICO NU 300", "PZ", "1", "SCIVOLO == 'rotante' and W == 300", "stampa 403-24", C, ""),
    ("Scivolo rotante", "9003EB", "PISTA RUOTA SCIVOLO ROTANTE NU300", "PZ", "4", "SCIVOLO == 'rotante' and W == 300", "stampa 403-24", C, ""),
    ("Scivolo rotante", "9003EC-R1", "RALLA SCIVOLO ROTANTE NU300", "PZ", "4", "SCIVOLO == 'rotante' and W == 300", "stampa 403-24", C, ""),
    ("Scivolo rotante", "TRA-PI-0047", "ANELLO SOSTEGNO RALLA NU 300", "PZ", "1", "SCIVOLO == 'rotante' and W == 300", "stampa 403-24", C, ""),
    ("Scivolo rotante", "TRA-PL-0018-R", "RUOTA RALLA SCIVOLO ROTANTE NU", "PZ", "4", "SCIVOLO == 'rotante'", "stampa 403-24", C, ""),
    ("Scivolo rotante", "TRA-TU-0204", "TUBO RUOTA SCIVOLO ROTANTE NU", "PZ", "4", "SCIVOLO == 'rotante'", "stampa 403-24", C, ""),
    ("Scivolo rotante", "", "KIT SCIVOLO ROTANTE NU {W}", "PZ", "1", "SCIVOLO == 'rotante' and W != 300", "", T, ""),
    ("Scivolo rotante", "V-00005", "DADO MEDIO M10 INOX", "PZ", "4", "SCIVOLO == 'rotante'", "stampa 403-24", C, ""),
    ("Scivolo rotante", "V-00048", "RONDELLA PIANA M10 INOX", "PZ", "8", "SCIVOLO == 'rotante'", "stampa 403-24", C, ""),
    ("Scivolo rotante", "V-00097", "VITE A2-70 TE M10*60 UNI 5739", "PZ", "4", "SCIVOLO == 'rotante'", "stampa 403-24", C, ""),
    ("Scivolo rotante", "V-00287", "RONDELLA M10 INOX FASCIA LARGA D.10x30", "PZ", "8", "SCIVOLO == 'rotante'", "stampa 403-24", C, ""),
]

# Motori: dalle schede tecniche 2024 (potenza per larghezza e interasse) e dalle stampe per i codici
MOTORI = [
    # condizione, kw, pam, motore, riduttore, des_riduttore, flangia, braccio, taglia, stato, fonte
    ("KW == 1.1", 1.1, "PAM90", "MMEIE2-1.1KW", "MR-NMRV_P075", "RID NMRV_P075-I=25-D=28-B3", "MR-FM-NMRV0", "MR-NMRV075-B", "NMRV075", "dedotto", "stampa 024_20 (motore), 7556 (riduttore)"),
    ("KW == 1.5", 1.5, "PAM90", "MMEIE3-1.5KW", "MR-NMRV_P075", "RID NMRV_P075-I=25-D=28-B3", "MR-FM-NMRV0", "MR-NMRV075-B", "NMRV075", "confermato", "stampe 7556, 593-24"),
    ("KW == 2.2", 2.2, "PAM100", "MMEIE3-2.2KW", "MR-NMRV_P090", "RID NMRV_P090-I=25-D=35-B3", "", "MR-NMRV090-B", "NMRV090", "da confermare", "disegni 346-24, 293-24; riduttore come 3 kW"),
    ("KW >= 3.0", 3.0, "PAM100", "MMEIE3-3.0KW", "MR-NMRV_P090", "RID NMRV_P090-I=30-D=35-B3", "", "MR-NMRV090-B", "NMRV090", "confermato", "stampa 734_23, tabella 535-25"),
]
# potenza per larghezza e interasse massimo (schede NU300/NU500/NU700_2024; sopra 7000 come 535-25)
POTENZE = [(300, 3500, 1.1), (300, 5000, 1.5), (300, 7000, 2.2), (300, 99999, 3.0),
           (500, 3500, 1.1), (500, 5000, 1.5), (500, 7000, 2.2), (500, 99999, 3.0),
           (700, 3000, 1.1), (700, 4500, 1.5), (700, 6000, 2.2), (700, 99999, 3.0)]

# Misure dalle schede tecniche 2024 (A interasse, C lunghezza, D h scarico, E altezza max, I ingombro largo, L, N, peso, portata)
SCHEDE = {
    300: [(2500, 2975, "1160-1625", 2275, 1410, 235), (3000, 3430, "1355-1960", 2615, 1550, 250), (3500, 3935, "1585-2305", 2955, 1610, 265),
          (4000, 4320, "1815-2645", 3295, 1710, 280), (4500, 4870, "1830-3010", 3655, 2225, 295), (5000, 5330, "2035-3350", 4005, 2225, 330),
          (5500, 5790, "2245-3695", 4345, 2225, 355), (6000, 6235, "2470-4000", 4685, 2445, 375), (6500, 6690, "2675-4340", 4990, 2445, 395),
          (7000, 7150, "2885-4675", 5325, 2445, 415)],
    500: [(2500, 2975, "1160-1625", 2275, 1410, 255), (3000, 3430, "1355-1960", 2615, 1550, 280), (3500, 3935, "1585-2305", 2955, 1610, 305),
          (4000, 4320, "1815-2645", 3295, 1710, 330), (4500, 4870, "1830-3010", 3655, 2225, 355), (5000, 5330, "2035-3350", 4005, 2225, 380),
          (5500, 5790, "2245-3695", 4345, 2225, 405), (6000, 6235, "2470-4000", 4685, 2445, 430), (6500, 6690, "2675-4340", 4990, 2445, 455),
          (7000, 7150, "2885-4675", 5325, 2445, 480)],
    700: [(2500, 2975, "1160-1625", 2275, 1610, 295), (3000, 3430, "1355-1960", 2615, 1750, 325), (3500, 3935, "1585-2305", 2955, 1810, 355),
          (4000, 4320, "1815-2645", 3295, 1910, 385), (4500, 4870, "1830-3010", 3655, 2425, 415), (5000, 5330, "2035-3350", 4005, 2425, 440),
          (5500, 5790, "2245-3695", 4345, 2425, 470), (6000, 6235, "2470-4000", 4685, 2645, 500), (6500, 6690, "2675-4340", 4990, 2645, 530),
          (7000, 7150, "2885-4675", 5325, 2645, 560)],
}
PORTATA = {300: (24, 27), 500: (40, 45), 700: (50, 63)}
TRAMOGGE = {300: "1000", 500: "1200", 700: "1400"}

TESTO = [
    (10, "", "N°01 Nastro elevatore {('per ' + PRODOTTO + ' ') if PRODOTTO else ''}interamente realizzato in AISI304 con le seguenti caratteristiche:"),
    (20, "", "Telaio portante con struttura in tubolare per rendere completamente lavabile il trasportatore senza la rimozione di alcuna parte"),
    (30, "", "Lunghezza utile (interasse tamburi): {I} mm."),
    (40, "", "Larghezza trasportatore: {W + 70} mm."),
    (50, "", "Larghezza utile palette di trasporto: {W} mm."),
    (60, "", "Altezza palette di trasporto: 50 mm."),
    (70, "", "Canala di gocciolamento con vasca per la raccolta di eventuale mosto munita di N°01 Attacco DN50F Scarico mosto"),
    (75, "I > 7000", "Telaio rinforzato"),
    (80, "", "Tappeto in PVC compatibile con gli alimenti"),
    (90, "", "Motoriduttore a vite senza fine con motore IP55 trifase 380 V. da {KWT} kW."),
    (100, "I > 7500", "Tamburo motore rivestito in gomma ø220 mm."),
    (101, "I <= 7500", "Tamburo motore rivestito in gomma"),
    (105, "SGANCIO", "Sgancio rapido del tamburo motore manuale"),
    (110, "TRAM == 'standard'", "Tramoggia di carico larghezza {TRAM_G} mm. con altezza: 650 mm. da terra"),
    (111, "TRAM != 'standard'", "{TRAM_DES}"),
    (120, "SCIVOLO == 'nessuno'", "Tramoggia di scarico"),
    (121, "SCIVOLO == 'rotante'", "Scivolo rotante con regolazione manuale"),
    (130, "CAV == 'idraulico'", "Cavalletto di sostegno regolabile tramite martinetto idraulico azionato da pompa manuale e con ruote"),
    (131, "CAV == 'idraulico'", "Altezza di scarico regolabile da {HMIN} a {HMAX} mm. circa"),
    (132, "CAV == 'fisso_ruote'", "Cavalletto di sostegno fisso con ruote"),
    (133, "CAV == 'fisso_piedini'", "Cavalletto di sostegno fisso con piedini registrabili"),
    (140, "QUADRO == 'onoff'", "Quadro elettrico di comando con interruttore di marcia e fungo di emergenza"),
    (141, "QUADRO == 'inverter'", "Quadro elettrico con inverter elettronico per variare la velocità e fungo di emergenza"),
    (150, "", "Portata indicativa {PORT} m³/h a 0,44 m/s"),
    (160, "", "Documentazione C.E."),
]

ORE = [
    ("tariffa_oraria", 42, "euro/ora: fogli dei conti a mano 2026 (volume 89); Carpenteria.xlsx dice 41"),
    ("ore_base", 13.4, "ore di montaggio a I=4500: mediana dei rapportini di 401 commesse NU 2021-2026 (564 euro) diviso 42"),
    ("ore_per_metro", 1.0, "ore in piu' o in meno per ogni metro di interasse rispetto a 4500 (da confermare)"),
    ("ore_sgancio", 1.0, "da confermare"),
    ("ore_inverter", 0.5, "da confermare"),
    ("ore_cavalletto_idraulico", 1.5, "da confermare"),
]

LEGGIMI = [
    "Regole del configuratore NU (nastro elevatore uva). Si cambiano qui, senza toccare il programma.",
    "Foglio Distinta: una riga per pezzo. condizione = quando entra; quantita = numero o formula; {..} nel codice o nella descrizione viene calcolato.",
    "Variabili: W larghezza (300/500/700), I interasse mm, LC = I - 1000 (tratto centrale), MOD[1500], MOD[2000], MOD[3000] (moduli di fondo),",
    "   RESTO (mm che i moduli non coprono), TRAM, CAV, CAVL (taglia cavalletto 3500/5500/7000, 0 = fuori taglia), QUADRO, SGANCIO, SCIVOLO,",
    "   KW (potenza dal foglio Potenze), MOT (riga del foglio Motori: MOT['motore'], MOT['riduttore']...).",
    "stato: confermato = codice letto in una stampa Onda; dedotto = regola ricavata (quantita' o uso); da confermare; da trovare = codice che manca; stima = riga senza codice con prezzo calcolato (colonna prezzo).",
    "Foglio Potenze: potenza per larghezza e interasse massimo (schede NU300/500/700_2024). Foglio Motori: codici per potenza.",
    "Foglio Schede: misure della scheda tecnica 2024 per larghezza e interasse. Foglio Testo: righe del testo d'offerta. Foglio Ore: tariffa e ore.",
    "Il tratto centrale e' I - 1000: lo confermano le viste NU-MAC (quota 2500 su I=3500, 2000 su 3000, 4000 su 5000, 6000 su 7000).",
    "I prezzi delle righe con codice vengono dall'anagrafica (stampe Onda, favrin_config\\dati\\anagrafica.csv), non da qui.",
]

# rapporto mediano prezzo d'offerta / listino 2026 lordo, offerte NU 2024-2026 (prova a ritroso, prove\risultati): un dato, non una politica
CANALI = [
    ("intermediario", 0.717, 239, "rivenditori, agenti, integratori (canale del volume 46)"),
    ("cliente finale", 0.832, 18, "pochi casi: da leggere con cautela"),
    ("non indicato", 0.749, 52, "offerte senza canale nel volume 46"),
]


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
    foglio("Distinta", ["gruppo", "codice", "descrizione", "um", "quantita", "condizione", "fonte", "stato", "prezzo"], DISTINTA,
           (20, 18, 58, 5, 26, 46, 44, 14, 30))
    foglio("Potenze", ["W", "I_max", "kw"], POTENZE, (8, 10, 8))
    foglio("Motori", ["condizione", "kw", "pam", "motore", "riduttore", "des_riduttore", "flangia", "braccio", "taglia", "stato", "fonte"], MOTORI,
           (14, 6, 8, 16, 16, 30, 22, 16, 10, 14, 40))
    sch = []
    for w, lst in SCHEDE.items():
        for (a, c, d, e, i, peso) in lst:
            sch.append((w, a, c, d, e, i, w + 120, w + 70, peso, PORTATA[w][0], PORTATA[w][1], TRAMOGGE[w]))
    foglio("Schede", ["W", "I", "C_lunghezza", "D_h_scarico", "E_altezza_max", "I_ingombro_largo", "L_largo", "N_telaio", "peso_kg",
                      "portata_m3h", "portata_var_m3h", "tramoggia_G"], sch, (6, 7, 12, 12, 13, 15, 9, 9, 9, 12, 14, 12))
    foglio("Testo", ["ordine", "condizione", "testo"], TESTO, (8, 26, 120))
    foglio("Ore", ["voce", "valore", "nota"], ORE, (26, 10, 110))
    foglio("Canali", ["canale", "rapporto", "voci", "nota"], CANALI, (16, 10, 8, 70))
    wb.save(dest)
    print("scritto", dest, len(DISTINTA), "righe di distinta")


if __name__ == "__main__":
    scrivi(DEST, "--forza" in sys.argv)
