# -*- coding: utf-8 -*-
"""Test automatici del configuratore NU (volume 101).

    py -3 -I -m unittest discover -s FAVRIN_101_configuratore_nu\\prove -p "test_*.py" -v

Controllano tre cose:
1. le regole: ogni riga ha fonte e stato ammesso, le formule si valutano;
2. il programma: ogni larghezza, interasse e opzione si configura senza errori, con quantita' e totali coerenti;
3. i casi noti: la commessa 7556, le tavole NU-MAC lette, il listino 2026.
"""
import itertools
import os
import sys
import unittest

QUI = os.path.dirname(os.path.abspath(__file__))
ARCH = os.path.dirname(os.path.dirname(QUI))
sys.path.insert(0, os.path.join(ARCH, "FAVRIN_98_configuratori"))

from favrin_config import listino, nu, regole  # noqa: E402

STATI = {"confermato", "dedotto", "da confermare", "da trovare", "stima"}
R = regole.leggi(nu.FILE_REGOLE)

# dati letti sulle tavole NU-MAC (dati\tavole_nu_mac.csv): (W, I) -> (kW, quadro A, corsa del cilindro)
TAVOLE = {(300, 2500): (1.1, 3, 220), (300, 3000): (1.1, 3, 311), (300, 3500): (1.1, 3, 311), (300, 4500): (1.5, 4, 690),
          (300, 6000): (2.2, 6, 690), (300, 7000): (2.2, 6, 690), (500, 3000): (1.1, 3, 311), (500, 3500): (1.1, 3, 311),
          (500, 4000): (1.5, 4, 311), (500, 4500): (1.5, 4, 690), (500, 5000): (1.5, 4, 690), (500, 6000): (2.2, 6, 690),
          (500, 7000): (2.2, 6, 690), (700, 4000): (1.5, 4, 311)}


class Regole(unittest.TestCase):
    def test_fogli(self):
        for f in ("Distinta", "Potenze", "Motori", "Cavalletti", "Tavole", "Schede", "Testo", "Ore", "Canali"):
            self.assertIn(f, R, f)
            self.assertTrue(R[f], f)

    def test_ogni_riga_ha_fonte_e_stato(self):
        for r in R["Distinta"]:
            self.assertTrue((r.get("fonte") or "").strip(), "senza fonte: %s %s" % (r.get("codice"), r.get("descrizione")))
            st = r.get("stato") or ""
            self.assertTrue(st in STATI or "{" in st, "stato non ammesso: %s" % st)
            if st == "stima":
                self.assertNotIn(r.get("prezzo"), (None, ""), "riga stima senza prezzo: %s" % r.get("descrizione"))
        for nome, campi in (("Motori", ("fonte", "fonte_quadro")), ("Cavalletti", ("fonte_cilindro", "fonte_pompa")),
                            ("Potenze", ("fonte",)), ("Schede", ("fonte",)), ("Testo", ("fonte",)), ("Tavole", ("fonte",)), ("Ore", ("nota",))):
            for r in R[nome]:
                for c in campi:
                    self.assertTrue((r.get(c) or "").strip(), "%s senza %s: %s" % (nome, c, r))

    def test_potenze_crescenti(self):
        for w in (300, 500, 700):
            righe = sorted((r for r in R["Potenze"] if int(r["W"]) == w), key=lambda r: float(r["I_max"]))
            kw = [float(r["kw"]) for r in righe]
            self.assertEqual(kw, sorted(kw), "potenze non crescenti per W=%d" % w)

    def test_cavalletti_ordinati(self):
        imax = [float(r["I_max"]) for r in R["Cavalletti"]]
        self.assertEqual(imax, sorted(imax))


class Programma(unittest.TestCase):
    def test_griglia_completa(self):
        """Tutte le larghezze, gli interassi da 2500 a 9000 e le opzioni principali: nessun errore, quantita' positive, totali giusti."""
        for W, I, tram, cav, quadro, sg, var in itertools.product(
                (300, 500, 700), range(2500, 9001, 500), ("standard", "maggiorata"), ("idraulico", "fisso_piedini"),
                ("onoff", "inverter"), (False, True), (False, True)):
            if (I % 1000) and (tram, cav, quadro, sg, var) != ("standard", "idraulico", "onoff", False, False):
                continue                    # per i mezzi metri basta la configurazione base
            x = nu.configura({"W": W, "I": I, "TRAM": tram, "CAV": cav, "QUADRO": quadro, "SGANCIO": sg, "VARIATORE": var}, uscite=False)
            ctx = "%dx%d %s %s %s sg=%s var=%s" % (W, I, tram, cav, quadro, sg, var)
            self.assertFalse([a for a in x["avvisi"] if a.startswith("regola")], ctx + " " + str(x["avvisi"]))
            self.assertTrue(x["distinta"], ctx)
            for r in x["distinta"]:
                self.assertGreater(r["qta"], 0, ctx + " " + r["descrizione"])
                self.assertIn(r["stato"], STATI, ctx + " " + r["descrizione"])
                self.assertNotIn("{", r["descrizione"] + (r["codice"] or "") + r["fonte"], ctx + " formula non sostituita: " + r["descrizione"])
                self.assertNotEqual(r["codice"], "None", ctx)
            imp = round(sum(r["importo"] or 0 for r in x["distinta"]), 2)
            self.assertAlmostEqual(imp, x["costo_acquisto"], places=1, msg=ctx)
            self.assertGreater(x["listino"]["totale"], 0, ctx)
            self.assertTrue(x["testo_offerta"].startswith("N°01 Nastro elevatore"), ctx)

    def test_una_riga_per_componente_unico(self):
        """Motore, riduttore, quadro, tappeto, cilindro: una sola riga per configurazione."""
        for W, I in itertools.product((300, 500, 700), (2500, 3500, 4500, 6000, 7500)):
            x = nu.configura({"W": W, "I": I}, uscite=False)
            des = [r["descrizione"] for r in x["distinta"]]
            for chiave in ("MOTORE ", "RID NMRV", "QUADRO ELETTRICO KLINGER", "TAPPETO PVC", ("CILINDRO", "CIL IDR")):
                self.assertEqual(sum(1 for d in des if d.startswith(chiave)), 1, "%dx%d %s" % (W, I, chiave))

    def test_variatore_e_inverter_nel_listino(self):
        x = nu.configura({"W": 500, "I": 4500, "VARIATORE": True, "QUADRO": "inverter"}, uscite=False)
        voci = " ".join(r["voce"].lower() for r in x["listino"]["righe"])
        self.assertIn("variatore meccanico", voci)
        self.assertIn("inverter", voci)


