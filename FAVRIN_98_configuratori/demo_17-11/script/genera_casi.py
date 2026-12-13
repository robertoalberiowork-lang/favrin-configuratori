# -*- coding: utf-8 -*-
"""Demo del 17/11/2026: tre casi veri 2025-2026 rifatti con il configuratore coclee (COC) com'e' oggi.

    py -3 -I -B script\\genera_casi.py        (dalla cartella demo_17-11)

Per ogni caso:
  configuratore\\  DXF, PNG dei fogli, distinta CSV, distinta leggibile, listino, prezzo per canale, testo d'offerta, risultato.json
  favrin\\         pagine del PDF dell'offerta vera (testo e foglio a mano) in PNG
Poi confronto.json con configuratore e offerta vera fianco a fianco.
Il configuratore non viene toccato: si chiama coc.configura() con i campi che una persona leggerebbe dall'offerta.
Scrive solo dentro demo_17-11. Legge _server_favrin e FAVRIN_98_configuratori in sola lettura.
"""
import csv
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.dirname(QUI)
VOL = os.path.dirname(DEMO)
ARCH = os.path.dirname(VOL)
SRV = os.path.join(ARCH, "_server_favrin", "W_Offerte")
sys.path.insert(0, VOL)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from favrin_config import coc  # noqa: E402

FONTE_TESTO = "FAVRIN_48_stimatore_prezzi\\uscite\\archivio_righe.csv (testo della voce, ultima revisione)"

