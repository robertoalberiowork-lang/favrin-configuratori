# -*- coding: utf-8 -*-
"""Prove automatiche del configuratore vasche (FAVRIN_99).

    py -3 -I test_vs.py            (oppure PROVE_AUTOMATICHE.bat nella cartella FAVRIN_99_vasche)

Cosa controllano:
  1. interfaccia comune con la chat 98: SIGLA, NOME, parametri(), configura() e le chiavi del risultato;
  2. conti che tornano: costo = acquisti + carpenteria + lavoro, ore della bicoclea col loro fattore (l'errore del 15/11),
     listino 2026 per VSA e VSB, sovrapprezzo fuori griglia solo fuori griglia;
  3. buon senso: il costo cresce con lunghezza e larghezza, la bicoclea costa piu' della monococlea;
  4. regole tracciate: ogni riga dei fogli ha fonte e stato ammesso, ogni 'da confermare' rimanda a una domanda,
     nessuna regola che si rompe sulle misure ammesse, regole ricavate solo dalle stampe fino al 2024;
  5. prezzo da offerte simili: mai offerte successive a quella che si prezza;
  6. prova a ritroso: rifatta dopo l'ultima modifica di regole o programma, e sopra le soglie minime.
Nessuna prova scrive nel foglio regole; DXF e PNG vanno in una cartella temporanea.
"""
import os
import re
import shutil
import sys
import tempfile
import unittest

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
sys.path.insert(0, BASE)
from vs_config import vs  # noqa: E402

DATI = os.path.join(BASE, "dati")
CHIAVI_98 = {"famiglia", "codice_macchina", "titolo", "parametri", "distinta", "costo_acquisto", "ore_stimate", "costo_lavoro",
             "costo_totale", "prezzo", "dxf", "png", "testo_offerta", "avvisi"}
STATI = ("confermato", "dedotto", "da confermare", "corretto a mano")


def conf(**k):
    p = {"serie": "VSS", "sezione": "libera", "L": 6000, "W": 2800, "H_opp": 2400, "H_sc": 1600, "_disegno": False, "_senza_ancore": True}
    p.update(k)
    return vs.configura(p)


class Interfaccia(unittest.TestCase):
    def test_sigla_e_campi(self):
        self.assertEqual(vs.SIGLA, "VS")
        self.assertTrue(vs.NOME)
        campi = vs.parametri()
        nomi = [c["nome"] for c in campi]
        self.assertEqual(len(nomi), len(set(nomi)), "campi doppi")
        for c in campi:
            for k in ("nome", "etichetta", "tipo", "predefinito", "gruppo"):
                self.assertIn(k, c)
            if c["tipo"] == "scelta":
                self.assertIn(c["predefinito"], c["ammessi"], c["nome"])

    def test_risultato_e_disegno(self):
        d = tempfile.mkdtemp()
        try:
            r = vs.configura({"L": 6000, "W": 2800, "H_opp": 2400, "H_sc": 1600, "_senza_ancore": True, "offerta": "test"}, uscite=d)
            self.assertTrue(CHIAVI_98 <= set(r), CHIAVI_98 - set(r))
            self.assertTrue(r["dxf"] and os.path.exists(r["dxf"]) and r["dxf"].startswith(d))
            self.assertTrue(r["png"] and os.path.exists(r["png"]))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_pacchetto(self):
        import vs_config
        for k in ("SIGLA", "NOME", "parametri", "configura"):
            self.assertTrue(hasattr(vs_config, k), k)