class CasiNoti(unittest.TestCase):
    def test_commessa_7556(self):
        """NU 500x4500 con sgancio (commessa 7556, da cui sono nate le regole): nessuna riga da trovare, acquisti vicini ai 2.884 della stampa."""
        x = nu.configura({"W": 500, "I": 4500, "SGANCIO": True}, uscite=False)
        self.assertEqual(x["copertura"]["da_trovare"], 0)
        self.assertTrue(2700 <= x["costo_acquisto"] <= 3300, x["costo_acquisto"])
        cod = {r["codice"] for r in x["distinta"]}
        for c in ("NU-0131-R3", "NU-0127-R4", "NU-0200-R3", "MC-T-0227", "NU-0052-R4", "ME-KB4A", "NU-0120-R2", "MC-I-0152"):
            self.assertIn(c, cod)

    def test_tavole_nu_mac(self):
        """Potenza, quadro e cilindro uguali a quelli scritti sulle tavole NU-MAC (autocontrollo delle regole del 101)."""
        for (W, I), (kw, amp, corsa) in TAVOLE.items():
            x = nu.configura({"W": W, "I": I}, uscite=False)
            self.assertAlmostEqual(x["kw"], kw, msg="%dx%d" % (W, I))
            quadro = [r for r in x["distinta"] if r["descrizione"].startswith("QUADRO ELETTRICO KLINGER")]
            self.assertIn("%d AMPERE" % amp, quadro[0]["descrizione"], "%dx%d" % (W, I))
            self.assertIn("CORSA %d" % corsa, x["cilindro"], "%dx%d" % (W, I))

    def test_tavola_della_taglia(self):
        self.assertEqual(nu.configura({"W": 500, "I": 7000}, uscite=False)["tavola_nu_mac"], "NU-MAC-0048")
        self.assertEqual(nu.configura({"W": 700, "I": 4000}, uscite=False)["tavola_nu_mac"], "NU-MAC-0051")
        self.assertIsNone(nu.configura({"W": 700, "I": 6000}, uscite=False)["tavola_nu_mac"])

    def test_listino_2026(self):
        """NU 500x4500 standard: 7.000 + tramoggia 570 + cavalletto idraulico 1.800 + quadro ON-OFF 400 = 9.770 (foglio NU del listino 2026)."""
        L = listino.nu()
        x = nu.configura({"W": 500, "I": 4500}, uscite=False)
        self.assertEqual(L["taglie"].get(4500, L["taglie"].get("4500"))[500 if 500 in L["taglie"].get(4500, L["taglie"].get("4500")) else "500"], 7000)
        self.assertEqual(x["listino"]["totale"], 9770)

    def test_tramoggia_maggiorata_500(self):
        x = nu.configura({"W": 500, "I": 4500, "TRAM": "maggiorata"}, uscite=False)
        self.assertIn("NU-0232", {r["codice"] for r in x["distinta"]})
        self.assertNotIn("NU-0132-R1", {r["codice"] for r in x["distinta"]})

    def test_moduli_di_fondo(self):
        self.assertEqual(nu.moduli(3500), ({3000: 0, 2000: 1, 1500: 1}, 0))
        self.assertEqual(nu.moduli(2500)[1], 500)          # interasse 3500: il buco della domanda D02

    # 13/12: proboscide e senza quadro (difetti visti nella demo del 16/11)
    def test_proboscide(self):
        x = nu.configura({"W": 500, "I": 5000, "PROBOSCIDE": True}, uscite=False)
        self.assertIn("Proboscide di scarico in PVC", x["testo_offerta"])
        self.assertTrue(any("PROBOSCIDE" in r["descrizione"] for r in x["distinta"]))
        self.assertNotIn("roboscide", nu.configura({"W": 500, "I": 5000}, uscite=False)["testo_offerta"])

    def test_senza_quadro(self):
        """Quasi macchina come 365-26: niente righe del quadro, niente voce quadro a listino (9.770 - 400), dichiarazione di incorporazione."""
        x = nu.configura({"W": 500, "I": 4500, "QUADRO": "nessuno"}, uscite=False)
        self.assertFalse([r for r in x["distinta"] if r["gruppo"] == "Quadro elettrico"])
        self.assertEqual(x["listino"]["totale"], 9370)
        self.assertIn("Dichiarazione di incorporazione per quasi macchina (senza impianto elettrico)", x["testo_offerta"])
        self.assertNotIn("Documentazione C.E.", x["testo_offerta"])
        self.assertNotIn("Quadro elettrico", x["testo_offerta"])


if __name__ == "__main__":
    unittest.main()
