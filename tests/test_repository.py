"""Test di coerenza del repository: manifest, skill, versioni e casi di prova."""
import json
import re
import unittest

from aiuti import PLUGIN, RADICE, SKILLS

try:
    import yaml
except ImportError:  # PyYAML è facoltativo: senza, si usa un controllo più semplice
    yaml = None


def frontmatter(percorso):
    testo = percorso.read_text(encoding="utf-8")
    if not testo.startswith("---\n"):
        raise AssertionError(f"{percorso}: manca il frontmatter")
    blocco = testo.split("---\n", 2)[1]
    if yaml:
        return yaml.safe_load(blocco)
    dati = {}
    for riga in blocco.splitlines():
        chiave, _, valore = riga.partition(":")
        valore = valore.strip()
        if ": " in valore and not valore.startswith(('"', "'", "{", "[")):
            raise AssertionError(f"{percorso}: il valore di {chiave} contiene «: » e va tra virgolette")
        dati[chiave.strip()] = valore.strip('"')
    return dati


class ManifestTest(unittest.TestCase):
    def setUp(self):
        self.marketplace = json.loads((RADICE / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.plugin = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))

    def test_campi_obbligatori(self):
        for campo in ("name", "owner", "plugins"):
            self.assertIn(campo, self.marketplace)

    def test_nome_della_voce_uguale_al_manifest(self):
        voci = {v["name"]: v for v in self.marketplace["plugins"]}
        self.assertIn(self.plugin["name"], voci)
        self.assertEqual(voci[self.plugin["name"]]["source"], "./plugins/scrittura-it")

    def test_nomi_non_riservati(self):
        for nome in [self.marketplace["name"], self.plugin["name"]]:
            self.assertNotRegex(nome.lower(), r"\b(claude|anthropic)\b")
            self.assertRegex(nome, r"^[a-z0-9]+(-[a-z0-9]+)*$")

    def test_versione_nel_changelog(self):
        changelog = (RADICE / "CHANGELOG.md").read_text(encoding="utf-8")
        prima = re.search(r"^## \[?(\d+\.\d+\.\d+)", changelog, re.M)
        self.assertIsNotNone(prima, "il CHANGELOG non ha versioni")
        self.assertEqual(prima.group(1), self.plugin["version"],
                         "la versione di plugin.json deve essere l’ultima del CHANGELOG")


class SkillTest(unittest.TestCase):
    def test_frontmatter_delle_skill(self):
        cartelle = sorted(p for p in SKILLS.iterdir() if p.is_dir())
        self.assertEqual(len(cartelle), 3)
        for cartella in cartelle:
            with self.subTest(skill=cartella.name):
                percorso = cartella / "SKILL.md"
                dati = frontmatter(percorso)
                self.assertEqual(dati["name"], cartella.name)
                self.assertTrue(dati.get("description"))
                self.assertLessEqual(len(dati["description"]), 1536)
                righe = percorso.read_text(encoding="utf-8").count("\n")
                self.assertLess(righe, 150, "SKILL.md deve restare sotto le 150 righe")

    def test_link_interni_esistono(self):
        for percorso in SKILLS.glob("*/SKILL.md"):
            for link in re.findall(r"\]\(((?:references|scripts)/[^)]+)\)", percorso.read_text(encoding="utf-8")):
                with self.subTest(skill=percorso.parent.name, link=link):
                    self.assertTrue((percorso.parent / link).exists())

    def test_script_citati_esistono(self):
        for percorso in SKILLS.glob("*/SKILL.md"):
            for script in re.findall(r"\$\{CLAUDE_SKILL_DIR\}/([^\"\s)]+\.py)", percorso.read_text(encoding="utf-8")):
                with self.subTest(skill=percorso.parent.name, script=script):
                    self.assertTrue((percorso.parent / script).resolve().exists())


class CasiDiProvaTest(unittest.TestCase):
    def test_ogni_skill_ha_tre_casi_e_uno_negativo(self):
        casi = [p.parent for p in (PLUGIN / "evals").glob("*/prompt.md")]
        for skill in ("scrittura-naturale", "citabilita", "stesura-seo-geo"):
            with self.subTest(skill=skill):
                propri = [c for c in casi if skill in frontmatter(c / "prompt.md").get("tags", "")]
                negativi = [c for c in propri if "negativo" in frontmatter(c / "prompt.md").get("tags", "")]
                self.assertGreaterEqual(len(propri) - len(negativi), 3)
                self.assertGreaterEqual(len(negativi), 1)

    def test_ogni_caso_ha_un_grader(self):
        for prompt in (PLUGIN / "evals").glob("*/prompt.md"):
            with self.subTest(caso=prompt.parent.name):
                graders = list((prompt.parent / "graders").glob("*.md"))
                self.assertTrue(graders)
                for grader in graders:
                    self.assertIn("type", frontmatter(grader))


if __name__ == "__main__":
    unittest.main()