class Conti(unittest.TestCase):
    def test_somma_costo(self):
        for n in (1, 2):
            r = conf(n_coclee=n, n_motori=n)
            self.assertAlmostEqual(r["costo_totale"], r["costo_acquisto"] + r["costo_carpenteria"] + r["costo_lavoro"], delta=0.05)
            self.assertAlmostEqual(r["costo_acquisto"], sum(x["importo"] for x in r["distinta"]), delta=0.05)

    def test_ore_bicoclea(self):
        # le ore si contano sui kg della monococlea, poi una volta il fattore bicoclea (non sui kg gia' moltiplicati)
        _r, _c, lav, _g = vs._regole()
        r = conf(n_coclee=2, n_motori=2)
        c = r["carpenteria"]
        attese = (float(lav["ore_kg_officina"]) * (c["kg_totale"] - c["kg_bicoclea"]) + float(lav.get("ore_fisse_officina") or 0)) * \
            float(lav["fattore_bicoclea_ore"])
        self.assertAlmostEqual(r["ore_dettaglio"]["officina"], attese, delta=0.2)
        m = conf(n_coclee=1)
        self.assertLess(r["ore_dettaglio"]["officina"] / m["ore_dettaglio"]["officina"], 1.6, "ore bicoclea fuori misura")

    def test_listino_vsa_vsb(self):
        lis = vs._listino_vs()
        for serie in ("VSA", "VSB"):
            t = serie[-1]
            for L, riga in lis["base"][t].items():
                r = vs.configura({"serie": serie, "L": L, "protezione": "nessuna", "quadro": False, "_disegno": False, "_senza_ancore": True})
                self.assertTrue(r["prezzo"]["metodo"].startswith("listino 2026 lordo"), r["prezzo"]["metodo"])
                self.assertAlmostEqual(r["prezzo"]["valore"], riga["prezzo"], delta=0.01)

    def test_griglia(self):
        g = vs._regole()[3]
        self.assertTrue(g, "foglio Griglia VSS vuoto")
        s = g[0]
        r = conf(sezione=str(s["sezione"]))
        self.assertTrue(r["griglia"]["in_griglia"])
        self.assertIsNone(r["griglia"]["sovrapprezzo"])
        r2 = conf(W=int(s["W"]) + 37)
        self.assertFalse(r2["griglia"]["in_griglia"])
        self.assertGreater(r2["griglia"]["sovrapprezzo"], 0)

    def test_testo_offerta(self):
        r = conf(L=7000, W=3000)
        t = r["testo_offerta"]
        self.assertIn("7000", t)
        self.assertIn("3000", t)
        self.assertNotIn("—", t)


class BuonSenso(unittest.TestCase):
    def test_cresce_con_le_misure(self):
        # costo di fabbricazione: senza il disegno, che in griglia vale 4 ore invece di 18 (salto voluto)
        tar = float(vs._regole()[2].get("tariffa_disegno", 50))

        def fab(r):
            return r["costo_totale"] - r["ore_dettaglio"]["disegno"] * tar
        for n in (1, 2):
            costi = [fab(conf(L=L, n_coclee=n, n_motori=n)) for L in range(4000, 12001, 1000)]
            self.assertEqual(costi, sorted(costi), "costo non cresce con L (coclee %d): %s" % (n, costi))
            costi = [fab(conf(W=W, n_coclee=n, n_motori=n)) for W in range(2200, 3801, 200)]
            self.assertEqual(costi, sorted(costi), "costo non cresce con W (coclee %d): %s" % (n, costi))

    def test_bicoclea_costa_di_piu(self):
        for L in (5000, 7000, 9000):
            self.assertGreater(conf(L=L, n_coclee=2, n_motori=2)["costo_totale"], conf(L=L)["costo_totale"])

    def test_nessuna_regola_rotta(self):
        rotte = set()
        for L in (3000, 6000, 10000, 14000):
            for n in (1, 2):
                for kw in (2.2, 3.0, 4.0, 5.5, 7.5, 11.0):
                    for ch in ("idraulico_pompa", "idraulico_centralina", "manuale", "nessuno"):
                        r = conf(L=L, n_coclee=n, n_motori=n, kw=kw, chiusino=ch, antiponte=(L > 6000), sponda_idr=(n == 2), quadro=True,
                                 griglia=True)
                        for x in r["distinta"]:
                            if x["qta"] is None:
                                rotte.add(x["codice"])
        self.assertFalse(rotte, "regole che danno errore: %s" % sorted(rotte))


class Regole(unittest.TestCase):
    def setUp(self):
        self.regole, self.carp, self.lav, _g = vs._regole()

    def test_fonte_e_stato(self):
        import openpyxl
        wb = openpyxl.load_workbook(vs.REGOLE, data_only=True)
        for nome in ("Regole", "Carpenteria", "Lavoro"):
            ws = wb[nome]
            h = [c.value for c in ws[1]]
            for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
                d = dict(zip(h, row))
                chiave = d.get("codice") or d.get("nome")
                if not chiave:
                    continue
                self.assertTrue(str(d.get("fonte") or "").strip(), "%s riga %d (%s): fonte vuota" % (nome, i, chiave))
                st = str(d.get("stato") or "")
                self.assertTrue(st.startswith(STATI), "%s riga %d (%s): stato '%s'" % (nome, i, chiave, st))
                if nome == "Regole" and st.startswith("da confermare"):
                    self.assertRegex(st, r"\(D\d", "%s riga %d (%s): 'da confermare' senza domanda" % (nome, i, chiave))
                if nome == "Regole" and not st.startswith("corretto a mano"):
                    self.assertTrue(str(d.get("verifica") or "").strip(), "%s riga %d (%s): manca la verifica (06_chiudi_regole.py)" % (nome, i, chiave))

    def test_solo_stampe_fino_al_2024(self):
        for r in self.regole:
            fonte = str(r.get("fonte") or "")
            self.assertNotRegex(fonte, r"20(25|26)", "regola %s: fonte con anni di prova: %s" % (r.get("codice"), fonte))
        import openpyxl
        wb = openpyxl.load_workbook(vs.REGOLE, data_only=True)
        for foglio, nome in (("Lavoro", "ore_kg_officina"), ("Lavoro", "fattore_bicoclea_ore"), ("Carpenteria", "fattore_bicoclea_kg")):
            for row in wb[foglio].iter_rows(min_row=2, values_only=True):
                if row[0] == nome:
                    self.assertIn("2022-2024", str(row[3]), "%s: taratura non sul 2022-2024" % nome)


