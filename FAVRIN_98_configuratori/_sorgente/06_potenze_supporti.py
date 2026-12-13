# -*- coding: utf-8 -*-
"""Regole di potenza e supporti delle coclee ricavate dalle offerte, con la prova su offerte non usate.

    py -3 -I _sorgente\\06_potenze_supporti.py

1. Legge le voci coclea 2017-2026 dall'archivio del volume 48 (prove\\leggi_offerte_coc.py).
2. Potenza: per tipo, canala, diametro e prodotto, la potenza piu' frequente nelle offerte di lunghezza vicina
   (finestra di 1 m, allargata se ci sono meno di 5 offerte), resa crescente con la lunghezza e scritta a gradini.
3. Supporti intermedi: per canala e diametro, "il primo dopo A mm, poi uno ogni B mm", con A e B che fanno
   coincidere piu' offerte. Si usano solo le offerte che scrivono i supporti.
4. Prova: regole ricavate dalle offerte 2017-2023, provate sulle 2024-2026 (mai usate per ricavarle).
   Confronto con la regola senza prodotto e con la tabella di prima (ricavata dalle 2024-2026, quindi non una prova pulita).
5. Le tabelle per regole_COC.xlsx si ricavano poi da tutte le offerte 2017-2026: _sorgente\\potenze_supporti.json.

Uscite: _sorgente\\potenze_supporti.json (tabelle e prova), prove\\risultati\\prova_potenze_supporti.csv (offerta per offerta).
"""
import csv
import json
import math
import os
import statistics
import sys
from collections import Counter, defaultdict

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
sys.path.insert(0, os.path.join(VOL, "prove"))
sys.path.insert(0, VOL)

from leggi_offerte_coc import offerte  # noqa: E402

ANNI_REGOLE = tuple(str(a) for a in range(2017, 2024))
ANNI_PROVA = ("2024", "2025", "2026")
ANNI_TUTTI = ANNI_REGOLE + ANNI_PROVA
KW_STD = [1.1, 1.5, 2.2, 3.0, 4.0, 5.5, 7.5, 9.2, 11.0, 15.0, 18.5, 22.0, 30.0]
OUT_JSON = os.path.join(QUI, "potenze_supporti.json")
OUT_CSV = os.path.join(VOL, "prove", "risultati", "prova_potenze_supporti.csv")
TUTTE = "*"


def righe(anni):
    out = []
    for x in offerte(anni):
        p = x["parametri"]
        if not p.get("D") or not p.get("L") or not 1000 <= p["L"] <= 30000:
            continue
        out.append({"offerta": x["offerta"], "anno": x["anno"], "cliente": x["cliente"], "tipo": p["TIPO"], "canala": p["CANALA"],
                    "D": int(p["D"]), "L": int(p["L"]), "classe": p.get("CLASSE") or "",
                    "kw": p["KW"] if p.get("KW") and 0.5 < p["KW"] <= 40 else None, "supporti": p.get("SUPPORTI"), "incl": p.get("INCL"),
                    "tronconi": p.get("TRONCONI")})
    return out


# ------------------------------------------------------------------ potenza
def _moda(vals):
    c = Counter(vals)
    top = max(c.values())
    pari = sorted(k for k, n in c.items() if n == top)
    med = statistics.median(vals)
    return min(pari, key=lambda k: (abs(k - med), k))


def _gradini(campioni, monotono=True):
    """campioni = [(L, kw)] -> [(L_max, kw, offerte_nella_finestra)]; con monotono la potenza non scende allungando la coclea."""
    campioni = sorted(campioni)
    lmax = max(L for L, _k in campioni)
    out, prec = [], 0.0
    for g in range(1000, 30001, 500):
        if g > lmax + 1000:
            break
        for w in (1000, 1500, 2500, 4000):
            fin = [k for L, k in campioni if abs(L - g) <= w]
            if len(fin) >= 5:
                break
        if len(fin) < 3:
            continue
        kw = max(prec, _moda(fin)) if monotono else _moda(fin)
        prec = kw
        if out and out[-1][1] == kw:
            out[-1] = (g, kw, out[-1][2] + len(fin))
        else:
            out.append((g, kw, len(fin)))
    if out:
        out[-1] = (99999, out[-1][1], out[-1][2])
    return out


