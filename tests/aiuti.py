"""Funzioni comuni ai test: percorsi e caricamento degli script delle skill."""
import importlib.util
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
PLUGIN = RADICE / "plugins" / "scrittura-it"
SKILLS = PLUGIN / "skills"
TESTI = Path(__file__).resolve().parent / "testi"


def carica(nome_modulo: str, percorso: Path):
    """Importa uno script delle skill come modulo, con la sua cartella nel percorso."""
    cartella = str(percorso.parent)
    if cartella not in sys.path:
        sys.path.insert(0, cartella)
    specifica = importlib.util.spec_from_file_location(nome_modulo, percorso)
    modulo = importlib.util.module_from_spec(specifica)
    specifica.loader.exec_module(modulo)
    return modulo


def testo(nome: str) -> str:
    return (TESTI / nome).read_text(encoding="utf-8")
