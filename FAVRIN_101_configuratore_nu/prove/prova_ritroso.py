# -*- coding: utf-8 -*-
"""Prova a ritroso del configuratore NU su dati che NON sono serviti a scrivere le regole (volume 101).

    py -3 -I FAVRIN_101_configuratore_nu\\prove\\prova_ritroso.py

Cinque prove. Per ognuna e' scritto se i dati sono indipendenti dalle regole o no.
  A. Tavole NU-MAC (18 taglie): potenza, quadro, cilindro e pompa. Indipendenti per la prima versione (98), che non le ha lette;
     per la seconda (101) sono la fonte, quindi e' un autocontrollo.
  B. Testi delle offerte NU per uva 2016-2026: potenza e altezza di scarico scritte in offerta contro la configurazione.
     Indipendenti: le regole vengono da schede 2024 e tavole, non dalle offerte.
  C. Prezzo per canale: rapporto prezzo / listino 2026 calcolato senza il cliente dell'offerta (validazione incrociata),
     e calcolato sul 2024-2025 per provare il 2026. La prima versione lo misurava sulle stesse offerte (7,5%).
  D. Costo: acquisti della configurazione contro i materiali delle commesse NU 2021-2026 (consuntivi ondaiQ, volume 46). Indipendente.
  E. Distinte: le 5 stampe Onda dei nastri. NON indipendente: sono le stampe da cui sono nate le regole. Solo per memoria.
Uscite in prove\\risultati\\.
"""
import csv
import importlib.util
import json
import os
import re
import statistics
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
ARCH = os.path.dirname(VOL)
PKG = os.path.join(ARCH, "FAVRIN_98_configuratori")
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "prove"))

from favrin_config import nu  # noqa: E402

OUT = os.path.join(QUI, "risultati")
OFFERTE = os.path.join(ARCH, "FAVRIN_48_stimatore_prezzi", "uscite", "archivio_righe.csv")
COMMESSE = os.path.join(ARCH, "FAVRIN_46_motore_analisi", "uscite", "vendite_ondaiq", "commesse.csv")
TAVOLE = os.path.join(VOL, "dati", "tavole_nu_mac.csv")
csv.field_size_limit(10 ** 9)


def nu98():
    """La prima versione (chat 98) con le sue regole, per confrontarla sugli stessi dati."""
    spec = importlib.util.spec_from_file_location("favrin_config.nu98", os.path.join(VOL, "prima_versione", "nu_98.py"))
    m = importlib.util.module_from_spec(spec)
    m.__package__ = "favrin_config"
    spec.loader.exec_module(m)
    m.FILE_REGOLE = os.path.join(VOL, "prima_versione", "regole_NU_98.xlsx")
    return m


def riassumi(err):
    a = [abs(e) for e in err]
    if not a:
        return {"n": 0}
    return {"n": len(a), "mediana_errore_pct": round(statistics.median(err), 1), "mediana_errore_assoluto_pct": round(statistics.median(a), 1),
            "entro_10pct": round(100.0 * sum(1 for e in a if e <= 10) / len(a)), "entro_25pct": round(100.0 * sum(1 for e in a if e <= 25) / len(a))}


def scrivi_csv(nome, righe):
    if not righe:
        return
    os.makedirs(OUT, exist_ok=True)
    campi = list(righe[0].keys())
    for r in righe:
        for k in r:
            if k not in campi:
                campi.append(k)
    with open(os.path.join(OUT, nome), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campi, delimiter=";")
        w.writeheader()
        for r in righe:
            w.writerow({k: (str(v).replace(".", ",") if isinstance(v, float) else v) for k, v in r.items()})


