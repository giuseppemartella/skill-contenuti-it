"""Test della lettura dei documenti (Markdown, Word, HTML) e della divisione in frasi."""
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from aiuti import SKILLS, carica

documento = carica("documento", SKILLS / "scrittura-naturale" / "scripts" / "documento.py")

_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def crea_docx(percorso: Path, paragrafi):
    """Crea un Word minimo: paragrafi è una lista di (stile, testo)."""
    corpo = []
    for stile, testo in paragrafi:
        proprieta = f'<w:pPr><w:pStyle w:val="{stile}"/></w:pPr>' if stile else ""
        corpo.append(f'<w:p>{proprieta}<w:r><w:t xml:space="preserve">{escape(testo)}</w:t></w:r></w:p>')
    xml = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           f'<w:document xmlns:w="{_W}"><w:body>{"".join(corpo)}</w:body></w:document>')
    with zipfile.ZipFile(percorso, "w") as archivio:
        archivio.writestr("word/document.xml", xml)


class CopieIdenticheTest(unittest.TestCase):
    def test_documento_py_uguale_in_ogni_skill(self):
        copie = sorted(SKILLS.glob("*/scripts/documento.py"))
        self.assertGreaterEqual(len(copie), 2)
        riferimento = copie[0].read_bytes()
        for copia in copie[1:]:
            with self.subTest(copia=str(copia)):
                self.assertEqual(copia.read_bytes(), riferimento,
                                 "le copie di documento.py devono restare identiche")


class WordTest(unittest.TestCase):
    def test_titoli_italiani_e_inglesi(self):
        with tempfile.TemporaryDirectory() as cartella:
            percorso = Path(cartella) / "prova.docx"
            crea_docx(percorso, [
                ("Titolo1", "Come lubrificare la catena"),
                (None, "La catena va lubrificata ogni mese."),
                ("Heading2", "Che olio usare"),
                ("Paragrafoelenco", "olio secco"),
            ])
            markdown = documento.leggi(str(percorso))
        self.assertIn("# Come lubrificare la catena", markdown)
        self.assertIn("## Che olio usare", markdown)
        self.assertIn("- olio secco", markdown)
        tipi = [b.tipo for b in documento.blocchi(markdown)]
        self.assertEqual(tipi, ["titolo", "paragrafo", "titolo", "elenco"])


class HtmlTest(unittest.TestCase):
    def test_solo_contenuto_principale(self):
        html = """<html><head><script>var x = 1;</script></head><body>
        <header><nav><a href="/">Home</a></nav></header>
        <article><header><h1>Titolo dell’articolo</h1></header>
        <p>Primo paragrafo.</p><h2>Sezione</h2><ul><li>Voce uno</li></ul></article>
        <footer><p>Copyright</p></footer></body></html>"""
        markdown = documento.da_html(html)
        self.assertIn("# Titolo dell’articolo", markdown)
        self.assertIn("## Sezione", markdown)
        self.assertIn("- Voce uno", markdown)
        self.assertNotIn("Home", markdown)
        self.assertNotIn("Copyright", markdown)
        self.assertNotIn("var x", markdown)


class FrasiTest(unittest.TestCase):
    def test_abbreviazioni(self):
        self.assertEqual(len(documento.frasi("Lo dice l’art. 3 del regolamento. Poi segue altro.")), 2)
        self.assertEqual(len(documento.frasi("Servono attrezzi, es. una chiave. Il resto è facoltativo.")), 2)

    def test_domanda_e_risposta(self):
        self.assertEqual(documento.frasi("Il risultato? Un testo chiaro."), ["Il risultato?", "Un testo chiaro."])

    def test_iniziali(self):
        self.assertEqual(len(documento.frasi("Lo scrive G. Rossi nel suo libro. Fine.")), 2)


class BlocchiTest(unittest.TestCase):
    def test_frontmatter_codice_e_tabelle(self):
        md = "---\ntitolo: x\n---\n# T\n\n```\ncodice: non è testo, ma codice\n```\n\n| a | b |\n|---|---|\n\nTesto finale.\n"
        tipi = [b.tipo for b in documento.blocchi(md)]
        self.assertEqual(tipi, ["titolo", "codice", "tabella", "paragrafo"])

    def test_pulisci(self):
        self.assertEqual(documento.pulisci("Un **grassetto** e un [link](https://x.it)."), "Un grassetto e un link.")


if __name__ == "__main__":
    unittest.main()
