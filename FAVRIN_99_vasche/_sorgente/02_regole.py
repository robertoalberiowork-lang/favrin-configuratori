# -*- coding: utf-8 -*-
"""FAVRIN_99 passo 2: ricava le regole della distinta vasche dalle stampe Onda e scrive regole_VS.xlsx.

    py -3 -I 02_regole.py [--fino 2024]

Le regole nascono solo dalle stampe fino all'anno --fino (predefinito 2024): le stampe 2025-2026 restano
per la prova a ritroso (03_prova.py). Per ogni codice (famiglia di revisioni) si cerca la condizione,
fatta di una o due misure/dotazioni, che meglio dice quando il codice c'e' (F1 sulle stampe), poi la formula
della quantita' che sbaglia meno. I prezzi d'anagrafica sono la mediana dell'ultimo anno in cui il codice compare.
"""
import argparse
import csv
import os
import re
import sys
from collections import defaultdict, Counter
from itertools import combinations
from statistics import median

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
sys.path.insert(0, BASE)
sys.path.insert(0, QUI)
from vs_config import comune  # noqa: E402

DATI = os.path.join(BASE, "dati")


def f(x):
    try:
        return float(str(x).replace(",", "."))
    except Exception:  # noqa: BLE001
        return None


def carica():
    S = [r for r in csv.DictReader(open(os.path.join(DATI, "stampe_vs.csv"), encoding="utf-8-sig"), delimiter=";")]
    R = list(csv.DictReader(open(os.path.join(DATI, "righe_vs.csv"), encoding="utf-8-sig"), delimiter=";"))
    per = defaultdict(list)
    for r in R:
        per[r["file"]].append(r)
    return S, per


def gruppo(cod, des, cond):
    d = des.upper()
    c = cond or ""
    if cod.startswith("SERVIZIO"):
        return "9 Servizi"
    if cod.startswith("V-"):
        return "8 Viteria"
    if "CANC" in d or "ARGANELLO" in d or "FUNE" in d or "RUOTA PVC" in d or "RUOTA/CARRUCOLA" in d:
        return "6 Protezione a cancello"
    if "ROMPI" in d or "R.PONTE" in d or "R. PONTE" in d:
        return "4 Coclea antiponte"
    if "CHIUS" in d or cod.startswith("K-"):
        return "3 Tunnel e chiusino"
    if "SPONDA" in d or "CENTR" in d or "PROSSIMITY" in d or "SP" in re.findall(r"\b[A-Z]+\b", c) and "not SP" not in c:
        return "5 Sponda idraulica e centralina"
    if "PROT ==" in c:
        return "6 Protezione a cancello"
    if "ROMPI" in d or "R.PONTE" in d or "R. PONTE" in d or re.match(r"C-30|TI304-089", cod) or "AP" in re.findall(r"\b[A-Z]+\b", c) and "not AP" not in c:
        return "4 Coclea antiponte"
    if "CHIUS" in d or cod.startswith("K-") or "TUNNEL" in d or "PARASPRUZZI" in d or "PORTA" in d or "CH ==" in c or "CH in" in c:
        return "3 Tunnel e chiusino"
    if cod.startswith("ME-") or "QUADRO" in d or "QE" in c:
        return "7 Quadro elettrico"
    if re.match(r"C-\d|TI304-1|MP-0001|GU-|TO-BU-000|TO-AL-0003|TO-AL-0002", cod):
        return "2 Coclea principale"
    return "1 Motorizzazione"


def migliore_condizione(pos, neg_tutti, V):
    """pos: indici stampe dove c'e' il codice; restituisce (condizione, f1, precisione, richiamo)."""
    n = len(V)
    best = ("True", 0, 0, 0)
    lit = comune.LETTERALI
    valori = [[fn(v) for v in V] for _t, fn in lit]
    P = set(pos)

    def score(mask):
        tp = sum(1 for i in range(n) if mask[i] and i in P)
        fp = sum(1 for i in range(n) if mask[i] and i not in P)
        fn_ = len(P) - tp
        if tp == 0:
            return 0, 0, 0
        pr, rc = tp / (tp + fp), tp / (tp + fn_)
        return 2 * pr * rc / (pr + rc), pr, rc
    s0 = score([True] * n)
    best = ("True", s0[0], s0[1], s0[2])
    cand = [(lit[i][0], valori[i]) for i in range(len(lit))]
    for t, m in cand:
        s = score(m)
        if s[0] > best[1] + 0.02:
            best = (t, s[0], s[1], s[2])
    for (t1, m1), (t2, m2) in combinations(cand, 2):
        m = [a and b for a, b in zip(m1, m2)]
        s = score(m)
        if s[0] > best[1] + 0.04:
            best = ("%s and %s" % (t1, t2), s[0], s[1], s[2])
    return best


