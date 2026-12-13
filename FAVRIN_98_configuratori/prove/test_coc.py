# -*- coding: utf-8 -*-
"""Test automatici del modulo COC (coclee). Si lanciano dopo ogni cambio di regole o di codice:

    py -3 -I prove\\test_coc.py

Controllano: parametri, prezzo rifatto a mano dal listino, regole di supporti, tronconi e potenza,
codici confermati presenti in anagrafica, DXF leggibile, indipendenza dal modulo NU, e che le prove a ritroso
non peggiorino (soglie sotto i valori del 15/11/2026).
"""
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest

QUI = os.path.dirname(os.path.abspath(__file__))
VOL = os.path.dirname(QUI)
sys.path.insert(0, VOL)

from favrin_config import anagrafica, coc, listino, regole  # noqa: E402

BASE = {"TIPO": "elevatore", "SEZIONE": "U400", "L": 7000, "KW": "7.5", "SUPPORTI": "1", "TRONCONI": "1", "COPERTURA": "lamiera",
        "CARICO": "tramoggia", "SCARICO": "basso", "CAVALLETTO": "si", "COFANO": False, "PRODOTTO": "vinaccia esausta"}


def conf(**k):
    return coc.configura(dict(BASE, **k), uscite=False)


class Parametri(unittest.TestCase):
    def test_campi(self):
        nomi = [c["nome"] for c in coc.parametri()]
        self.assertEqual(len(nomi), len(set(nomi)))
        for c in coc.parametri():
            self.assertIn(c["tipo"], ("intero", "decimale", "scelta", "si_no", "testo"))
            if c["tipo"] == "scelta":
                ok = [a[0] if isinstance(a, (list, tuple)) else a for a in c["ammessi"]]
                self.assertIn(c["predefinito"], ok, c["nome"])

    def test_predefiniti_senza_avvisi_di_errore(self):
        x = coc.configura({}, uscite=False)
        self.assertFalse([a for a in x["avvisi"] if "non valido" in a or "non ammesso" in a])
        for k in ("distinta", "costo_acquisto", "listino", "testo_offerta", "kw", "supporti", "tronconi", "regola_kw", "regola_supporti"):
            self.assertIn(k, x)
        self.assertGreater(x["costo_acquisto"], 0)
        self.assertTrue(x["testo_offerta"])


class Prezzo(unittest.TestCase):
    def test_rifatto_a_mano_dal_listino(self):
        """U400 elevatore 7 m: canala CA9 e copertura CO1 al metro, motore M10 (7,5 kW 90 g/min), un supporto G3,
        scarico T2, tramoggia TR1, cavalletto CV4 (elevatore fino a 7 m)."""
        lis = listino.coc()
        atteso = 7 * lis["CA9"]["prezzo"] + 7 * lis["CO1"]["prezzo"] + lis["M10"]["prezzo"] + lis["G3"]["prezzo"] + \
            lis["T2"]["prezzo"] + lis["TR1"]["prezzo"] + lis["CV4"]["prezzo"]
        x = conf()
        self.assertAlmostEqual(x["listino"]["totale"], atteso, places=2)
        self.assertAlmostEqual(x["listino"]["netto_foglio"], round(atteso * 0.7, 2), places=2)

    def test_quantita(self):
        self.assertAlmostEqual(conf(QTA=3)["listino"]["totale"], 3 * conf()["listino"]["totale"], places=2)

    def test_tronconi_e_flange(self):
        lis = listino.coc()
        uno = conf(L=9500, TRONCONI="auto")
        due = conf(L=9600, TRONCONI="auto")
        self.assertEqual((uno["tronconi"], due["tronconi"]), (1, 2))
        voci = [r["codice_listino"] for r in due["listino"]["righe"]]
        self.assertIn("F1", voci)
        self.assertNotIn("F1", [r["codice_listino"] for r in uno["listino"]["righe"]])
        self.assertTrue(lis["F1"]["prezzo"] > 0)