CASI = [
    {
        "cartella": "caso1_086-25_elevatore_U",
        "titolo": "Elevatore a coclea U ø400 p300, 6 m, vinaccia esausta",
        "offerta": "086-25", "cliente": "Enoveneta", "canale": "intermediario", "data": "04/02/2025",
        "parametri": {"TIPO": "elevatore", "SEZIONE": "U400_300", "L": 6000, "INCL": 50, "KW": "auto", "COFANO": True,
                      "MAT": "AISI304", "SUPPORTI": "auto", "TRONCONI": "auto", "PROFILO": False, "COPERTURA": "lamiera",
                      "CARICO": "flangiato", "SCARICO": "basso", "SCIVOLO": "manuale", "CAVALLETTO": "si", "RUOTE": False,
                      "LAVAGGIO": False, "PORTE": 0, "SGRONDO": False, "QTA": 1, "PRODOTTO": "vinaccia esausta",
                      "OFFERTA": "086-25", "CLIENTE": "Enoveneta"},
        "come_offerta": {"KW": "7.5", "SUPPORTI": "1", "TRONCONI": "1"},
        "vero": {
            "prezzo": 13000, "kw": 7.5, "supporti_intermedi": 1, "tronconi": "non scritti (unico pezzo da 6 m)",
            "motoriduttore": "testo: assi ortogonali; foglio a mano: NMRV (vite senza fine)",
            "scivolo": "rotante L=1000 mm manuale, 750 euro sul foglio a mano",
            "carico": "testo: tramoggia per la vinaccia dal trasportatore; foglio a mano: ingresso flangiato",
            "inclinazione": "max. 50° (testo)",
            "prezzo_nota": "foglio a mano: elevatore 12.600 + scivolo rotante manuale (tipo NU) 750, totale cerchiato 13.000 (la somma fa 13.350); in offerta 13.000",
            "prezzo_senza_scivolo": 12600,
            "trasportatore_stessa_offerta": "foglio a mano: 6,0 m coclea V ø400 + 2 supporti + scarico assiale + motore 5,5 kW + griglia, 'List. Sc. 30%', 12.000",
        },
        "omogeneo": {"param": {"SCIVOLO": "nessuno"}, "prezzo_vero": 12600,
                     "nota": "senza scivolo da tutte e due le parti: configuratore senza scivolo contro i 12.600 del foglio a mano"},
        "fonti": {
            "testo": FONTE_TESTO + ", riga 086_25 elevatore; originale _server_favrin\\W_Offerte\\Offerte_2025\\086-25\\086-25.doc",
            "foglio_a_mano": "_server_favrin\\W_Offerte\\Offerte_2025\\086-25\\086-25.pdf, pagina 4",
            "richiesta": "stesso PDF, pagina 3 (mail Enoveneta del 03/02/2025)",
            "disegno": "_server_favrin\\W_Offerte\\Offerte_2025\\086-25\\086-25.dwg (sezioni a sinistra nel modello)",
        },
        "pdf": [("Offerte_2025\\086-25\\086-25.pdf", [1, 2, 3, 4])],
    },
    {
        "cartella": "caso2_016-26_trasportatore_canala_larga",
        "titolo": "Trasportatore a coclea ø400 in canala larga 2000x1000, 7,5 m, scarti di filtrazione",
        "offerta": "016-26", "cliente": "Greenmac", "canale": "intermediario", "data": "14/01/2026",
        "parametri": {"TIPO": "trasportatore", "SEZIONE": "V400G", "L": 7500, "INCL": 0, "KW": "auto", "COFANO": False,
                      "MAT": "AISI304", "SUPPORTI": "auto", "TRONCONI": "auto", "PROFILO": False, "COPERTURA": "nessuna",
                      "CARICO": "nessuno", "SCARICO": "assiale", "SCIVOLO": "nessuno", "CAVALLETTO": "si", "RUOTE": False,
                      "LAVAGGIO": False, "PORTE": 0, "SGRONDO": False, "QTA": 1, "PRODOTTO": "scarti di filtrazione",
                      "OFFERTA": "016-26", "CLIENTE": "Greenmac"},
        "come_offerta": {"KW": "5.5", "SUPPORTI": "1", "TRONCONI": "1"},
        "vero": {
            "prezzo": 14900, "kw": 5.5, "supporti_intermedi": 1, "tronconi": "non scritti",
            "motoriduttore": "assi ortogonali (testo)",
            "canala": "altezza max 1000, larghezza max 2000 (testo e schizzo)",
            "prezzo_nota": "foglio a mano: 7,5 m coclea V ø400 + 2 supporti + motore 5,5 kW + scarico assiale 13.500; extra lamiera del collo, sviluppo 3500 invece di 2500 (lamiera 304 e lavoro esterno) 1.450; in offerta 14.900 (la somma fa 14.950)",
            "prezzo_senza_extra": 13500,
            "portata": "schizzo: 180 q.li/h di fanghetto esausto da filtropressa, circa 300 kg/min",
        },
        "omogeneo": {"param": {}, "prezzo_vero": 13500,
                     "nota": "senza l'extra del collo, che il configuratore non conosce: configuratore contro i 13.500 della coclea sul foglio a mano"},
        "fonti": {
            "testo": FONTE_TESTO + ", riga 016_26; originale _server_favrin\\W_Offerte\\Offerte_2026\\016-26\\016-26.doc",
            "foglio_a_mano": "_server_favrin\\W_Offerte\\Offerte_2026\\016-26\\016-26.pdf, pagina 3",
            "schizzo": "stesso PDF, pagina 4",
            "offerta_pdf": "_server_favrin\\W_Offerte\\Offerte_2026\\016-26\\OFF-016-26.pdf",
            "disegno": "_server_favrin\\W_Offerte\\Offerte_2026\\016-26\\016-26.dwg",
        },
        "pdf": [("Offerte_2026\\016-26\\016-26.pdf", [1, 2, 3, 4]), ("Offerte_2026\\016-26\\OFF-016-26.pdf", [1])],
    },
    {
        "cartella": "caso3_002-25_K_trasportatore_26m",
        "titolo": "Trasportatore a coclea U ø400 p400, 26,8 m, 3 tronconi, vinaccia esausta (pos. K)",
        "offerta": "002-25 R2, pos. K", "cliente": "Barison Industry", "canale": "intermediario", "data": "06/03/2025",
        "parametri": {"TIPO": "trasportatore", "SEZIONE": "U400", "L": 26800, "INCL": 0, "KW": "auto", "COFANO": False,
                      "MAT": "AISI304", "SUPPORTI": "auto", "TRONCONI": "auto", "PROFILO": False, "COPERTURA": "grigliato",
                      "CARICO": "nessuno", "SCARICO": "assiale", "SCIVOLO": "nessuno", "CAVALLETTO": "si", "RUOTE": False,
                      "LAVAGGIO": False, "PORTE": 0, "SGRONDO": False, "QTA": 1, "PRODOTTO": "vinaccia esausta",
                      "OFFERTA": "002-25-R2-K", "CLIENTE": "Barison Industry"},
        "come_offerta": {"KW": "11", "SUPPORTI": "4", "TRONCONI": "3"},
        "vero": {
            "prezzo": 35400, "kw": 11.0, "supporti_intermedi": 4, "tronconi": 3,
            "motoriduttore": "assi ortogonali (testo)",
            "supporti_nota": "testo: N°04 supporti intermedi e supporto terminale; foglio a mano: 5 supp. coclea",
            "tronconi_nota": "testo: N°03 tronconi; foglio a mano: N°02 giunt. canala",
            "prezzo_nota": "foglio a mano: 27 m canala U ø400 p400, copertura grigliato, 2 giunzioni canala, 5 supporti, motore 11 kW, scarico assiale: 35.400",
            "appoggi": "piedi di sostegno regolabili (testo)",
        },
        "fonti": {
            "testo": FONTE_TESTO + ", riga 002_25 pos. K; originale _server_favrin\\W_Offerte\\Offerte_2025\\002-25\\R2\\002-25-R2.doc",
            "foglio_a_mano": "_server_favrin\\W_Offerte\\Offerte_2025\\002-25\\R2\\002-25-R2.pdf, pagina 4",
            "disegno": "_server_favrin\\W_Offerte\\Offerte_2025\\002-25\\R2\\002-25-R2_Barison.dwg (impianto del cliente)",
        },
        "pdf": [("Offerte_2025\\002-25\\R2\\002-25-R2.pdf", [1, 2, 3, 4, 5])],
    },
]