def migliore_quantita(casi):
    """casi: lista (variabili, qta vera). Sceglie la formula con l'errore relativo medio piu' basso."""
    best = None
    for fz in comune.FORMULE_Q:
        err = []
        for v, q in casi:
            try:
                p = comune.valuta(fz, v)
            except ValueError:
                p = None
            if p is None or not q:
                continue
            err.append(abs(p - q) / q)
        if not err:
            continue
        e = sum(err) / len(err)
        if best is None or e < best[1] - 1e-9:
            best = (fz, e)
    moda = Counter(round(q, 2) for _v, q in casi).most_common(1)[0][0]
    em = sum(abs(moda - q) / q for _v, q in casi if q) / max(1, len(casi))
    if best is None or em <= best[1]:
        return ("%g" % moda, em)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fino", type=int, default=2024)
    ap.add_argument("--uscita", default=os.path.join(BASE, "regole_VS.xlsx"))
    a = ap.parse_args()
    S, per = carica()
    S = [s for s in S if s.get("L")]
    train = [s for s in S if int(s["anno"]) <= a.fino]
    V = [comune.variabili(s) for s in train]
    # codici per stampa (famiglia), quantita' e ultimo codice / descrizione / prezzo per anno
    pres = defaultdict(set)
    qta = defaultdict(dict)
    info = {}
    prezzi = defaultdict(lambda: defaultdict(list))
    posizione = defaultdict(list)
    for i, s in enumerate(train):
        righe = [r for r in per[s["file"]] if r["codice"] != "SERVIZIO"]
        for k, r in enumerate(righe):
            fam = comune.famiglia_codice(r["codice"])
            pres[fam].add(i)
            qta[fam][i] = qta[fam].get(i, 0) + (f(r["qta"]) or 0)
            cod = comune.pulisci_codice(r["codice"])
            old = info.get(fam)
            anno = int(s["anno"])
            if old is None or (anno, comune.rev_num(cod)) >= (old[2], comune.rev_num(old[0])):
                des = r["descrizione"]
                if r["codice"].startswith("MMEIE"):
                    m = re.search(r"(\d+(?:\.\d)?)KW", r["codice"])
                    des = "ME IE3 %s KW (motore elettrico)" % (m.group(1).replace(".", ",") if m else "")
                info[fam] = (cod, des, anno, r["um"])
            posizione[fam].append(k / max(1, len(righe)))
    # prezzi d'anagrafica da tutte le stampe (dentro l'anno il prezzo e' fermo)
    for s in S:
        for r in per[s["file"]]:
            if r["codice"] == "SERVIZIO":
                continue
            p = f(r["prezzo_unit"])
            if p is not None:
                prezzi[comune.famiglia_codice(r["codice"])][int(s["anno"])].append(p)
    righe_out = []

    def prezzo_ult(fam):
        anni = prezzi.get(fam, {})
        ult = max(anni) if anni else None
        return (round(median(anni[ult]), 2) if ult else None), ult

    def riga(fam, cond, fz, fonte, stato, f1="", pr="", rc="", eq="", n=0, ordine=0.0):
        cod, des, _a, um = info[fam]
        p, ult = prezzo_ult(fam)
        return {"gruppo": gruppo(cod, des, cond), "codice": cod, "descrizione": des, "um": um or "PZ", "quantita": fz,
                "condizione": cond, "prezzo": "", "fonte": fonte, "stato": stato, "f1": f1, "precisione": pr, "richiamo": rc,
                "err_qta": eq, "n_stampe": n, "prezzo_anagrafica": p, "anno_prezzo": ult, "ordine": ordine, "kit": ""}

    # --- motori: codice dalla potenza, quantita' dal numero di motoriduttori
    fatti = set()
    kw_visti = Counter(v["KW"] for v in V)
    for kw, n in sorted(kw_visti.items()):
        fam = "MMEIE3-%sKW" % ("%g" % kw if kw != int(kw) else "%.1f" % kw)
        if fam not in info or n < 2:
            continue
        ok = sum(1 for i, v in enumerate(V) if v["KW"] == kw and i in pres[fam])
        righe_out.append(riga(fam, "KW == %g" % kw, "NMOT", "stampe Onda 2020-%d: motore presente in %d su %d vasche a %g kW" % (a.fino, ok, n, kw),
                              "confermato" if ok / n >= 0.8 and n >= 10 else "dedotto", n=n, ordine=0.01))
        fatti.add(fam)
    kwap = Counter(v["KWAP"] for v in V if v["AP"])
    for kw, n in kwap.items():
        fam = "MMEIE3-%.1fKW" % kw
        if fam in info:
            ok = sum(1 for i, v in enumerate(V) if v["AP"] and v["KWAP"] == kw and i in pres[fam])
            r = riga(fam, "AP and KWAP == %g" % kw, "1", "stampe Onda: motore antiponte in %d su %d vasche con antiponte" % (ok, n),
                     "confermato" if ok / n >= 0.8 else "dedotto", n=n, ordine=0.5)
            r["gruppo"] = "4 Coclea antiponte"
            righe_out.append(r)
            fatti.add(fam)
    # --- riduttori principali: tabella per potenza, regolazione, trasmissione unica
    rid_re = re.compile(r"^MR-(B\d{3}-\d{4}|STM-|BONF-)")
    rid_ap = set()
    for fam in pres:
        if rid_re.match(fam):
            c_, f1_, _p, _r = migliore_condizione(sorted(pres[fam]), None, V)
            if c_ == "AP" and f1_ >= 0.75:
                rid_ap.add(fam)
    chiave = lambda v: (v["KW"], v["VAR"], v["NCO"] >= 2 and v["NMOT"] == 1)  # noqa: E731
    tab = defaultdict(Counter)
    recenti = defaultdict(list)      # prezzi d'anagrafica dei riduttori usati negli ultimi due anni del ricavo
    for i, v in enumerate(V):
        rr = [fam for fam in pres if i in pres[fam] and rid_re.match(fam) and fam not in rid_ap]
        if rr:
            rr.sort(key=lambda fm: -(prezzo_ult(fm)[0] or 0))
            tab[chiave(v)][rr[0]] += 1
            if int(train[i]["anno"]) >= a.fino - 1 and prezzo_ult(rr[0])[0]:
                recenti[chiave(v)].append(prezzo_ult(rr[0])[0])
    flangia = {}
    for fam in pres:
        m = re.match(r"^MR-(B\d{3})-F[A-Z]$", fam)
        if m:
            flangia.setdefault(m.group(1), Counter())[fam] = len(pres[fam])
    for (kw, var, trasm), cnt in sorted(tab.items()):
        fam, n = cnt.most_common(1)[0]
        tot = sum(cnt.values())
        cond = "KW == %g and %s and %s" % (kw, "VAR" if var else "not VAR", "NCO >= 2 and NMOT == 1" if trasm else "NMOT == NCO")
        rr_ = riga(fam, cond, "1" if trasm else "NMOT",
                   "stampe Onda: riduttore piu' usato in %d su %d vasche con questa motorizzazione" % (n, tot),
                   "confermato" if n / tot >= 0.7 and tot >= 5 else ("dedotto" if n / tot >= 0.5 else "da confermare"), n=tot, ordine=0.02)
        rc_ = recenti.get((kw, var, trasm), [])
        if rr_["stato"] != "confermato" and len(rc_) >= 3:
            # il codice dipende dal rapporto (non dalle misure): il costo si prende dai riduttori usati di recente
            rr_["prezzo"] = "%.2f" % median(rc_)
            rr_["fonte"] += "; prezzo: mediana dei %d riduttori usati %d-%d con questa motorizzazione (%.0f-%.0f euro)" % (
                len(rc_), a.fino - 1, a.fino, min(rc_), max(rc_))
        righe_out.append(rr_)
        # gruppo motorizzazione (TR-...) che va col riduttore: B123/B103/B143 -> TR-0018, STM EXB -> TR-0036, Bonfiglioli -> TR-0067
        con = [i for i in pres[fam]]
        trc = Counter(t for t in pres if t.startswith("TR-") for i in con if i in pres[t])
        if trc:
            tfam, tn = trc.most_common(1)[0]
            if tn / len(con) >= 0.5:
                righe_out.append(riga(tfam, cond, "1" if trasm else "NMOT",
                                      "stampe Onda: gruppo motorizzazione insieme a questo riduttore in %d su %d stampe" % (tn, len(con)),
                                      "dedotto", n=tot, ordine=0.025))
                fatti.add(tfam)
        mb = re.match(r"^MR-(B\d{3})", fam)
        if mb and mb.group(1) in flangia:
            ff = flangia[mb.group(1)].most_common(1)[0][0]
            righe_out.append(riga(ff, cond, "1" if trasm else "NMOT", "flangia d'uscita del riduttore %s nelle stampe" % mb.group(1),
                                  "dedotto", n=tot, ordine=0.03))
        fatti.add(fam)
    for b, cnt in flangia.items():
        for ff in cnt:
            if not any(r["codice"].startswith(ff) for r in righe_out if r["condizione"].startswith("AP")):
                fatti.add(ff)
    # --- kit e loro pezzi: se il kit ha un prezzo, i pezzi elencati sotto non si contano due volte
    kit_prezzo = defaultdict(dict)
    for i, s in enumerate(train):
        for r in per[s["file"]]:
            fam = comune.famiglia_codice(r["codice"])
            if r["descrizione"].upper().startswith(("KIT", "MOT. VS", "TRASMISSIONE", "GRUPPO")):
                kit_prezzo[fam][i] = f(r["prezzo_unit"]) or 0
    padre = {}
    for K, pz in kit_prezzo.items():
        p_ult, _u = prezzo_ult(K)
        if not p_ult or p_ult <= 50:
            continue
        s0 = [i for i, p in pz.items() if p <= 50]
        s1 = [i for i, p in pz.items() if p > 50]
        if len(s0) < 3 or len(s1) < 3:
            continue
        for P, idx in pres.items():
            if P == K or P in kit_prezzo:
                continue
            # pezzo del kit: c'e' quando il kit e' a zero (o manca), sparisce quando il kit ha il suo prezzo
            a0 = sum(1 for i in s0 if i in idx) / len(s0)
            a1 = sum(1 for i in s1 if i in idx) / len(s1)
            if a0 >= 0.7 and a1 <= 0.2 and (P not in padre or a0 > padre[P][1]):
                padre[P] = (info[K][0], a0)
    for fam, idx in pres.items():
        if len(idx) < 4 or fam in fatti or fam.startswith("MMEIE"):
            continue
        cond, f1, pr, rc = migliore_condizione(sorted(idx), None, V)
        if f1 < 0.6 or (len(idx) < 8 and f1 < 0.75):
            continue
        casi = [(V[i], qta[fam][i]) for i in idx if comune.valuta(cond, V[i])]
        if not casi:
            continue
        fz, eq = migliore_quantita(casi)
        cod, des, anno_cod, um = info[fam]
        anni = prezzi.get(fam, {})
        ult = max(anni) if anni else None
        prezzo = round(median(anni[ult]), 2) if ult else None
        stato = "confermato" if (f1 >= 0.85 and len(idx) >= 10 and eq <= 0.15) else ("dedotto" if f1 >= 0.65 else "da confermare")
        righe_out.append({
            "gruppo": gruppo(cod, des, cond), "codice": cod, "descrizione": des, "um": um or "PZ", "quantita": fz,
            "condizione": cond, "prezzo": "", "fonte": "stampe Onda 3523 %d-%d: %d su %d stampe" % (2020, a.fino, len(idx), len(train)),
            "stato": stato, "f1": round(f1, 2), "precisione": round(pr, 2), "richiamo": round(rc, 2), "err_qta": round(eq, 2),
            "n_stampe": len(idx), "prezzo_anagrafica": prezzo, "anno_prezzo": ult, "ordine": round(median(posizione[fam]), 3),
            "kit": padre[fam][0] if fam in padre else "",
        })
    # servizi: laser c/l e viteria come funzione di lunghezza e coclee (minimi quadrati su due variabili)
    import numpy as np
    X, y = [], []
    for i, s in enumerate(train):
        sv = sum(f(r["totale"]) or 0 for r in per[s["file"]] if r["codice"] == "SERVIZIO")
        if sv > 0:
            X.append([1.0, V[i]["LM"], V[i]["NCO"] - 1, 1.0 if V[i]["SP"] else 0.0, 1.0 if V[i]["AP"] else 0.0])
            y.append(sv)
    coef = np.linalg.lstsq(np.array(X), np.array(y), rcond=None)[0]
    fz = "round(%.0f + %.0f * LM + %.0f * (NCO - 1) + %.0f * SP + %.0f * AP, -1)" % tuple(coef)
    righe_out.append({"gruppo": "9 Servizi", "codice": "SERVIZIO", "descrizione": "Servizi: laser c/l, viteria e varie", "um": "servizio",
                      "quantita": "1", "condizione": "True", "prezzo": fz,
                      "fonte": "somma righe SERVIZIO di %d stampe, minimi quadrati" % len(y), "stato": "dedotto", "f1": "", "precisione": "",
                      "richiamo": "", "err_qta": "", "n_stampe": len(y), "prezzo_anagrafica": None, "anno_prezzo": None, "ordine": 1.0,
                      "kit": ""})
    righe_out.sort(key=lambda r: (r["gruppo"], r["ordine"]))
    import scrivi_excel
    scrivi_excel.scrivi(a.uscita, righe_out, a.fino, len(train))
    c = Counter(r["stato"] for r in righe_out)
    print("regole:", len(righe_out), dict(c), "->", a.uscita)


if __name__ == "__main__":
    main()
