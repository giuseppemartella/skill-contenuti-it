#!/usr/bin/env python3
"""Controllo di esportazione: ferma nomi, percorsi e credenziali che non devono
finire nel repository pubblico.

Uso:
    python3 strumenti/controllo-esportazione.py [CARTELLA] [--elenco FILE] [--rigoroso]

- CARTELLA: cosa controllare. Predefinita: la radice del repository. Usala
  anche sulla copia di una skill privata prima di spostarla qui.
- --elenco: file con le parole vietate, una per riga (# per i commenti).
  Predefinito: la variabile CONTROLLO_ELENCO oppure
  ~/.config/skill-pubbliche/parole-vietate.txt.
  L’elenco resta FUORI dal repository: contiene proprio i nomi da non pubblicare.
- --rigoroso: senza elenco esce con errore. Lo usa il controllo prima del push.

Codici di uscita: 0 tutto pulito, 1 trovato qualcosa, 2 elenco mancante con --rigoroso.
Solo libreria standard di Python 3.9 o successivo.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
ELENCO_PREDEFINITO = Path.home() / ".config" / "skill-pubbliche" / "parole-vietate.txt"
QUESTO_FILE = Path(__file__).resolve()

CONTROLLI_GENERICI = [
    ("percorso personale macOS", re.compile(r"/Users/[A-Za-z0-9._-]+")),
    ("percorso personale Linux", re.compile(r"/home/(?!runner\b)[A-Za-z0-9._-]+")),
    ("cartella di lavoro privata", re.compile(r"~/Lavoro\b")),
    ("chiave API", re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}")),
    ("chiave Anthropic", re.compile(r"sk-ant-[A-Za-z0-9_-]{10,}")),
    ("chiave sk-", re.compile(r"\bsk-[A-Za-z0-9]{20,}")),
    ("token GitHub", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}")),
    ("numero di cellulare", re.compile(r"(?<![\d.,])(?:\+39[\s.]?)?3\d{2}[\s.]?\d{3}[\s.]?\d{3,4}(?![\d.,])")),
    ("indirizzo email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
]
EMAIL_AMMESSE = re.compile(r"@users\.noreply\.github\.com$|@example\.(?:com|org|it)$", re.I)
ESTENSIONI_VIETATE = {".docx", ".doc", ".xlsx", ".xls", ".pptx", ".pdf", ".key", ".pages", ".numbers"}
ESTENSIONI_TESTO = {".md", ".txt", ".py", ".json", ".yaml", ".yml", ".sh", ".toml", ".html", ".css", ".js", ""}


def normalizza(testo: str) -> str:
    """Minuscole e senza accenti, così «Città» e «citta» coincidono."""
    scomposto = unicodedata.normalize("NFKD", testo.lower())
    return "".join(c for c in scomposto if not unicodedata.combining(c)).replace("’", "'")


def carica_elenco(percorso: Path) -> list:
    voci = []
    for riga in percorso.read_text(encoding="utf-8").splitlines():
        riga = riga.strip()
        if riga and not riga.startswith("#"):
            voci.append(riga)
    return voci


def file_da_controllare(cartella: Path) -> list:
    """I file tracciati da git (più quelli nuovi non ignorati), oppure tutti."""
    try:
        uscita = subprocess.run(
            ["git", "-C", str(cartella), "ls-files", "--cached", "--others", "--exclude-standard"],
            capture_output=True, text=True, check=True)
        elenco = [cartella / riga for riga in uscita.stdout.splitlines() if riga]
        if elenco:
            return [p for p in elenco if p.is_file()]
    except (OSError, subprocess.CalledProcessError):
        pass
    saltare = {".git", "__pycache__", "results", ".DS_Store"}
    return [p for p in cartella.rglob("*") if p.is_file() and not (set(p.parts) & saltare)]


def controlla(cartella: Path, vietate: list) -> list:
    trovati = []
    schemi_vietati = [(v, re.compile(rf"(?<!\w){re.escape(normalizza(v))}(?!\w)")) for v in vietate]
    for percorso in file_da_controllare(cartella):
        relativo = percorso.relative_to(cartella) if percorso.is_relative_to(cartella) else percorso
        if percorso.suffix.lower() in ESTENSIONI_VIETATE:
            trovati.append((relativo, 0, "tipo di file da non pubblicare", percorso.suffix))
            continue
        if percorso.suffix.lower() not in ESTENSIONI_TESTO:
            continue
        try:
            righe = percorso.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        generici = percorso.resolve() != QUESTO_FILE
        for numero, riga in enumerate(righe, start=1):
            if generici:
                for nome, schema in CONTROLLI_GENERICI:
                    for trovato in schema.finditer(riga):
                        if nome == "indirizzo email" and EMAIL_AMMESSE.search(trovato.group(0)):
                            continue
                        trovati.append((relativo, numero, nome, trovato.group(0)))
            riga_normale = normalizza(riga)
            for voce, schema in schemi_vietati:
                if schema.search(riga_normale):
                    trovati.append((relativo, numero, "parola vietata", voce))
    return trovati


def main(argomenti=None) -> int:
    parser = argparse.ArgumentParser(description="Controllo di esportazione prima della pubblicazione.")
    parser.add_argument("cartella", nargs="?", default=str(RADICE))
    parser.add_argument("--elenco", default=os.environ.get("CONTROLLO_ELENCO", str(ELENCO_PREDEFINITO)))
    parser.add_argument("--rigoroso", action="store_true", help="errore se manca l’elenco delle parole vietate")
    opzioni = parser.parse_args(argomenti)

    cartella = Path(opzioni.cartella).resolve()
    elenco = Path(opzioni.elenco).expanduser()
    vietate = []
    if elenco.exists():
        vietate = carica_elenco(elenco)
        print(f"Elenco delle parole vietate: {len(vietate)} voci.")
    elif opzioni.rigoroso:
        print(f"Manca l’elenco delle parole vietate ({elenco}). Crealo partendo da "
              "strumenti/parole-vietate.esempio.txt.", file=sys.stderr)
        return 2
    else:
        print("Nessun elenco di parole vietate: controllo solo percorsi, credenziali, contatti e tipi di file.")

    trovati = controlla(cartella, vietate)
    if not trovati:
        print("Controllo di esportazione superato.")
        return 0
    print(f"Controllo di esportazione NON superato: {len(trovati)} problemi.", file=sys.stderr)
    for relativo, numero, tipo, valore in trovati:
        posizione = f"{relativo}:{numero}" if numero else str(relativo)
        print(f"  {posizione}  {tipo}: {valore}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