def _chiavi(tipo, canala, D, classe):
    k = [(tipo, canala, D, classe), (tipo, canala, D, TUTTE)]
    if canala != "U":
        k += [(tipo, "U", D, classe), (tipo, "U", D, TUTTE)]
    return k


def impara_kw(dati, nmin=8, con_prodotto=True, nmin_prodotto=None, monotono=True):
    gruppi = defaultdict(list)
    for r in dati:
        if r["kw"] is None:
            continue
        gruppi[(r["tipo"], r["canala"], r["D"], TUTTE)].append((r["L"], r["kw"]))
        if con_prodotto and r["classe"]:
            gruppi[(r["tipo"], r["canala"], r["D"], r["classe"])].append((r["L"], r["kw"]))
    nmp = nmin_prodotto or nmin
    return {k: {"gradini": _gradini(v, monotono), "offerte": len(v)} for k, v in gruppi.items() if len(v) >= (nmin if k[3] == TUTTE else nmp)}


def prevedi_kw(tab, tipo, canala, D, classe, L):
    for k in _chiavi(tipo, canala, D, classe or TUTTE):
        t = tab.get(k)
        if t and t["gradini"]:
            return next((kw for lm, kw, _n in t["gradini"] if L <= lm), t["gradini"][-1][1]), k
    return None, None


# ------------------------------------------------------------------ supporti
def _sup(L, a, b):
    return max(0, math.ceil((L - a) / float(b)))


def _miglior_ab(campioni):
    best = None
    for a in range(3000, 7001, 250):
        for b in range(3000, 8001, 250):
            ok = sum(1 for L, s in campioni if _sup(L, a, b) == s)
            err = sum(abs(_sup(L, a, b) - s) for L, s in campioni)
            key = (ok, -err, -abs(a - 5000), -abs(b - 5500))
            if best is None or key > best[0]:
                best = (key, a, b)
    return best[1], best[2], best[0][0]


def impara_supporti(dati, nmin=20):
    gruppi = defaultdict(list)
    for r in dati:
        if r["supporti"] is None:
            continue
        gruppi[(r["canala"], r["D"])].append((r["L"], r["supporti"]))
        gruppi[(r["canala"], TUTTE)].append((r["L"], r["supporti"]))
        gruppi[(TUTTE, TUTTE)].append((r["L"], r["supporti"]))
    tab = {}
    for k, v in gruppi.items():
        if len(v) >= nmin:
            a, b, ok = _miglior_ab(v)
            tab[k] = {"primo_dopo": a, "ogni": b, "offerte": len(v), "uguali": ok}
    return tab


def prevedi_supporti(tab, canala, D, L):
    for k in ((canala, D), (canala, TUTTE), (TUTTE, TUTTE)):
        if k in tab:
            return _sup(L, tab[k]["primo_dopo"], tab[k]["ogni"]), k
    return _sup(L, 5000, 5500), None


def impara_tronconi(dati):
    """tronconi = ceil(L / B): il B che fa coincidere piu' offerte (solo quelle che scrivono i tronconi)."""
    v = [(r["L"], r["tronconi"]) for r in dati if r.get("tronconi")]
    best = max(range(6000, 12001, 250), key=lambda b: (sum(1 for L, n in v if max(1, math.ceil(L / float(b))) == n), -abs(b - 9000)))
    return {"ogni": best, "offerte": len(v), "uguali": sum(1 for L, n in v if max(1, math.ceil(L / float(best))) == n)}


