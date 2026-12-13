# -*- coding: utf-8 -*-
"""Demo del 17/11/2026: lancia il configuratore NU (com'e', senza modifiche) sui tre casi veri e salva tutto l'output.

    py -3 -I FAVRIN_101_configuratore_nu\\demo_17-11\\_sorgente\\lancia_casi.py

Uscite in demo_17-11\\caso_N\\ : DXF, PNG dei fogli, distinta CSV, testo, listino e prezzo per canale (JSON e TXT).
"""
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.dirname(QUI)
ARCH = os.path.dirname(os.path.dirname(DEMO))
sys.path.insert(0, os.path.join(ARCH, "FAVRIN_98_configuratori"))
from favrin_config import carica  # noqa: E402

# parametri presi dal testo delle offerte vere (fonte nel campo "fonte")
CASI = [
    ("caso_1_standard_265-25", "_server_favrin\\W_Offerte\\Offerte_2025\\265-25\\265-25.doc",
     {"W": 500, "I": 4500, "KW": "auto", "QUADRO": "onoff", "TRAM": "standard", "SCIVOLO": "nessuno", "CAV": "idraulico",
      "SGANCIO": False, "VARIATORE": False, "FONDO": False, "PROBOSCIDE": False, "TENSIONE": False, "RULL": False,
      "PRODOTTO": "uva intera", "OFFERTA": "265-25", "CLIENTE": "Primec"}),
    ("caso_2_opzioni_374-26", "_server_favrin\\W_Offerte\\Offerte_2026\\374-26\\374-26.doc",
     {"W": 500, "I": 5000, "KW": "auto", "QUADRO": "onoff", "TRAM": "maggiorata", "SCIVOLO": "nessuno", "CAV": "idraulico",
      "SGANCIO": False, "VARIATORE": True, "FONDO": False, "PROBOSCIDE": True, "TENSIONE": False, "RULL": False,
      "PRODOTTO": "uva intera", "OFFERTA": "374-26", "CLIENTE": "Tecno.pi"}),
    ("caso_3_lungo_354-24", "_server_favrin\\W_Offerte\\Offerte_2024\\354-24\\354-24.doc (conferma d'ordine del 21/07/2025)",
     {"W": 500, "I": 7000, "KW": "auto", "QUADRO": "onoff", "TRAM": "standard", "SCIVOLO": "nessuno", "CAV": "idraulico",
      "SGANCIO": False, "VARIATORE": False, "FONDO": False, "PROBOSCIDE": False, "TENSIONE": False, "RULL": False,
      "PRODOTTO": "uva intera", "OFFERTA": "354-24", "CLIENTE": "Enolazio"}),
]


def euro(v):
    return "" if v is None else "{:,.2f}".format(v).replace(",", "X").replace(".", ",").replace("X", ".")


def main():
    m = carica("NU")
    sintesi = []
    for nome, fonte, par in CASI:
        cart = os.path.join(DEMO, nome)
        os.makedirs(cart, exist_ok=True)
        r = m.configura(par, uscite=cart)
        lis = r["listino"]
        with open(os.path.join(cart, "testo_offerta_generato.txt"), "w", encoding="utf-8") as f:
            f.write(r["testo_offerta"] or "")
        with open(os.path.join(cart, "risultato.json"), "w", encoding="utf-8") as f:
            json.dump({k: v for k, v in r.items() if k != "distinta"}, f, ensure_ascii=False, indent=1, default=str)
        rig = ["CONFIGURATORE NU, caso %s" % nome, "Parametri dall'offerta: %s" % fonte, ""]
        rig += ["Parametri: " + json.dumps(par, ensure_ascii=False), ""]
        rig += ["LISTINO 2026 (foglio NU)"]
        for x in lis["righe"]:
            rig.append("  %-60s %10s   %s" % (x["voce"][:60], euro(x["importo"]), x["fonte"]))
        rig.append("  %-60s %10s" % ("Totale listino", euro(lis["totale"])))
        if lis.get("netto_foglio"):
            rig.append("  %-60s %10s" % ("Netto col %g%% scritto in fondo al foglio" % lis["sconto_foglio_pct"], euro(lis["netto_foglio"])))
        rig += ["", "PREZZO PER CANALE (rapporto mediano offerta/listino delle offerte passate)"]
        for c in lis.get("per_canale") or []:
            rig.append("  %-20s x %.3f = %10s   %s %s" % (c["canale"], c["rapporto"], euro(c["prezzo"]), c.get("voci") or "", c.get("nota") or ""))
        rig += ["", "COSTO", "  acquisti (anagrafica Onda): %s" % euro(r["costo_acquisto"]),
                "  ore stimate: %s x %s = %s" % (r["ore_stimate"], r["tariffa_oraria"], euro(r["costo_lavoro"])),
                "  totale: %s" % euro(r["costo_totale"]), "",
                "TECNICO", "  potenza: %s kW" % r["kw"], "  altezza di scarico: %s - %s mm" % tuple(r["h_scarico"]),
                "  tavola NU-MAC: %s" % r.get("tavola_nu_mac"), "  vista SolidWorks usata: %s" % r.get("vista_solidworks"),
                "  moduli fondo: %s" % r.get("moduli_fondo"), "  cilindro: %s" % r.get("cilindro"), "  pompa: %s" % r.get("pompa"),
                "", "COPERTURA DISTINTA: %s" % r["copertura"], "", "AVVISI DEL PROGRAMMA"]
        rig += ["  - " + a for a in r["avvisi"]]
        with open(os.path.join(cart, "riepilogo.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(rig) + "\n")
        sintesi.append({"caso": nome, "kw": r["kw"], "h": r["h_scarico"], "tavola": r.get("tavola_nu_mac"), "listino": lis["totale"],
                        "per_canale": [(c["canale"], c["rapporto"], c["prezzo"]) for c in lis.get("per_canale") or []],
                        "acquisti": r["costo_acquisto"], "ore": r["ore_stimate"], "costo_lavoro": r["costo_lavoro"],
                        "copertura": r["copertura"], "file": sorted(os.listdir(cart))})
        print(nome, "ok")
    with open(os.path.join(DEMO, "_sorgente", "sintesi.json"), "w", encoding="utf-8") as f:
        json.dump(sintesi, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(sintesi, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
