"""Test dello script della skill citabilita."""
import json
import subprocess
import sys
import unittest

from aiuti import SKILLS, TESTI, carica, testo

SCRIPT = SKILLS / "citabilita" / "scripts" / "citabilita.py"
citabilita = carica("citabilita", SCRIPT)
KEYWORD = "manutenzione bicicletta"


class ArticoloCitabileTest(unittest.TestCase):
    def test_nessun_problema(self):
        rapporto = citabilita.analizza(testo("articolo-citabile.md"), KEYWORD)
        self.assertEqual(rapporto["problemi"], [], rapporto["problemi"])
        self.assertEqual(rapporto["punteggio"], 100)


class ArticoloNonCitabileTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rapporto = citabilita.analizza(testo("articolo-non-citabile.md"), KEYWORD)
        cls.codici = set(cls.rapporto["conteggi"])

    def test_trova_i_problemi_attesi(self):
        attesi = {"GENERICO", "PREAMBOLO", "SALTO", "SENZA_ARGOMENTO", "ANAFORA",
                  "RIMANDO", "CIFRE", "VUOTA", "MISURA"}
        self.assertTrue(attesi <= self.codici, f"mancano: {sorted(attesi - self.codici)}")

    def test_punteggio_basso(self):
        self.assertLess(self.rapporto["punteggio"], 70)


class CasiPuntualiTest(unittest.TestCase):
    def codici(self, markdown, **opzioni):
        return set(citabilita.analizza(markdown, **opzioni)["conteggi"])

    def test_cifra_con_anno_e_fonte_va_bene(self):
        md = "# Titolo\n\n## Quanti ciclisti usano il casco\n\nSecondo l’indagine nazionale del 2025, il 62% dei ciclisti usa il casco.\n"
        self.assertNotIn("CIFRE", self.codici(md))

    def test_cifra_senza_fonte(self):
        md = "# Titolo\n\n## Quanti ciclisti usano il casco\n\nNel 2025 il 62% dei ciclisti usa il casco.\n"
        self.assertIn("CIFRE", self.codici(md))

    def test_fonte_nella_frase_precedente(self):
        md = ("# Titolo\n\n## Quanti ciclisti usano il casco\n\n"
              "I dati vengono dall’indagine nazionale pubblicata nel 2025. Il 62% dei ciclisti usa il casco.\n")
        self.assertNotIn("CIFRE", self.codici(md))

    def test_misure_tecniche_non_sono_cifre(self):
        md = "# Titolo\n\n## Che pressione serve\n\nLa pressione giusta è tra 3,5 e 5 bar per 200 chilometri.\n"
        self.assertNotIn("CIFRE", self.codici(md))

    def test_link_conta_come_fonte(self):
        md = "# Titolo\n\n## Dato\n\nNel 2024 le vendite sono salite del 12% ([dati](https://esempio.org/report)).\n"
        self.assertNotIn("CIFRE", self.codici(md))

    def test_sezione_che_si_apre_con_un_elenco(self):
        md = "# Titolo\n\n## Che attrezzi servono\n\n- chiave da 5 mm\n- olio per catene\n"
        self.assertIn("RISPOSTA", self.codici(md))

    def test_titolo_contenitore_non_e_vuoto(self):
        md = "# Titolo\n\n## Domande frequenti\n\n### Serve il casco?\n\nIl casco non è obbligatorio per gli adulti, ma riduce le ferite alla testa.\n"
        self.assertNotIn("VUOTA", self.codici(md))

    def test_due_h1(self):
        md = "# Primo\n\nTesto.\n\n# Secondo\n\nTesto.\n"
        self.assertIn("H1", self.codici(md))

    def test_soglie_personalizzate(self):
        md = "# T\n\n## Quanto dura una catena da bici\n\n" + "Una catena da bici dura a lungo se pulita. " * 3 + "\n"
        self.assertIn("MISURA", self.codici(md))
        self.assertNotIn("MISURA", self.codici(md, soglie={"sezione_h2_min_parole": 10}))


class RigaDiComandoTest(unittest.TestCase):
    def esegui(self, *argomenti):
        return subprocess.run([sys.executable, str(SCRIPT), *argomenti],
                              capture_output=True, text=True, encoding="utf-8")

    def test_json(self):
        esito = self.esegui(str(TESTI / "articolo-non-citabile.md"), "--keyword", KEYWORD, "--json")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertGreater(json.loads(esito.stdout)["problemi_totali"], 5)

    def test_punteggio_minimo(self):
        esito = self.esegui(str(TESTI / "articolo-non-citabile.md"), "--min-punteggio", "90")
        self.assertEqual(esito.returncode, 1)


if __name__ == "__main__":
    unittest.main()
