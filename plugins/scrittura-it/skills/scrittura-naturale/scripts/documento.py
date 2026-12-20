"""Lettura dei documenti per le skill di scrittura-it.

Converte in Markdown semplice un file Markdown o di testo, un Word (.docx),
un file HTML o una pagina web, poi lo divide in blocchi (titoli, paragrafi,
voci di elenco, tabelle) e in frasi. Usa solo la libreria standard di Python.

Questo file è identico in ogni skill del plugin, così ogni skill funziona anche
da sola: un test controlla che le copie restino uguali.
"""
from __future__ import annotations

import re
import urllib.request
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from typing import List, NamedTuple
from xml.etree import ElementTree as ET

__all__ = ["Blocco", "leggi", "blocchi", "frasi", "parole", "pulisci"]

_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_STILE_TITOLO = re.compile(r"(?i)^(?:heading|titolo|berschrift|titre)([1-6])$")
_ABBREVIAZIONI = {
    "es", "ecc", "etc", "pag", "pagg", "art", "artt", "n", "nn", "nr", "cfr",
    "dott", "dr", "sig", "sigg", "prof", "ing", "avv", "vol", "cap", "fig",
    "tab", "p", "pp", "ca", "cit", "op", "sez", "lett", "tel", "min", "max",
    "mln", "mld", "rev", "ed", "trad", "s", "ss",
}


class Blocco(NamedTuple):
    """Un pezzo di documento: tipo, livello (solo per i titoli), testo, riga."""

    tipo: str  # titolo, paragrafo, elenco, tabella, citazione, codice
    livello: int
    testo: str
    riga: int


# ---------------------------------------------------------------- lettura

def leggi(sorgente: str) -> str:
    """Restituisce il contenuto di un file o di un URL come Markdown."""
    if re.match(r"(?i)^https?://", sorgente):
        return _da_url(sorgente)
    percorso = Path(sorgente)
    estensione = percorso.suffix.lower()
    if estensione == ".docx":
        return _da_docx(percorso)
    if estensione in (".html", ".htm"):
        return da_html(percorso.read_text(encoding="utf-8", errors="replace"))
    return percorso.read_text(encoding="utf-8", errors="replace")


def _livello_stile(stile: str | None) -> int:
    if not stile:
        return 0
    compatto = re.sub(r"[\s_-]", "", stile)
    trovato = _STILE_TITOLO.match(compatto)
    if trovato:
        return int(trovato.group(1))
    if compatto.lower() in ("title", "titolo", "titolodocumento"):
        return 1
    return 0


def _da_docx(percorso: Path) -> str:
    with zipfile.ZipFile(percorso) as archivio:
        radice = ET.fromstring(archivio.read("word/document.xml"))
    corpo = radice.find(f"{_W}body")
    if corpo is None:
        return ""
    righe: List[str] = []
    for paragrafo in corpo.iter(f"{_W}p"):
        stile, livello_struttura, elenco = None, 0, False
        proprieta = paragrafo.find(f"{_W}pPr")
        if proprieta is not None:
            nodo_stile = proprieta.find(f"{_W}pStyle")
            if nodo_stile is not None:
                stile = nodo_stile.get(f"{_W}val")
            nodo_livello = proprieta.find(f"{_W}outlineLvl")
            if nodo_livello is not None:
                livello_struttura = int(nodo_livello.get(f"{_W}val", "9")) + 1
            nome = (stile or "").lower()
            elenco = proprieta.find(f"{_W}numPr") is not None or nome.startswith(
                ("listparagraph", "paragrafoelenco", "elenco")
            )
        pezzi = []
        for nodo in paragrafo.iter():
            if nodo.tag == f"{_W}t":
                pezzi.append(nodo.text or "")
            elif nodo.tag in (f"{_W}tab", f"{_W}br"):
                pezzi.append(" ")
        testo = re.sub(r"\s+", " ", "".join(pezzi)).strip()
        if not testo:
            continue
        livello = _livello_stile(stile) or (livello_struttura if livello_struttura <= 6 else 0)
        if livello:
            righe.append("#" * livello + " " + testo)
        elif elenco:
            righe.append("- " + testo)
        else:
            righe.append(testo)
        righe.append("")
    return "\n".join(righe)