# ---------------------------------------------------------------- lettura delle offerte
def parse(testo):
    t = testo.replace("–", "-").replace("—", "-").lower()
    p = {}
    m = re.search(r"interasse[^:|]*:?\s*(\d{4,5})", t) or re.search(r"lunghezza utile[^:|]*:?\s*(\d{4,5})", t)
    p["I"] = int(m.group(1)) if m else None
    m = re.search(r"larghezza utile palette[^:|]*:?\s*(\d{3})", t)
    if m:
        p["W"] = int(m.group(1))
    else:
        m = re.search(r"larghezza (?:trasportatore|tappeto|nastro)[^:|]*:?\s*(\d{3})", t)
        p["W"] = (int(m.group(1)) - 70 if m and int(m.group(1)) in (370, 570, 770) else int(m.group(1)) if m else None)
    p["QUADRO"] = "inverter" if "inverter" in t else "onoff"
    p["SGANCIO"] = "sgancio" in t
    p["SCIVOLO"] = "rotante_catena" if "catena" in t else "rotante" if "scivolo rotante" in t or "scivolo di scarico rotante" in t else "nessuno"
    p["TRAM"] = ("ribaltamento" if "ribaltamento" in t else "enoveneta" if "1800x1800" in t else "maggiorata" if "maggiorata" in t
                 else "cernita" if "cernita" in t else "cma" if "cma" in t else "standard")
    p["CAV"] = ("idraulico" if ("idraulic" in t or "martinetto" in t) else "fisso_piedini" if "piedini" in t
                else "fisso_ruote" if "ruote" in t else "idraulico")
    p["FONDO"] = "fondo nastro drenante" in t or "drenante ed apribile" in t
    p["PROBOSCIDE"] = "proboscide" in t
    p["RULL"] = "rull100" in t or "gruppo pigiante" in t
    p["VARIATORE"] = "variatore" in t
    # dati dichiarati in offerta, non parametri
    m = re.search(r"(?:motore|motoriduttore)[^|]{0,80}?(\d+[.,]\d+|\d+)\s*kw", t)
    d = {"kw": float(m.group(1).replace(",", ".")) if m else None}
    m = re.search(r"altezza[^|]{0,40}?scarico[^|0-9]{0,40}?(\d{3,4})\s*(?:mm\.?)?\s*(?:a|-|/)\s*(\d{3,4})", t)
    d["hmin"], d["hmax"] = (int(m.group(1)), int(m.group(2))) if m else (None, None)
    d["uva"] = "uv" in t[:120]
    return p, d


