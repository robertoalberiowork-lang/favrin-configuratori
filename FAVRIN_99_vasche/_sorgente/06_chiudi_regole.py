# -*- coding: utf-8 -*-
"""FAVRIN_99 passo 6: chiude le regole della distinta sui dati che ci sono, senza usare le stampe di prova.

    py -3 -I 06_chiudi_regole.py

Si lancia dopo 02_regole.py e prima di 03_prova.py. Le stampe 2025-2026 non si guardano: restano per la prova.
1. rifa' le regole sulle sole stampe fino al 2023 (02_regole.py --fino 2023, in un file a parte);
2. prova quelle regole sulle stampe 2024, che per loro sono nuove: precisione, richiamo, F1;
3. per ogni regola del foglio Regole (ricavate fino al 2024) scrive la colonna 'verifica' e decide lo stato:
   - confermato: dai dati, forte (02_regole.py) e tenuta sul 2024 (F1 >= 0,6, se verificabile);
   - dedotto (tenuta sul 2024): F1 >= 0,6 sul 2024 con la condizione ricavata fino al 2023;
   - dedotto (peso trascurabile): sotto PESO_MIN euro in media per vasca, l'errore non sposta il costo;
   - da confermare (D4 ...): riduttori e gruppi motore, il codice dipende dal rapporto e non dalle misure;
   - da confermare (D6 ...): regola che non tiene sul 2024 e pesa: da guardare con l'ufficio tecnico.
Le righe 'corretto a mano' non si toccano. Riepilogo in dati\\chiusura_regole.txt.
"""
import csv
import os
import subprocess
import sys
from collections import defaultdict, Counter
from statistics import median

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
sys.path.insert(0, BASE)
from vs_config import comune  # noqa: E402

DATI = os.path.join(BASE, "dati")
REGOLE = os.path.join(BASE, "regole_VS.xlsx")
TMP = os.path.join(DATI, "regole_fino_2023.xlsx")
ANNO_VERIFICA = 2024
PESO_MIN = 30.0          # euro medi per vasca sotto cui una riga non sposta il costo (circa lo 0,5% dei commerciali)
F1_MIN = 0.6


def f(x):
    try:
        return float(str(x).replace(",", "."))
    except Exception:  # noqa: BLE001
        return None


def leggi_regole(path):
    import openpyxl
    wb = openpyxl.load_workbook(path)
    ws = wb["Regole"]
    h = [c.value for c in ws[1]]
    return wb, ws, h