class _Estrattore(HTMLParser):
    _TITOLI = {f"h{n}": n for n in range(1, 7)}
    _BLOCCHI = {"p", "li", "td", "th", "dt", "dd", "blockquote", "figcaption"}
    _SALTA = {"script", "style", "noscript", "nav", "footer", "aside", "form",
              "svg", "template", "button", "select", "iframe"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.salta = 0
        self.principale = 0
        self.pila_header: List[bool] = []
        self.corrente: list | None = None
        self.raccolti: List[tuple] = []

    def handle_starttag(self, tag, attrs):
        if tag == "header":
            fuori = self.principale == 0
            self.pila_header.append(fuori)
            if fuori:
                self.salta += 1
            return
        if tag in self._SALTA:
            self.salta += 1
            return
        if tag in ("main", "article"):
            self.principale += 1
        if self.salta:
            return
        if tag in self._TITOLI or tag in self._BLOCCHI:
            self._chiudi()
            self.corrente = [tag, []]
        elif tag == "br" and self.corrente is not None:
            self.corrente[1].append(" ")

    def handle_endtag(self, tag):
        if tag == "header":
            if self.pila_header and self.pila_header.pop():
                self.salta = max(0, self.salta - 1)
            return
        if tag in self._SALTA:
            self.salta = max(0, self.salta - 1)
            return
        if self.corrente is not None and tag == self.corrente[0]:
            self._chiudi()
        if tag in ("main", "article"):
            self._chiudi()
            self.principale = max(0, self.principale - 1)

    def handle_data(self, data):
        if not self.salta and self.corrente is not None:
            self.corrente[1].append(data)

    def _chiudi(self):
        if self.corrente is None:
            return
        testo = re.sub(r"\s+", " ", "".join(self.corrente[1])).strip()
        if testo:
            self.raccolti.append((self.corrente[0], testo, self.principale > 0))
        self.corrente = None

    def markdown(self) -> str:
        self._chiudi()
        scelti = self.raccolti
        if any(dentro for _, _, dentro in scelti):
            scelti = [voce for voce in scelti if voce[2]]
        righe = []
        for tag, testo, _ in scelti:
            if tag in self._TITOLI:
                righe.append("#" * self._TITOLI[tag] + " " + testo)
            elif tag == "li":
                righe.append("- " + testo)
            else:
                righe.append(testo)
            righe.append("")
        return "\n".join(righe)


def da_html(html: str) -> str:
    """Estrae titoli, paragrafi ed elenchi dal contenuto principale di una pagina."""
    estrattore = _Estrattore()
    estrattore.feed(html)
    estrattore.close()
    return estrattore.markdown()


def _da_url(url: str) -> str:
    richiesta = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (compatible; scrittura-it/0.1)"}
    )
    with urllib.request.urlopen(richiesta, timeout=20) as risposta:
        grezzo = risposta.read()
        codifica = risposta.headers.get_content_charset() or "utf-8"
    return da_html(grezzo.decode(codifica, errors="replace"))


# ---------------------------------------------------------------- struttura

def blocchi(markdown: str) -> List[Blocco]:
    """Divide il Markdown in blocchi, con il numero di riga di partenza."""
    righe = markdown.splitlines()
    inizio = 0
    if righe and righe[0].strip() == "---":
        for indice in range(1, len(righe)):
            if righe[indice].strip() in ("---", "..."):
                inizio = indice + 1
                break
    risultato: List[Blocco] = []
    corrente: list | None = None  # [tipo, livello, [testi], riga]

    def chiudi():
        nonlocal corrente
        if corrente is not None:
            separatore = "\n" if corrente[0] in ("tabella", "codice") else " "
            testo = separatore.join(corrente[2]).strip()
            if testo or corrente[0] == "codice":
                risultato.append(Blocco(corrente[0], corrente[1], testo, corrente[3]))
        corrente = None

    nel_codice = False
    for indice in range(inizio, len(righe)):
        riga = righe[indice]
        numero = indice + 1
        pulita = riga.strip()
        if pulita.startswith(("```", "~~~")):
            if nel_codice:
                nel_codice = False
                chiudi()
            else:
                chiudi()
                nel_codice = True
                corrente = ["codice", 0, [], numero]
            continue
        if nel_codice:
            corrente[2].append(riga)
            continue
        if not pulita:
            chiudi()
            continue
        if re.match(r"^([-*_])(\s*\1){2,}$", pulita):
            chiudi()
            continue
        titolo = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", pulita)
        if titolo:
            chiudi()
            risultato.append(Blocco("titolo", len(titolo.group(1)), titolo.group(2), numero))
            continue
        if pulita.startswith("|"):
            if corrente is None or corrente[0] != "tabella":
                chiudi()
                corrente = ["tabella", 0, [], numero]
            corrente[2].append(pulita)
            continue
        if pulita.startswith(">"):
            if corrente is None or corrente[0] != "citazione":
                chiudi()
                corrente = ["citazione", 0, [], numero]
            corrente[2].append(pulita.lstrip(">").strip())
            continue
        voce = re.match(r"^(?:[-*+]|\d+[.)])\s+(.*)$", pulita)
        if voce:
            chiudi()
            corrente = ["elenco", 0, [voce.group(1)], numero]
            continue
        if corrente is not None and corrente[0] in ("paragrafo", "elenco"):
            corrente[2].append(pulita)
        else:
            chiudi()
            corrente = ["paragrafo", 0, [pulita], numero]
    chiudi()
    return risultato


def pulisci(testo: str) -> str:
    """Toglie la formattazione Markdown e HTML e lascia il testo leggibile."""
    testo = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", testo)
    testo = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", testo)
    testo = re.sub(r"<[^>]+>", "", testo)
    testo = re.sub(r"(\*\*|__|`)", "", testo)
    testo = re.sub(r"(?<![\w*])[*_](?=\S)(.+?)(?<=\S)[*_](?![\w*])", r"\1", testo)
    return re.sub(r"\s+", " ", testo).strip()


def parole(testo: str) -> List[str]:
    """Le parole di un testo (l’apostrofo separa: «dell’acqua» vale due)."""
    return re.findall(r"[^\W_]+", testo)


def frasi(testo: str) -> List[str]:
    """Divide un testo in frasi, senza spezzare le abbreviazioni comuni."""
    testo = re.sub(r"\s+", " ", testo).strip()
    if not testo:
        return []
    risultato, inizio = [], 0
    for fine in re.finditer(r"[.!?…]+[»”\"’)]*\s+(?=[«“\"(]?[A-ZÀ-ÖØ-Ý0-9])", testo):
        punto = fine.group(0).lstrip()[:1]
        precedente = re.search(r"(\w+)\W*$", testo[inizio:fine.start()])
        if punto == "." and precedente:
            parola = precedente.group(1)
            if parola.lower() in _ABBREVIAZIONI or (len(parola) == 1 and parola.isupper()):
                continue
        risultato.append(testo[inizio:fine.end()].strip())
        inizio = fine.end()
    coda = testo[inizio:].strip()
    if coda:
        risultato.append(coda)
    return risultato