# ------------------------------------------------------------------ prova
def _passi(a, b):
    """distanza in gradini standard fra due potenze"""
    def i(x):
        return min(range(len(KW_STD)), key=lambda j: abs(KW_STD[j] - x))
    return abs(i(a) - i(b))


def _tabella_vecchia():
    """La prima tabella di potenza (POTENZE_PRIMA in 03_regole_coc.py: mediane delle offerte 2024-2026)."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("r03", os.path.join(QUI, "03_regole_coc.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return [{"tipo": r[0], "canala": r[1], "D": r[2], "L_max": r[3], "kw": r[4]} for r in m.POTENZE_PRIMA]


def _kw_vecchia(vec, tipo, canala, D, L):
    cand = [r for r in vec if r.get("tipo") == tipo and r.get("canala") == ("U" if canala == "V" else canala) and int(r.get("D") or 0) == D] or \
           [r for r in vec if r.get("tipo") == tipo and r.get("canala") == "U" and int(r.get("D") or 0) == D]
    return next((float(r["kw"]) for r in sorted(cand, key=lambda r: float(r["L_max"])) if L <= float(r["L_max"])), None)


def _opz_kw(opz):
    return {k: opz[k] for k in ("con_prodotto", "nmin_prodotto", "monotono")}


def scegli(tutti):
    """Sceglie anni di partenza, prodotto si/no e soglia dei gruppi per prodotto su due anni di validazione (2022 e 2023),
    ognuno previsto con le offerte degli anni prima. Le offerte 2024-2026 restano fuori dalla scelta."""
    prove = []
    for inizio in (2017, 2019, 2020):
        for con_prodotto in (True, False):
            for nmp in ((10, 25) if con_prodotto else (None,)):
                for mono in (True,):                # la potenza non scende allungando la coclea: vincolo fisico, non si sceglie sui dati
                    opz = {"inizio": inizio, "con_prodotto": con_prodotto, "nmin_prodotto": nmp, "monotono": mono}
                    ug = tot = un = 0
                    for anno_val in (2022, 2023):
                        reg = [r for r in tutti if inizio <= int(r["anno"]) < anno_val]
                        val = [r for r in tutti if int(r["anno"]) == anno_val and r["kw"] is not None]
                        tab = impara_kw(reg, **_opz_kw(opz))
                        for r in val:
                            k, _c = prevedi_kw(tab, r["tipo"], r["canala"], r["D"], r["classe"], r["L"])
                            if k is None:
                                continue
                            tot += 1
                            ug += abs(k - r["kw"]) < 0.01
                            un += _passi(k, r["kw"]) <= 1
                    prove.append(dict(opz, voci=tot, uguali_pct=round(100.0 * ug / max(1, tot), 1), entro_un_gradino_pct=round(100.0 * un / max(1, tot), 1)))
    migliore = max(prove, key=lambda o: (o["uguali_pct"], o["entro_un_gradino_pct"]))
    return migliore, prove


def prova(regole_dati, prova_dati, opz=None):
    opz = opz or {"con_prodotto": True, "nmin_prodotto": None, "monotono": True}
    kwp = impara_kw(regole_dati, **_opz_kw(opz))
    kws = impara_kw(regole_dati, con_prodotto=False, monotono=opz["monotono"])
    sup = impara_supporti(regole_dati)
    tro = impara_tronconi(regole_dati)
    vec = _tabella_vecchia()
    det = []
    for r in prova_dati:
        k1, ch = prevedi_kw(kwp, r["tipo"], r["canala"], r["D"], r["classe"], r["L"])
        k2, _ = prevedi_kw(kws, r["tipo"], r["canala"], r["D"], "", r["L"])
        k3 = _kw_vecchia(vec, r["tipo"], r["canala"], r["D"], r["L"])
        s1, sch = prevedi_supporti(sup, r["canala"], r["D"], r["L"])
        s0 = max(0, math.ceil((r["L"] - 5000) / 5500.0))
        det.append(dict(r, kw_regola=k1, kw_regola_senza_prodotto=k2, kw_tabella_prima=k3, chiave_kw=" ".join(map(str, ch)) if ch else "",
                        supporti_regola=s1, supporti_regola_prima=s0, chiave_supporti=" ".join(map(str, sch)) if sch else "",
                        tronconi_regola=max(1, math.ceil(r["L"] / float(tro["ogni"]))), tronconi_regola_prima=max(1, math.ceil(r["L"] / 9500.0))))

    def misura(campo_pred, campo_vero="kw", passi=True):
        v = [d for d in det if d[campo_vero] is not None and d[campo_pred] is not None]
        if not v:
            return None
        ug = sum(1 for d in v if abs(d[campo_pred] - d[campo_vero]) < 0.01)
        out = {"voci": len(v), "uguali": ug, "uguali_pct": round(100.0 * ug / len(v))}
        if passi:
            un = sum(1 for d in v if _passi(d[campo_pred], d[campo_vero]) <= 1)
            out["entro_un_gradino_pct"] = round(100.0 * un / len(v))
            out["piu_alta_pct"] = round(100.0 * sum(1 for d in v if d[campo_pred] > d[campo_vero] + 0.01) / len(v))
            out["piu_bassa_pct"] = round(100.0 * sum(1 for d in v if d[campo_pred] < d[campo_vero] - 0.01) / len(v))
        else:
            out["entro_uno_pct"] = round(100.0 * sum(1 for d in v if abs(d[campo_pred] - d[campo_vero]) <= 1) / len(v))
        return out
    ris = {"anni_regole": "%s-%s" % (ANNI_REGOLE[0], ANNI_REGOLE[-1]), "anni_prova": "2024-2026",
           "kw_con_prodotto": misura("kw_regola"), "kw_senza_prodotto": misura("kw_regola_senza_prodotto"),
           "kw_tabella_di_prima": misura("kw_tabella_prima"),
           "supporti_regola": misura("supporti_regola", "supporti", False), "supporti_regola_di_prima": misura("supporti_regola_prima", "supporti", False),
           "tronconi_regola": dict(misura("tronconi_regola", "tronconi", False), ogni_mm=tro["ogni"]),
           "tronconi_regola_di_prima_9500": misura("tronconi_regola_prima", "tronconi", False)}
    per_classe = {}
    for c in sorted({d["classe"] or "non scritto" for d in det}):
        dd = [d for d in det if (d["classe"] or "non scritto") == c and d["kw"] is not None and d["kw_regola"] is not None]
        if len(dd) >= 10:
            per_classe[c] = {"voci": len(dd), "uguali_pct": round(100.0 * sum(1 for d in dd if abs(d["kw"] - d["kw_regola"]) < 0.01) / len(dd)),
                             "senza_prodotto_pct": round(100.0 * sum(1 for d in dd if d["kw_regola_senza_prodotto"] is not None and
                                                                     abs(d["kw"] - d["kw_regola_senza_prodotto"]) < 0.01) / len(dd))}
    ris["kw_per_prodotto"] = per_classe
    return ris, det


# ------------------------------------------------------------------ fattori
def fattori(dati):
    """Di quanto la potenza offerta si scosta dalla mediana delle offerte simili (tipo, canala, diametro, lunghezza a 1,5 m)."""
    ref = defaultdict(list)
    k = lambda r: (r["tipo"], r["canala"], r["D"], r["L"] // 1500)  # noqa: E731
    for r in dati:
        if r["kw"]:
            ref[k(r)].append(math.log(r["kw"]))
    res = [(r, math.log(r["kw"]) - statistics.median(ref[k(r)])) for r in dati if r["kw"] and len(ref[k(r)]) >= 4]

    def per(f, nmin=10):
        d = defaultdict(list)
        for r, x in res:
            d[f(r)].append(x)
        return {str(a): {"offerte": len(v), "scarto_medio_pct": round(100 * (math.exp(statistics.mean(v)) - 1)),
                         "piu_alta": sum(1 for x in v if x > 0.01), "piu_bassa": sum(1 for x in v if x < -0.01)}
                for a, v in sorted(d.items(), key=lambda kv: -len(kv[1])) if len(v) >= nmin}
    return {"offerte": len(res), "uguali_alla_mediana": sum(1 for _r, x in res if abs(x) < 0.01),
            "prodotto": per(lambda r: r["classe"] or "non scritto"),
            "inclinazione": per(lambda r: "non scritta" if r["incl"] is None else "%d-%d gradi" % ((r["incl"] // 15) * 15, (r["incl"] // 15) * 15 + 14)),
            "cliente": per(lambda r: r["cliente"] or "?", 25), "anno": per(lambda r: r["anno"])}


def _tabelle_excel(tab_kw, tab_sup, inizio=2017):
    pot = []
    for (tipo, canala, D, classe), t in sorted(tab_kw.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2], kv[0][3] != TUTTE, kv[0][3])):
        for lm, kw, n in t["gradini"]:
            pot.append({"tipo": tipo, "canala": canala, "D": D, "prodotto": "tutti" if classe == TUTTE else classe, "L_max": lm, "kw": kw,
                        "offerte_gruppo": t["offerte"], "fonte": "potenza piu' frequente nelle offerte %d-2026 di lunghezza vicina (06_potenze_supporti.py)" % inizio})
    sup = []
    for (canala, D), t in sorted(tab_sup.items(), key=lambda kv: (kv[0][0] == TUTTE, str(kv[0][0]), kv[0][1] == TUTTE, str(kv[0][1]))):
        sup.append({"canala": "tutte" if canala == TUTTE else canala, "D": "tutti" if D == TUTTE else D, "primo_dopo": t["primo_dopo"],
                    "ogni": t["ogni"], "offerte": t["offerte"], "uguali_pct": round(100.0 * t["uguali"] / t["offerte"]),
                    "fonte": "offerte 2017-2026 che scrivono i supporti (06_potenze_supporti.py)"})
    return pot, sup


def main():
    tutti = righe(ANNI_TUTTI)
    opz, griglia = scegli(tutti)
    reg = [r for r in tutti if r["anno"] in ANNI_REGOLE and int(r["anno"]) >= opz["inizio"]]
    prv = [r for r in tutti if r["anno"] in ANNI_PROVA]
    ris, det = prova(reg, prv, opz)
    ris["scelta_su_2022_2023"] = opz
    ris["griglia_di_scelta"] = griglia
    ris["anni_regole"] = "%d-2023" % opz["inizio"]
    ris["fattori"] = fattori(tutti)
    finali = [r for r in tutti if int(r["anno"]) >= opz["inizio"]]
    pot, sup = _tabelle_excel(impara_kw(finali, **_opz_kw(opz)), impara_supporti(tutti), opz["inizio"])
    ris["voci"] = {"tutte": len(tutti), "regole": len(reg), "prova": len(prv),
                   "con_potenza": sum(1 for r in tutti if r["kw"]), "con_supporti_scritti": sum(1 for r in tutti if r["supporti"] is not None)}
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(det[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(det)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"prova": ris, "Potenze": pot, "Supporti": sup, "Tronconi": impara_tronconi(tutti)}, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in ris.items() if k not in ("fattori", "griglia_di_scelta")}, ensure_ascii=False, indent=1))
    for g in sorted(griglia, key=lambda o: -o["uguali_pct"])[:8]:
        print(g)
    print(json.dumps(ris["fattori"], ensure_ascii=False)[:3000])
    print(len(pot), "righe Potenze;", len(sup), "righe Supporti")
    for s in sup:
        print(s)


if __name__ == "__main__":
    main()
