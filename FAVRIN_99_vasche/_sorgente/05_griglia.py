# -*- coding: utf-8 -*-
"""Griglia chiusa delle sezioni VSS (FAVRIN_99).

Sezione = larghezza max base W, altezza lato opposto HO, altezza lato scarico HS, numero di coclee. La lunghezza resta libera.
Dati: offerte di vasca 2020-2026 con prezzo (dati\\ancore_vs.csv, una vasca per riga) e vasche costruite 2017-2026 (storico vasche,
volume 82). Le sezioni di listino VSA e VSB sono gia' in griglia.
Scelta: si prende ogni volta la sezione che copre piu' vasche non ancora coperte, con tolleranza di 100 mm su W, HO e HS
(una richiesta a 100 mm da una sezione di griglia si fa con la sezione di griglia). Si riporta anche la copertura esatta.
Uscite: foglio "Griglia VSS" in regole_VS.xlsx, dati\\griglia_curva.csv, dati\\griglia_riepilogo.txt
Uso: py -3 -I 05_griglia.py [--sezioni N]
"""
import argparse
import csv
import os
from collections import Counter

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
FAV = os.path.dirname(BASE)
DATI = os.path.join(BASE, "dati")
STORICO = os.path.join(FAV, "FAVRIN_82_stime_per_Alessandro", "03_puleo_bicoclea_consuntivi", "_sorgente", "vasche_consuntivi.csv")
REGOLE = os.path.join(BASE, "regole_VS.xlsx")
TOLL = 100
LISTINO = [("VSA", 2450, 2060, 1000, 1), ("VSB", 2000, 1650, 900, 1)]
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.append(s)


def f(x):
    try:
        return float(str(x).replace(",", ".")) if x not in (None, "") else None
    except ValueError:
        return None


def r50(x):
    return int(round(x / 50.0) * 50)


def carica():
    V = []
    for r in csv.DictReader(open(os.path.join(DATI, "ancore_vs.csv"), encoding="utf-8-sig"), delimiter=";"):
        if int(r["anno"]) < 2020:
            continue
        W, HO, HS = f(r["W"]), f(r["H_opp"]), f(r["H_sc"])
        if W and HO and HS and 1500 <= W <= 5000 and 800 <= HS <= HO <= 4000:
            V.append({"fonte": "offerta", "anno": int(r["anno"]), "id": r["numero_offerta"], "W": W, "HO": HO, "HS": HS,
                      "NCO": int(f(r["n_coclee"]) or 1), "cliente": r["cliente"]})
    for r in csv.DictReader(open(STORICO, encoding="utf-8-sig"), delimiter=";"):
        W, HO, HS = f(r["W"]), f(r["h_opp"]), f(r["h_scarico"])
        nco = int(f(r["coclee"]) or 0)
        if W and HO and HS and nco >= 1 and 1500 <= W <= 5000 and 800 <= HS <= HO <= 4000:
            V.append({"fonte": "costruita", "anno": int(r["anno"]), "id": r["commessa"], "W": W, "HO": HO, "HS": HS, "NCO": min(2, nco),
                      "cliente": r["cliente"]})
    return V