def offerte_nu():
    out = []
    with open(OFFERTE, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["sigla"] != "NU" or r["tipo_riga"] != "voce" or r["e_ultima_revisione"] == "0":
                continue
            p, d = parse(r["testo"])
            if p.get("W") not in (300, 500, 700) or not p.get("I") or not 2000 <= p["I"] <= 12000:
                continue
            try:
                q = int(float(r["quantita"] or 1))
            except ValueError:
                q = 1
            out.append({"offerta": r["numero_offerta"], "anno": r["anno"], "canale": r["canale_46"] or "non indicato", "cliente": r["cliente_norm"],
                        "quantita": q, "prezzo": float(r["prezzo_eur"]) if r["prezzo_eur"] else None, "parametri": p, "dichiarato": d})
    return out


# ---------------------------------------------------------------- A. tavole
def prova_tavole(vecchio):
    tav = {}
    with open(TAVOLE, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            nome = os.path.basename(r["file"]).upper()
            if not r["W"] or not r["I_titolo"] or not r["kw"]:
                continue
            k = (int(r["W"]), int(r["I_titolo"]))
            # la tavola vera (file NU-MAC o suo PDF) vale piu' del disegno d'offerta, che puo' avere il motore cambiato
            prio = 0 if "NU-MAC" in nome else 1
            if k not in tav or prio < tav[k][0] or (prio == tav[k][0] and r["quadro_A"] and not tav[k][1]["quadro_A"]):
                tav[k] = (prio, r)
    righe = []
    for (W, I), (prio, r) in sorted(tav.items()):
        corsa = int(r["cilindro"].split("CORSA")[-1]) if r["cilindro"] else None
        riga = {"tavola": r["tavola"], "W": W, "I": I, "da": "tavola" if prio == 0 else "disegno d'offerta", "kw_tavola": float(r["kw"]),
                "quadro_tavola": r["quadro_A"], "corsa_tavola": corsa, "pompa_tavola": r["pompa"], "riduttore_tavola": r["riduttore"]}
        for nome, mod in (("98", vecchio), ("101", nu)):
            x = mod.configura({"W": W, "I": I}, uscite=False)
            des = " ".join(rr["descrizione"] for rr in x["distinta"])
            q = re.search(r"KLINGER BORN (\d+) AMPERE", des)
            cil = re.search(r"CORSA (\d+)", " ".join(rr["descrizione"] for rr in x["distinta"] if rr["gruppo"] == "Cavalletto" and "CIL" in rr["descrizione"]))
            cod_cil = " ".join(rr["codice"] or "?" for rr in x["distinta"] if rr["gruppo"] == "Cavalletto" and "CIL" in rr["descrizione"])
            riga["kw_" + nome] = x["kw"]
            riga["quadro_" + nome] = int(q.group(1)) if q else None
            # la prima versione non scrive la corsa: NU-0160 = cilindro piccolo (corsa 311), NU-0120-R2 = grande (690)
            riga["corsa_" + nome] = int(cil.group(1)) if cil else (311 if "NU-0160" in cod_cil else 690 if "NU-0120" in cod_cil else None)
            riga["pompa_" + nome] = "PAM-T12" if "PAM-T12" in des else "PAM-T25" if "PAM-T25" in des else None
            riga["riduttore_" + nome] = "P075" if "NMRV_P075" in des else "P090" if "NMRV_P090" in des else None
        righe.append(riga)
    scrivi_csv("A_tavole.csv", righe)
    ris = {"tavole": len(righe), "di_cui_da_disegni_d_offerta": sum(1 for r in righe if r["da"] != "tavola")}
    for nome in ("98", "101"):
        for voce in ("kw", "quadro", "corsa", "pompa"):
            ok = [r for r in righe if r[voce + "_tavola"] not in (None, "")]
            uguali = sum(1 for r in ok if str(r[voce + "_" + nome]) == str(r[voce + "_tavola"]) or
                         (voce == "kw" and abs(float(r["kw_" + nome]) - float(r["kw_tavola"])) < 0.01))
            ris["%s_%s" % (voce, nome)] = "%d su %d" % (uguali, len(ok))
        ok = [r for r in righe if r["riduttore_tavola"]]
        ris["riduttore_" + nome] = "%d su %d" % (sum(1 for r in ok if r["riduttore_" + nome] and r["riduttore_" + nome] in r["riduttore_tavola"]), len(ok))
    ris["nota"] = "98: dati indipendenti. 101: le tavole sono la fonte delle regole, autocontrollo."
    return ris


# ---------------------------------------------------------------- B. testi delle offerte
def prova_testi(off):
    righe = []
    for o in off:
        p, d = o["parametri"], o["dichiarato"]
        if not d["uva"]:
            continue
        x = nu.configura({k: v for k, v in p.items()}, uscite=False)
        r = {"offerta": o["offerta"], "anno": o["anno"], "W": p["W"], "I": p["I"], "kw_offerta": d["kw"], "kw_config": x["kw"],
             "h_offerta": "%s-%s" % (d["hmin"], d["hmax"]) if d["hmin"] else "", "h_config": "%d-%d" % tuple(x["h_scarico"])}
        if d["hmin"]:
            r["err_hmin_pct"] = round((x["h_scarico"][0] - d["hmin"]) / d["hmin"] * 100, 1)
            r["err_hmax_pct"] = round((x["h_scarico"][1] - d["hmax"]) / d["hmax"] * 100, 1)
        righe.append(r)
    scrivi_csv("B_testi_offerte.csv", righe)
    kw = [r for r in righe if r["kw_offerta"]]
    ris = {"voci_uva": len(righe), "con_potenza": len(kw),
           "potenza_uguale": "%d su %d (%d%%)" % (sum(1 for r in kw if abs(r["kw_offerta"] - r["kw_config"]) < 0.01), len(kw),
                                                  round(100.0 * sum(1 for r in kw if abs(r["kw_offerta"] - r["kw_config"]) < 0.01) / max(1, len(kw)))),
           "offerta_piu_potente": sum(1 for r in kw if r["kw_offerta"] > r["kw_config"] + 0.01),
           "offerta_meno_potente": sum(1 for r in kw if r["kw_offerta"] < r["kw_config"] - 0.01)}
    per_anno = {}
    for r in kw:
        a = per_anno.setdefault(r["anno"], [0, 0])
        a[1] += 1
        a[0] += abs(r["kw_offerta"] - r["kw_config"]) < 0.01
    ris["potenza_uguale_per_anno"] = {a: "%d su %d" % tuple(v) for a, v in sorted(per_anno.items())}
    per_w = {}
    for r in kw:
        a = per_w.setdefault(str(r["W"]), [0, 0])
        a[1] += 1
        a[0] += abs(r["kw_offerta"] - r["kw_config"]) < 0.01
    ris["potenza_uguale_per_larghezza"] = {a: "%d su %d" % tuple(v) for a, v in sorted(per_w.items())}
    diff = {}
    for r in kw:
        if abs(r["kw_offerta"] - r["kw_config"]) >= 0.01:
            k = "%dx%d: config %g, offerta %g" % (r["W"], r["I"], r["kw_config"], r["kw_offerta"])
            diff[k] = diff.get(k, 0) + 1
    ris["differenze_piu_frequenti"] = dict(sorted(diff.items(), key=lambda kv: -kv[1])[:12])
    h = [r for r in righe if "err_hmin_pct" in r]
    ris["con_altezza_di_scarico"] = len(h)
    ris["altezza_min_entro_5pct"] = "%d su %d" % (sum(1 for r in h if abs(r["err_hmin_pct"]) <= 5), len(h))
    ris["altezza_max_entro_5pct"] = "%d su %d" % (sum(1 for r in h if abs(r["err_hmax_pct"]) <= 5), len(h))
    if h:
        ris["altezza_errore_mediano_pct"] = {"min": statistics.median(r["err_hmin_pct"] for r in h), "max": statistics.median(r["err_hmax_pct"] for r in h)}
    return ris


# ---------------------------------------------------------------- C. prezzo per canale
def prova_prezzi(off):
    righe = []
    for o in off:
        if o["anno"] not in ("2024", "2025", "2026") or o["quantita"] != 1 or not o["prezzo"]:
            continue
        x = nu.configura(dict(o["parametri"]), uscite=False)
        righe.append({"offerta": o["offerta"], "anno": o["anno"], "canale": o["canale"], "cliente": o["cliente"], "W": o["parametri"]["W"],
                      "I": o["parametri"]["I"], "prezzo": o["prezzo"], "lordo": x["listino"]["totale"], "rapporto": o["prezzo"] / x["listino"]["totale"]})
    # 1. validazione incrociata: rapporto mediano del canale senza il cliente della riga
    for r in righe:
        altri = [s["rapporto"] for s in righe if s["canale"] == r["canale"] and s["cliente"] != r["cliente"]]
        if not altri:
            altri = [s["rapporto"] for s in righe if s["cliente"] != r["cliente"]]
        r["previsto_senza_cliente"] = round(r["lordo"] * statistics.median(altri), 0)
        r["err_senza_cliente"] = round((r["previsto_senza_cliente"] - r["prezzo"]) / r["prezzo"] * 100, 1)
        tutti = [s["rapporto"] for s in righe if s["canale"] == r["canale"]]
        r["err_stesse_offerte"] = round((r["lordo"] * statistics.median(tutti) - r["prezzo"]) / r["prezzo"] * 100, 1)
    # 2. tempo: rapporto dal 2024-2025, prova sul 2026
    prima = [r for r in righe if r["anno"] in ("2024", "2025")]
    dopo = [r for r in righe if r["anno"] == "2026"]
    for r in dopo:
        base = [s["rapporto"] for s in prima if s["canale"] == r["canale"]] or [s["rapporto"] for s in prima]
        r["err_2026_da_2024_25"] = round((r["lordo"] * statistics.median(base) - r["prezzo"]) / r["prezzo"] * 100, 1)
    scrivi_csv("C_prezzi.csv", righe)
    ris = {"voci": len(righe), "stesse_offerte_come_98": riassumi([r["err_stesse_offerte"] for r in righe]),
           "senza_il_cliente": riassumi([r["err_senza_cliente"] for r in righe]),
           "2026_con_rapporto_2024_2025": riassumi([r["err_2026_da_2024_25"] for r in dopo])}
    for c in sorted({r["canale"] for r in righe}):
        rr = [r for r in righe if r["canale"] == c]
        ris["senza_il_cliente_" + c] = riassumi([r["err_senza_cliente"] for r in rr])
        ris["rapporto_mediano_" + c] = round(statistics.median(r["rapporto"] for r in rr), 3)
    return ris


# ---------------------------------------------------------------- D. costo contro consuntivi
def prova_costi(off):
    per_off = {}
    for o in off:
        if o["prezzo"]:
            per_off.setdefault(o["offerta"], []).append(o)
    righe = []
    with open(COMMESSE, encoding="utf-8-sig") as f:
        for c in csv.DictReader(f, delimiter=";"):
            if int(c["anno"]) < 2021 or not c["descrizione"].upper().startswith("NU") or not c["id_offerta"]:
                continue
            try:
                vend, mat = float(c["venduto_eur"] or 0), float(c["costo_mov_eur"] or 0)
                rap, serv = float(c["costo_rap_eur"] or 0), float(c["costo_serv_eur"] or 0)
            except ValueError:
                continue
            if vend <= 0 or mat <= 0:
                continue
            cand = per_off.get(c["id_offerta"], [])
            if not cand:
                continue
            o = min(cand, key=lambda o: abs(o["prezzo"] - vend))
            if abs(o["prezzo"] - vend) / vend > 0.2:
                continue                    # la voce NU dell'offerta non corrisponde al venduto della commessa
            x = nu.configura(dict(o["parametri"]), uscite=False)
            p = o["parametri"]
            righe.append({"commessa": c["id_commessa"], "anno": c["anno"], "descrizione": c["descrizione"], "offerta": o["offerta"],
                          "W": p["W"], "I": p["I"], "venduto": vend, "prezzo_offerta": o["prezzo"], "materiali": mat, "rapportini": rap,
                          "servizi": serv, "acquisti_config": x["costo_acquisto"], "da_trovare": x["copertura"]["da_trovare"],
                          "ore_config": x["ore_stimate"], "lavoro_config": x["costo_lavoro"],
                          "rapporto_materiali": round(x["costo_acquisto"] / mat, 3),
                          "rapporto_mat_serv": round(x["costo_acquisto"] / (mat + serv), 3),
                          "err_lavoro_pct": round((x["costo_lavoro"] - rap) / rap * 100, 1) if rap > 0 else None})
    scrivi_csv("D_costi_commesse.csv", righe)
    ris = {"commesse_collegate": len(righe)}
    for w in (300, 500, 700):
        rr = [r for r in righe if r["W"] == w]
        if not rr:
            continue
        ris["NU%d" % w] = {"commesse": len(rr), "acquisti_su_materiali_mediana": round(statistics.median(r["rapporto_materiali"] for r in rr), 2),
                           "acquisti_su_materiali_piu_servizi": round(statistics.median(r["rapporto_mat_serv"] for r in rr), 2),
                           "entro_20pct_dei_materiali": "%d su %d" % (sum(1 for r in rr if abs(r["rapporto_materiali"] - 1) <= 0.2), len(rr)),
                           "righe_da_trovare_mediana": statistics.median(r["da_trovare"] for r in rr)}
    r5 = [r for r in righe if r["W"] == 500 and r["da_trovare"] == 0]
    if r5:
        ris["NU500_senza_righe_da_trovare"] = {"commesse": len(r5), "errore_acquisti_vs_materiali": riassumi([(r["rapporto_materiali"] - 1) * 100 for r in r5])}
    lav = [r["err_lavoro_pct"] for r in righe if r["err_lavoro_pct"] is not None]
    ris["ore_lavoro_contro_rapportini"] = riassumi(lav)
    return ris


# ---------------------------------------------------------------- E. distinte (non indipendente)
def prova_distinte():
    import prova_nu                      # prova della chat 98, rifatta con le regole di oggi
    return prova_nu.prova_distinte()


def main():
    off = offerte_nu()
    vecchio = nu98()
    ris = {"A_tavole": prova_tavole(vecchio), "B_testi_offerte": prova_testi(off), "C_prezzi": prova_prezzi(off), "D_costi": prova_costi(off),
           "E_distinte_non_indipendente": prova_distinte()}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "riepilogo.json"), "w", encoding="utf-8") as f:
        json.dump(ris, f, ensure_ascii=False, indent=1)
    print(json.dumps(ris, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