class OfferteSimili(unittest.TestCase):
    def test_mai_offerte_successive(self):
        p = vs.parametri_da_testo({"L": 7000, "W": 3000, "H_opp": 2450, "H_sc": 1700, "n_coclee": 1})
        p["_prima_di"] = (2024, 300)
        r = vs.configura(p)
        anc = r["prezzo_stimato"].get("ancore") or []
        self.assertTrue(anc, "nessuna offerta simile trovata")
        for a in anc:
            num = int(re.sub(r"\D", "", a["offerta"].split("_")[0]) or 0)
            self.assertLess((a["anno"], num), (2024, 300), a["offerta"])
            self.assertGreaterEqual(a["anno"], 2022)

    # 13/12: difetti visti nelle demo del 16/11
    def test_grafia_del_cliente(self):
        prezzi = {conf(L=7000, W=3000, H_opp=2400, H_sc=1600, cliente=c, _senza_ancore=False)["prezzo"]["valore"] for c in ("Tecno Pi", "TECNOPI S.R.L.", "Tecnopi srl")}
        self.assertEqual(len(prezzi), 1, prezzi)

    def test_offerta_scritta_non_entra(self):
        r = conf(L=7000, W=3000, H_opp=2400, H_sc=1600, offerta="081_26", _senza_ancore=False)
        for a in r["prezzo_stimato"].get("ancore") or []:
            num = int(re.sub(r"\D", "", a["offerta"].split("_")[0]) or 0)
            self.assertLess((a["anno"], num), (2026, 81), a["offerta"])

    def test_vsb_non_a_listino_lordo(self):
        r = vs.configura({"serie": "VSB", "L": 4000, "_disegno": False})
        self.assertLess(r["prezzo"]["valore"], r["listino"]["totale"])

    def test_menu_sezione_solo_sezioni(self):
        amm = [c for c in vs.parametri() if c["nome"] == "sezione"][0]["ammessi"]
        for s in amm[1:]:
            self.assertRegex(str(s), r"^(VSA|VSB|S\d\d) ", s)

    def test_tensione_380(self):
        self.assertNotIn("400 V", conf(L=7000, antiponte=True)["testo_offerta"])


class ProvaARitroso(unittest.TestCase):
    def test_rifatta_e_sopra_soglia(self):
        rie = os.path.join(DATI, "prova_riepilogo.txt")
        self.assertTrue(os.path.exists(rie), "manca la prova a ritroso: lanciare 03_prova.py")
        t_prova = os.path.getmtime(rie)
        for f_ in (vs.REGOLE, os.path.join(BASE, "vs_config", "vs.py"), os.path.join(BASE, "vs_config", "comune.py")):
            self.assertGreater(t_prova, os.path.getmtime(f_) - 1, "prova a ritroso piu' vecchia di %s: rilanciare 03_prova.py" % os.path.basename(f_))
        with open(rie, encoding="utf-8") as fh:
            testo = fh.read()
        m = re.search(r"prova 2025-2026: \d+ vasche \| costo: mediano [+-][\d.]+%, assoluto mediano ([\d.]+)%", testo)
        self.assertTrue(m, "riga del costo 2025-2026 non trovata")
        self.assertLessEqual(float(m.group(1)), 12.0, "costo 2025-2026 oltre il 12% di errore mediano")
        m = re.search(r"prova 2025-2026: \d+ stampe \| codici ritrovati (\d+)%", testo)
        self.assertTrue(m and int(m.group(1)) >= 75, "distinta 2025-2026: meno del 75% dei codici ritrovati")
        m = re.search(r"una vasca, senza voci fuori regole: \d+ \| .*?offerte simili: ass. mediano ([\d.]+)%", testo)
        self.assertTrue(m and float(m.group(1)) <= 12.0, "prezzo da offerte simili oltre il 12%")


if __name__ == "__main__":
    unittest.main(verbosity=1)