def scrivi_csv(p, righe, campi):
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campi, delimiter=";", extrasaction="ignore")
        w.writeheader()
        for r in righe:
            w.writerow({k: (str(v).replace(".", ",") if isinstance(v, float) else v) for k, v in r.items()})


def euro(v):
    return "{:,.0f}".format(v).replace(",", ".") if v is not None else ""


def distinta_md(p, r):
    cop = r["copertura"]
    out = ["# Distinta generata: %s" % r["titolo"], "",
           "Righe %d, con codice Onda %d, da trovare %d. Per stato: %s." % (
               cop["righe"], cop["con_codice"], cop["da_trovare"], ", ".join("%s %d" % kv for kv in cop["per_stato"].items())),
           "Costo d'acquisto dei pezzi con prezzo: %s euro. Ore stimate %s, costo lavoro %s euro." % (
               euro(r["costo_acquisto"]), r["ore_stimate"], euro(r["costo_lavoro"])), "",
           "| Pos | Gruppo | Codice Onda | Descrizione | Q.ta | Prezzo | Stato |", "|---|---|---|---|---|---|---|"]
    for x in r["distinta"]:
        pr = ("%.2f" % x["prezzo"]).replace(".", ",") if isinstance(x["prezzo"], (int, float)) else ""
        out.append("| %s | %s | %s | %s | %s | %s | %s |" % (x["pos"], x["gruppo"], x["codice"] or "", (x["descrizione"] or "").replace("|", "/"),
                                                         ("%g" % x["qta"]).replace(".", ",") if isinstance(x["qta"], (int, float)) else x["qta"], pr, x["stato"]))
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def pagine_pdf(rel, pagine, dest):
    import pymupdf
    fatti = []
    d = pymupdf.open(os.path.join(SRV, rel))
    nome = os.path.splitext(os.path.basename(rel))[0]
    for n in pagine:
        pix = d[n - 1].get_pixmap(dpi=110)
        q = os.path.join(dest, "%s_pag%d.png" % (nome, n))
        pix.save(q)
        fatti.append(os.path.relpath(q, DEMO))
    return fatti


