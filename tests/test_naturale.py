"""Test dello script della skill scrittura-naturale."""
import json
import re
import subprocess
import sys
import unittest

from aiuti import SKILLS, TESTI, carica, testo

SCRIPT = SKILLS / "scrittura-naturale" / "scripts" / "naturale.py"
naturale = carica("naturale", SCRIPT)
schemi = carica("schemi", SCRIPT.parent / "schemi.py")


class SchemiTest(unittest.TestCase):
    def test_ogni_schema_trova_il_proprio_esempio(self):
        for schema in schemi.SCHEMI:
            with self.subTest(schema=schema["id"]):
                espressioni = [re.compile(r, re.IGNORECASE) for r in schema["regex"]]
                self.assertTrue(any(e.search(schema["esempio"]) for e in espressioni),
                                f"{schema['id']} non trova il proprio esempio")

    def test_campi_obbligatori(self):
        sigle = set()
        for schema in schemi.SCHEMI:
            with self.subTest(schema=schema.get("id")):
                for campo in ("id", "nome", "peso", "giudizio", "regex", "esempio", "consiglio"):
                    self.assertIn(campo, schema)
                self.assertIn(schema["giudizio"], ("certo", "dubbio"))
                self.assertIn(schema["peso"], (1, 2))
                self.assertNotIn(schema["id"], sigle, "sigla ripetuta")
                sigle.add(schema["id"])

    def test_citazioni_tra_virgolette_ignorate(self):
        rapporto = naturale.analizza("Evita formule come «È importante sottolineare che» e “in conclusione”.")
        self.assertEqual(rapporto["segnalazioni"], [])
        rapporto = naturale.analizza("È importante sottolineare che la catena va pulita.")
        self.assertIn("CONN", rapporto["conteggi"])

    def test_apostrofo_dritto_e_tipografico(self):
        for frase in ("Ma c'è di più.", "Ma c’è di più."):
            with self.subTest(frase=frase):
                rapporto = naturale.analizza(frase)
                self.assertIn("PASS", rapporto["conteggi"])


class TestoAITest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rapporto = naturale.analizza(testo("testo-ai.md"))
        cls.sigle = set(cls.rapporto["conteggi"])

    def test_trova_gli_schemi_attesi(self):
        attesi = {"CONTR", "APERT", "PASS", "CONN", "AGG", "METAF", "CALCHI", "VAGO",
                  "CHIUS", "DOMRET", "INIZI", "MAIUSC", "ELENCHI", "TRATT", "ESCL"}
        self.assertTrue(attesi <= self.sigle, f"mancano: {sorted(attesi - self.sigle)}")

    def test_livello_alto(self):
        self.assertEqual(self.rapporto["livello"], "alto")


class TestoUmanoTest(unittest.TestCase):
    def test_nessuna_segnalazione_certa(self):
        rapporto = naturale.analizza(testo("testo-umano.md"))
        certe = [s for s in rapporto["segnalazioni"] if s["giudizio"] == "certo"]
        self.assertEqual(certe, [])
        self.assertEqual(rapporto["livello"], "basso")

    def test_articolo_citabile_e_anche_naturale(self):
        rapporto = naturale.analizza(testo("articolo-citabile.md"))
        self.assertEqual(rapporto["livello"], "basso")


class RigaDiComandoTest(unittest.TestCase):
    def esegui(self, *argomenti):
        return subprocess.run([sys.executable, str(SCRIPT), *argomenti],
                              capture_output=True, text=True, encoding="utf-8")

    def test_json(self):
        esito = self.esegui(str(TESTI / "testo-ai.md"), "--json")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        dati = json.loads(esito.stdout)
        self.assertGreater(dati["segnalazioni_totali"], 10)

    def test_soglia_superata_esce_con_1(self):
        esito = self.esegui(str(TESTI / "testo-ai.md"), "--max-indice", "5")
        self.assertEqual(esito.returncode, 1)

    def test_soglia_rispettata_esce_con_0(self):
        esito = self.esegui(str(TESTI / "testo-umano.md"), "--max-indice", "5")
        self.assertEqual(esito.returncode, 0, esito.stdout)

    def test_file_inesistente_esce_con_2(self):
        esito = self.esegui(str(TESTI / "non-esiste.md"))
        self.assertEqual(esito.returncode, 2)


if __name__ == "__main__":
    unittest.main()