def copre(s, v, toll=TOLL):
    return s[3] == v["NCO"] and abs(s[0] - v["W"]) <= toll and abs(s[1] - v["HO"]) <= toll and abs(s[2] - v["HS"]) <= toll


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sezioni", type=int, default=0, help="numero di sezioni proposte (0 = scelta dalla curva)")
    a = ap.parse_args()
    V = carica()
    n_off = sum(1 for v in V if v["fonte"] == "offerta")
    n_cos = sum(1 for v in V if v["fonte"] == "costruita")
    say("Vasche usate: %d offerte 2020-2026 (una vasca per riga, con prezzo) e %d vasche costruite (storico)" % (n_off, n_cos))
    esatte = Counter((r50(v["W"]), r50(v["HO"]), r50(v["HS"]), v["NCO"]) for v in V)
    say("Sezioni diverse (misure arrotondate a 50 mm): %d; usate una volta sola: %d" % (len(esatte), sum(1 for c in esatte.values() if c == 1)))
    # griglia: prima le due sezioni di listino, poi scelta golosa
    griglia = [(W, HO, HS, n, nome) for nome, W, HO, HS, n in LISTINO]
    cand = list(esatte)
    coperte = [any(copre(s, v) for s in griglia) for v in V]
    curva = []

    def stato(gr):
        cv = [any(copre(s, v) for s in gr) for v in V]
        ce = [any(copre(s, v, 0 if False else 25) for s in gr) for v in V]
        off = [c for c, v in zip(cv, V) if v["fonte"] == "offerta"]
        cos = [c for c, v in zip(cv, V) if v["fonte"] == "costruita"]
        return sum(cv) / len(V) * 100, sum(off) / max(1, len(off)) * 100, sum(cos) / max(1, len(cos)) * 100, sum(ce) / len(V) * 100
    t, o, c, e = stato(griglia)
    curva.append((len(griglia), t, o, c, e))
    while len(griglia) < 30:
        best, gain = None, 0
        for s in cand:
            g = sum(1 for i, v in enumerate(V) if not coperte[i] and copre(s, v))
            if g > gain:
                best, gain = s, g
        if not best:
            break
        griglia.append(best + ("",))
        coperte = [cp or copre(best, v) for cp, v in zip(coperte, V)]
        t, o, c, e = stato(griglia)
        curva.append((len(griglia), t, o, c, e))
    with open(os.path.join(DATI, "griglia_curva.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["sezioni", "copertura_tutte_pct", "copertura_offerte_pct", "copertura_costruite_pct", "copertura_entro_25mm_pct"])
        for r in curva:
            w.writerow([r[0]] + [round(x, 1) for x in r[1:]])
    say("Copertura (tolleranza %d mm su W, HO, HS; stesso numero di coclee) al crescere delle sezioni:" % TOLL)
    for r in curva:
        if r[0] in (2, 4, 6, 8, 10, 12, 15, 20, 25, 30):
            say("  %2d sezioni: %4.1f%% di tutte, %4.1f%% delle offerte, %4.1f%% delle costruite (entro 25 mm: %4.1f%%)" % r)
    if a.sezioni:
        K = a.sezioni
    else:
        # ci si ferma quando una sezione in piu' aggiunge meno dell'1% delle vasche
        K = next((curva[i][0] for i in range(1, len(curva)) if curva[i][1] - curva[i - 1][1] < 1.0), curva[-1][0])
        K = max(K - 1, 6)
    G = griglia[:K]
    say("Griglia proposta: %d sezioni, copertura %.1f%% (offerte %.1f%%, costruite %.1f%%)" % tuple([K] + list(curva[K - 2][1:4])))
    righe = []
    for k, s in enumerate(G, 1):
        nome = s[4] or "S%02d" % k
        vv = [v for v in V if copre(s, v)]
        cli = Counter(v["cliente"].split(" ")[0].upper().strip(".,") for v in vv if v["cliente"] and not v["cliente"].lower().startswith(("oggetto", "az."))).most_common(3)
        sez = "%s %dx%d/%d%s" % (nome, s[0], s[1], s[2], " BIC" if s[3] >= 2 else "")
        righe.append({"sezione": sez, "W": s[0], "HO": s[1], "HS": s[2], "coclee": s[3],
                      "offerte_coperte": sum(1 for v in vv if v["fonte"] == "offerta"),
                      "costruite_coperte": sum(1 for v in vv if v["fonte"] == "costruita"),
                      "clienti_principali": ", ".join("%s (%d)" % c for c in cli),
                      "nota": "sezione di listino 2026" if s[4] else "proposta FAVRIN_99 da confermare con l'ufficio tecnico"})
        say("  %-26s offerte %3d  costruite %3d  %s" % (sez, righe[-1]["offerte_coperte"], righe[-1]["costruite_coperte"], righe[-1]["clienti_principali"]))
    fuori = [v for v in V if not any(copre(s, v) for s in G)]
    say("Fuori griglia: %d vasche (%.0f%%). Le piu' frequenti fuori griglia:" % (len(fuori), len(fuori) / len(V) * 100))
    fc = Counter((r50(v["W"]), r50(v["HO"]), r50(v["HS"]), v["NCO"]) for v in fuori).most_common(8)
    for (W, HO, HS, n), c in fc:
        say("  %dx%d/%d%s: %d" % (W, HO, HS, " BIC" if n >= 2 else "", c))
    # variante: lato scarico libero (sezione = W e HO), per sapere quanto pesa HS
    cand2 = list(Counter((r50(v["W"]), r50(v["HO"]), 0, v["NCO"]) for v in V))
    cop2 = [False] * len(V)

    def copre2(s, v):
        return s[3] == v["NCO"] and abs(s[0] - v["W"]) <= TOLL and abs(s[1] - v["HO"]) <= TOLL
    for k in range(K):
        best = max(cand2, key=lambda s: sum(1 for i, v in enumerate(V) if not cop2[i] and copre2(s, v)))
        cop2 = [cp or copre2(best, v) for cp, v in zip(cop2, V)]
    say("Variante con lato scarico libero (sezione = larghezza e lato opposto): %d sezioni coprono il %.1f%%" % (K, sum(cop2) / len(V) * 100))
    # foglio nel file delle regole
    import openpyxl
    from openpyxl.styles import Font, PatternFill
    wb = openpyxl.load_workbook(REGOLE)
    if "Griglia VSS" in wb.sheetnames:
        del wb["Griglia VSS"]
    ws = wb.create_sheet("Griglia VSS", 3)
    campi = list(righe[0])
    ws.append(campi)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="365F91")
    for r in righe:
        ws.append([r[k] for k in campi])
    for i, wd in enumerate((28, 8, 8, 8, 8, 16, 18, 40, 50)):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = wd
    ws.append([])
    ws.append(["Sezione: W larghezza max base, HO altezza lato opposto, HS altezza lato scarico (mm). La lunghezza resta libera."])
    ws.append(["Copertura con tolleranza %d mm: una richiesta entro 100 mm da una sezione si fa con quella sezione." % TOLL])
    wb.save(REGOLE)
    with open(os.path.join(DATI, "griglia_riepilogo.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