def uno(caso):
    base = os.path.join(DEMO, caso["cartella"])
    cfg = os.path.join(base, "configuratore")
    fav = os.path.join(base, "favrin")
    os.makedirs(cfg, exist_ok=True)
    os.makedirs(fav, exist_ok=True)
    r = coc.configura(dict(caso["parametri"]), uscite=cfg)
    nome = os.path.splitext(os.path.basename(r["dxf"]))[0]
    with open(os.path.join(cfg, nome + "_testo_offerta.txt"), "w", encoding="utf-8") as f:
        f.write(r["testo_offerta"] + "\n")
    scrivi_csv(os.path.join(cfg, nome + "_listino_2026.csv"), r["listino"]["righe"], ["codice_listino", "voce", "qta", "um", "prezzo", "importo", "fonte"])
    canali = [{"canale": "listino lordo", "rapporto": 1.0, "prezzo": r["listino"]["totale"], "voci": "", "nota": "somma delle voci del foglio COC"},
              {"canale": "netto del foglio (-30%)", "rapporto": 0.7, "prezzo": r["listino"]["netto_foglio"], "voci": "", "nota": "sconto scritto in fondo al foglio COC"}] + r["listino"]["per_canale"]
    scrivi_csv(os.path.join(cfg, nome + "_prezzo_per_canale.csv"), canali, ["canale", "rapporto", "prezzo", "voci", "nota"])
    distinta_md(os.path.join(cfg, nome + "_distinta_leggibile.md"), r)
    leggero = {k: v for k, v in r.items() if k not in ("distinta",)}
    with open(os.path.join(cfg, nome + "_risultato.json"), "w", encoding="utf-8") as f:
        json.dump(leggero, f, ensure_ascii=False, indent=1, default=str)
    # secondo giro: kW, supporti e tronconi presi dall'offerta vera, solo i numeri
    p2 = dict(caso["parametri"], **caso["come_offerta"])
    r2 = coc.configura(p2, uscite=False)
    png_fav = []
    for rel, pg in caso["pdf"]:
        png_fav += pagine_pdf(rel, pg, fav)
    v = caso["vero"]
    om = caso.get("omogeneo")
    if om:
        r3 = coc.configura(dict(caso["parametri"], **om["param"]), uscite=False)
        om = dict(om, netto_foglio=r3["listino"]["netto_foglio"], listino_lordo=r3["listino"]["totale"],
                  errore_netto_pct=round((r3["listino"]["netto_foglio"] - om["prezzo_vero"]) / om["prezzo_vero"] * 100.0, 1))
    inter =next(c["prezzo"] for c in r["listino"]["per_canale"] if c["canale"] == caso["canale"])
    inter2 = next(c["prezzo"] for c in r2["listino"]["per_canale"] if c["canale"] == caso["canale"])

    def err(a, b):
        return round((a - b) / b * 100.0, 1)
    conf = {
        "caso": caso["cartella"], "titolo": caso["titolo"], "offerta": caso["offerta"], "cliente": caso["cliente"], "canale": caso["canale"],
        "data_offerta": caso["data"], "parametri_inseriti": caso["parametri"],
        "configuratore_auto": {"kw": r["kw"], "regola_kw": r["regola_kw"], "supporti": r["supporti"], "regola_supporti": r["regola_supporti"],
                               "tronconi": r["tronconi"], "voce_motore": r["voce_motore"], "listino_lordo": r["listino"]["totale"],
                               "netto_foglio": r["listino"]["netto_foglio"], "prezzo_canale": inter, "costo_acquisto": r["costo_acquisto"],
                               "ore": r["ore_stimate"], "costo_totale": r["costo_totale"], "copertura": r["copertura"], "avvisi": r["avvisi"],
                               "errore_netto_pct": err(r["listino"]["netto_foglio"], v["prezzo"]), "errore_canale_pct": err(inter, v["prezzo"])},
        "configuratore_con_kw_supporti_tronconi_dell_offerta": {"parametri": caso["come_offerta"], "listino_lordo": r2["listino"]["totale"],
                                                               "netto_foglio": r2["listino"]["netto_foglio"], "prezzo_canale": inter2,
                                                               "errore_netto_pct": err(r2["listino"]["netto_foglio"], v["prezzo"]),
                                                               "errore_canale_pct": err(inter2, v["prezzo"]), "avvisi": r2["avvisi"]},
        "confronto_omogeneo": om,
        "offerta_vera": v, "fonti": caso["fonti"],
        "file_configuratore": sorted(os.path.relpath(os.path.join(cfg, x), DEMO) for x in os.listdir(cfg)),
        "file_favrin": png_fav,
    }
    with open(os.path.join(base, "confronto.json"), "w", encoding="utf-8") as f:
        json.dump(conf, f, ensure_ascii=False, indent=1, default=str)
    print("==", caso["cartella"])
    print("   auto: kW %s (%s) | supporti %s | tronconi %s | lordo %s netto %s canale %s | errore netto %s%% canale %s%%" % (
        r["kw"], r["voce_motore"], r["supporti"], r["tronconi"], euro(r["listino"]["totale"]), euro(r["listino"]["netto_foglio"]), euro(inter),
        conf["configuratore_auto"]["errore_netto_pct"], conf["configuratore_auto"]["errore_canale_pct"]))
    print("   con i dati dell'offerta: lordo %s netto %s canale %s | errore netto %s%% canale %s%%" % (
        euro(r2["listino"]["totale"]), euro(r2["listino"]["netto_foglio"]), euro(inter2),
        conf["configuratore_con_kw_supporti_tronconi_dell_offerta"]["errore_netto_pct"], conf["configuratore_con_kw_supporti_tronconi_dell_offerta"]["errore_canale_pct"]))
    print("   vero: %s euro, %s kW, %s supporti, tronconi %s" % (euro(v["prezzo"]), v["kw"], v["supporti_intermedi"], v["tronconi"]))
    if om:
        print("   omogeneo: netto %s contro %s, errore %s%% (%s)" % (euro(om["netto_foglio"]), euro(om["prezzo_vero"]), om["errore_netto_pct"], om["nota"]))
    print("   copertura", r["copertura"])
    for a in r["avvisi"]:
        print("   avviso:", a)
    return conf


if __name__ == "__main__":
    tutti = [uno(c) for c in CASI]
    with open(os.path.join(DEMO, "confronto_tre_casi.json"), "w", encoding="utf-8") as f:
        json.dump(tutti, f, ensure_ascii=False, indent=1, default=str)