class Regole(unittest.TestCase):
    R = regole.leggi(coc.FILE_REGOLE)

    def _sup(self, canala, D, L):
        r = next(r for r in self.R["Supporti"] if str(r["canala"]) == canala and str(r["D"]) == str(D))
        return max(0, math.ceil((L - float(r["primo_dopo"])) / float(r["ogni"])))

    def test_supporti_dal_foglio(self):
        for L in (3000, 4000, 7000, 12500, 20000):
            self.assertEqual(conf(L=L, SUPPORTI="auto")["supporti"], self._sup("U", 400, L), L)
        self.assertEqual(conf(L=3000, SUPPORTI="auto")["supporti"], 0)

    def test_potenza_cresce_con_la_lunghezza(self):
        gruppi = {}
        for r in self.R["Potenze"]:
            gruppi.setdefault((r["tipo"], r["canala"], r["D"], r["prodotto"]), []).append((float(r["L_max"]), float(r["kw"])))
        self.assertTrue(gruppi)
        for k, v in gruppi.items():
            kw = [x[1] for x in sorted(v)]
            self.assertEqual(kw, sorted(kw), k)

    def test_potenza_raspi_non_sopra_vinaccia(self):
        for L in (5000, 7000, 9000):
            r = conf(L=L, KW="auto", PRODOTTO="raspi")["kw"]
            v = conf(L=L, KW="auto", PRODOTTO="vinaccia esausta")["kw"]
            self.assertLessEqual(r, v, L)

    def test_potenza_auto_dice_la_regola(self):
        x = conf(KW="auto")
        self.assertIn("foglio Potenze", x["regola_kw"])
        self.assertIn(x["kw"], [1.1, 1.5, 2.2, 3.0, 4.0, 5.5, 7.5, 9.2, 11.0, 15.0, 18.5, 22.0, 30.0])

    def test_tutte_le_sezioni(self):
        for chiave, _e in coc.SEZIONI:
            for tipo in ("elevatore", "trasportatore"):
                x = conf(SEZIONE=chiave, TIPO=tipo, KW="auto", SUPPORTI="auto", TRONCONI="auto", L=11000)
                self.assertGreater(x["listino"]["totale"], 0, chiave)
                self.assertGreater(len(x["distinta"]), 5, chiave)


class Distinta(unittest.TestCase):
    def test_codici_confermati_esistono(self):
        for k in ({}, {"SEZIONE": "U300"}, {"SEZIONE": "B400"}, {"SEZIONE": "U500", "L": 14000, "SUPPORTI": "auto"}):
            for r in conf(**k)["distinta"]:
                if r["stato"] == "confermato" and r["codice"]:
                    self.assertTrue(anagrafica.esiste(r["codice"]), "%s %s" % (k, r["codice"]))

    def test_ogni_riga_ha_fonte_e_stato(self):
        for r in conf()["distinta"]:
            self.assertTrue(r["fonte"], r)
            self.assertIn(r["stato"], ("confermato", "dedotto", "da confermare", "da trovare", "stima"), r)


class Uscite(unittest.TestCase):
    def test_dxf_png_csv(self):
        import ezdxf
        with tempfile.TemporaryDirectory() as d:
            x = coc.configura(dict(BASE, OFFERTA="TEST"), uscite=d)
            doc = ezdxf.readfile(x["dxf"])
            self.assertEqual(len(doc.audit().errors), 0)
            self.assertTrue(all(os.path.getsize(p) > 1000 for p in x["png_fogli"]))
            self.assertTrue(os.path.exists(x["csv"]))

    def test_non_dipende_dal_modulo_nu(self):
        cod = "import sys; sys.path.insert(0, r'%s'); import favrin_config.coc; print('favrin_config.nu' in sys.modules)" % VOL
        out = subprocess.run([sys.executable, "-I", "-c", cod], capture_output=True, text=True, timeout=120)
        self.assertEqual(out.stdout.strip(), "False", out.stderr)


class Guardia(unittest.TestCase):
    """Le prove a ritroso non devono peggiorare: soglie poco sotto i risultati del 15/11/2026."""

    def test_prova_prezzi(self):
        f = os.path.join(QUI, "risultati", "prova_coc_riepilogo.json")
        if not os.path.exists(f):
            self.skipTest("lanciare prima prove\\prova_coc.py")
        with open(f, encoding="utf-8") as h:
            p = json.load(h)["prezzi"]
        self.assertLessEqual(p["netto_A"]["mediana_errore_assoluto_pct"], 11.0)
        self.assertGreaterEqual(p["netto_A"]["entro_25pct"], 82)
        self.assertLessEqual(p["netto_B"]["mediana_errore_assoluto_pct"], 13.0)

    def test_prova_potenza_supporti(self):
        f = os.path.join(VOL, "_sorgente", "potenze_supporti.json")
        if not os.path.exists(f):
            self.skipTest("lanciare prima _sorgente\\06_potenze_supporti.py")
        with open(f, encoding="utf-8") as h:
            p = json.load(h)["prova"]
        self.assertGreaterEqual(p["kw_con_prodotto"]["entro_un_gradino_pct"], 84)
        self.assertGreaterEqual(p["supporti_regola"]["uguali_pct"], 78)
        self.assertGreaterEqual(p["tronconi_regola"]["uguali_pct"], 88)


if __name__ == "__main__":
    unittest.main(verbosity=2)