def main():
    subprocess.run([sys.executable, "-I", os.path.join(QUI, "02_regole.py"), "--fino", str(ANNO_VERIFICA - 1), "--uscita", TMP],
                   check=True, stdout=subprocess.DEVNULL)
    S = [s for s in csv.DictReader(open(os.path.join(DATI, "stampe_vs.csv"), encoding="utf-8-sig"), delimiter=";") if s.get("L")]
    R = list(csv.DictReader(open(os.path.join(DATI, "righe_vs.csv"), encoding="utf-8-sig"), delimiter=";"))
    per = defaultdict(list)
    for r in R:
        per[r["file"]].append(r)
    ver = [s for s in S if int(s["anno"]) == ANNO_VERIFICA]
    V = [comune.variabili(s) for s in ver]
    pres = [{comune.famiglia_codice(r["codice"]) for r in per[s["file"]]} for s in ver]
    tot_comm = median([sum(f(r["totale"]) or 0 for r in per[s["file"]]) for s in ver])

    _wb23, ws23, h23 = leggi_regole(TMP)
    r23 = defaultdict(list)
    for row in ws23.iter_rows(min_row=2, values_only=True):
        d = dict(zip(h23, row))
        if d.get("codice"):
            r23[comune.famiglia_codice(d["codice"])].append(d)

    def misura(fam, conds):
        """Il codice e' previsto se una qualunque delle sue righe scatta (un codice puo' avere una riga per motorizzazione)."""
        tp = fp = fn = 0
        for v, p in zip(V, pres):
            c = False
            for cond in conds:
                try:
                    c = c or bool(comune.valuta(cond or "True", v, True))
                except ValueError:
                    pass
            if c and fam in p:
                tp += 1
            elif c:
                fp += 1
            elif fam in p:
                fn += 1
        pr = tp / (tp + fp) if tp + fp else None
        rc = tp / (tp + fn) if tp + fn else None
        f1 = 2 * pr * rc / (pr + rc) if pr and rc else (0.0 if (tp + fp + fn) else None)
        return f1, pr, rc, tp + fn

    def peso(d):
        tot = 0.0
        for v in V:
            try:
                if not comune.valuta(d.get("condizione") or "True", v, True):
                    continue
                q = float(comune.valuta(d.get("quantita") or "1", v, 1) or 0)
                pz = float(comune.valuta(d["prezzo"], v)) if d.get("prezzo") not in (None, "") else float(d.get("prezzo_anagrafica") or 0)
            except (ValueError, TypeError):
                continue
            tot += q * pz
        return tot / len(V) if V else 0.0

    wb, ws, h = leggi_regole(REGOLE)
    if "verifica" not in h:
        ws.cell(row=1, column=len(h) + 1, value="verifica")
        h.append("verifica")
    ic = {k: i for i, k in enumerate(h)}
    conta = Counter()
    righe_txt = []
    for row in ws.iter_rows(min_row=2):
        d = {k: row[i].value for k, i in ic.items()}
        if not d.get("codice"):
            continue
        st0 = str(d.get("stato") or "")
        if st0.startswith("corretto a mano"):
            conta["corretto a mano"] += 1
            continue
        fam = comune.famiglia_codice(d["codice"])
        cod = str(d["codice"])
        motore = d.get("gruppo", "").startswith("1 Motorizzazione") and (cod.startswith("MR-") or cod.startswith("TR-"))
        cand = r23.get(fam, [])
        c23 = [x.get("condizione") for x in cand]
        if cod == "SERVIZIO":
            f1 = None
            nota = "formula dei servizi (minimi quadrati sulle stampe fino al %d)" % ANNO_VERIFICA
        elif c23:
            f1, pr, rc, npos = misura(fam, c23)
            uguale = d.get("condizione") in c23
            nota = "ricavata fino al %d: %s%s; codice sul %d (%d stampe, %d con il codice): F1 %s, precisione %s, richiamo %s" % (
                ANNO_VERIFICA - 1, "stessa condizione" if uguale else "condizione '%s'" % c23[0],
                " (%d righe per questo codice)" % len(c23) if len(c23) > 1 else "", ANNO_VERIFICA, len(V), npos,
                "-" if f1 is None else "%.2f" % f1, "-" if pr is None else "%.2f" % pr, "-" if rc is None else "%.2f" % rc)
        else:
            f1 = None
            nota = "nessuna regola ricavata fino al %d (codice comparso nel %d o troppo raro): non verificabile" % (ANNO_VERIFICA - 1, ANNO_VERIFICA)
        w = peso(d)
        nota += "; peso medio %.0f euro per vasca" % w
        if st0.startswith("confermato"):
            stato = "confermato" if (f1 is None or f1 >= F1_MIN) else "dedotto (confermato fino al %d, non tiene sul %d)" % (ANNO_VERIFICA - 1, ANNO_VERIFICA)
        elif cod == "SERVIZIO":
            stato = "dedotto"
        elif motore:
            stato = ("dedotto (tenuta sul %d)" % ANNO_VERIFICA) if (f1 is not None and f1 >= F1_MIN) else \
                "da confermare (D4: il riduttore si sceglie col rapporto, non dalle misure; costo dalla mediana dei recenti)"
        elif f1 is not None and f1 >= F1_MIN:
            stato = "dedotto (tenuta sul %d)" % ANNO_VERIFICA
        elif w < PESO_MIN:
            stato = "dedotto (peso trascurabile)"
        else:
            stato = "da confermare (D6: non tiene sul %d e pesa %.0f euro: da guardare con l'ufficio tecnico)" % (ANNO_VERIFICA, w)
        row[ic["stato"]].value = stato
        row[ic["verifica"]].value = nota
        conta[stato.split(":")[0].split(" sul ")[0].split(" fino ")[0].rstrip(")") + (")" if "(" in stato else "")] += 1
        righe_txt.append("%-22s %-48s %s | %s" % (cod, str(d.get("condizione"))[:48], stato[:60], nota))
    wb.save(REGOLE)
    os.remove(TMP)
    with open(os.path.join(DATI, "chiusura_regole.txt"), "w", encoding="utf-8") as fh:
        fh.write("Chiusura delle regole sul %d (regole ricavate fino al %d, stampe di prova 2025-2026 non usate)\n" % (ANNO_VERIFICA, ANNO_VERIFICA - 1))
        fh.write("stampe %d: %d; totale commerciali mediano per vasca %.0f euro; peso minimo %.0f euro\n\n" % (ANNO_VERIFICA, len(V), tot_comm, PESO_MIN))
        for k, n in sorted(conta.items()):
            fh.write("%4d  %s\n" % (n, k))
        fh.write("\n" + "\n".join(righe_txt) + "\n")
    for k, n in sorted(conta.items()):
        print("%4d  %s" % (n, k))


if __name__ == "__main__":
    main()
