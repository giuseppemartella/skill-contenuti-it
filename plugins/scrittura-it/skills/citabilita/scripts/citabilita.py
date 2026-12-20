#!/usr/bin/env python3
"""Controlla quanto un articolo in italiano è citabile dai motori generativi.

Uso:
    python3 citabilita.py SORGENTE [--keyword "parola chiave"] [--json]
                          [--soglie FILE] [--min-punteggio N]

SORGENTE può essere un file Markdown o di testo, un Word (.docx), un file HTML
o un URL. Controlla la struttura dei titoli, la risposta diretta all’inizio di
ogni sezione, i passaggi che non si reggono da soli, la misura di sezioni e
paragrafi e le cifre senza anno o senza fonte. Non modifica niente.

Le soglie stanno in soglie.json, accanto a questo file: vanno calibrate sui
propri testi. Solo libreria standard di Python 3.9 o successivo.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from documento import blocchi, frasi, leggi, parole, pulisci  # noqa: E402

VERSIONE = "0.2.0"
SOGLIE_PREDEFINITE = Path(__file__).resolve().parent / "soglie.json"

CONTROLLI = {
    "H1": ("Titolo H1 mancante o ripetuto", 5),
    "SALTO": ("Salto di livello nei titoli", 3),
    "GENERICO": ("Titolo generico", 4),
    "SENZA_ARGOMENTO": ("Titolo che non nomina l’argomento", 2),
    "VUOTA": ("Sezione senza testo", 4),
    "RISPOSTA": ("Manca la risposta diretta", 5),
    "PREAMBOLO": ("La sezione si apre con un preambolo", 4),
    "ANAFORA": ("La sezione si apre con un rimando («Questo…»)", 3),
    "RIMANDO": ("Rimando ad altre parti del testo", 3),
    "MISURA": ("Sezione H2 fuori misura", 2),
    "PARAGRAFO": ("Paragrafo troppo lungo", 2),
    "CIFRE": ("Cifra senza anno o senza fonte", 3),
    "TITOLO_FINTO": ("Titolo in grassetto al posto dello stile di titolo", 1),
    "ANCORA": ("Testo del link generico", 2),
    "CONNETTIVO": ("La sezione si apre con un connettivo", 1),
    "DIMOSTRATIVO": ("Il paragrafo si apre con un dimostrativo usato come pronome", 1),
}

# Controlli la cui segnalazione decide il modello leggendo il contesto.
GIUDIZI = {"TITOLO_FINTO": "dubbio", "CONNETTIVO": "dubbio", "DIMOSTRATIVO": "dubbio"}

_PREAMBOLO = re.compile(
    r"^(?:prima\s+di\s+(?:rispondere|capire|vedere|entrare|parlare|addentrarci)|"
    r"per\s+(?:capire|comprendere|rispondere)\b|come\s+(?:abbiamo|già)\b|"
    r"in\s+questa\s+(?:sezione|parte|guida)|in\s+questo\s+(?:paragrafo|capitolo|articolo)|"
    r"(?:vediamo|scopriamo|partiamo|cominciamo|iniziamo|andiamo|parliamo)\b|"
    r"(?:si\s+tratta\s+di\s+una|è\s+una|bella|ottima)\s+domanda|"
    r"la\s+risposta\s+(?:non\s+è\s+semplice|dipende)|dipende\b)",
    re.IGNORECASE,
)
_ANAFORA = re.compile(
    r"^(?:questo|questa|questi|queste|ciò|tale|tali|esso|essa|essi|esse|"
    r"lo\s+stesso|la\s+stessa|quest['’])\b",
    re.IGNORECASE,
)
_RIMANDI = re.compile(
    r"\bcome\s+(?:abbiamo\s+|ho\s+)?(?:già\s+)?(?:visto|detto|accennato|anticipato|spiegato|descritto|menzionato|ricordato)\b|"
    r"\bdi\s+cui\s+(?:sopra|abbiamo\s+parlato|si\s+è\s+detto)\b|"
    r"\b(?:sopra|sotto)\s+(?:citat|indicat|riportat|descritt)\w*\b|"
    r"\bnel(?:la)?\s+(?:paragrafo|capitolo|sezione)\s+(?:precedente|successiv[oa]|seguente)\b|"
    r"\b(?:precedentemente|in\s+precedenza)\b|"
    r"\bcome\s+vedremo\b|\bpiù\s+avanti\b|\bvedi\s+sopra\b",
    re.IGNORECASE,
)
_CIFRA = re.compile(
    r"(?<![\w.,])(?:"
    r"\d+(?:[.,]\d+)?\s*(?:%|per\s*cento|punti\s+percentuali)"
    r"|(?:€|\$|£)\s*\d[\d.,]*"
    r"|\d[\d.,]*\s*(?:€|euro\b|dollari\b|milioni\b|miliardi\b|mila\b)"
    r"|\d{1,3}(?:\.\d{3})+(?:,\d+)?"
    r")",
    re.IGNORECASE,
)
_TUTTO_IN_GRASSETTO = re.compile(r"(?:\*\*|__)(?!\s)[^*_]{1,200}?(?<!\s)(?:\*\*|__)")
_LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]*)[^)]*\)")
_PRIMA_PAROLA = re.compile(r"^\W*([A-Za-zÀ-ÿ]+)(\W*)(\w+)?")
_SIGLA = re.compile(r"(?<![\w’'/.-])([A-ZÀ-Ý]{2,6})(?![\w’'/.-]|\.[A-Za-z])")
_NUMERI_ROMANI = re.compile(r"^(?=[IVX])X{0,3}(?:IX|IV|V?I{0,3})$")  # da I a XXXIX
_RIFERIMENTO_NORMATIVO = re.compile(r"^\s+(?:n\.\s*)?\d+(?:[/-]\d+)?\b")
_INDIRIZZO = re.compile(r"https?://\S+")
_TITOLO_FAQ = re.compile(r"^(?:domande\s+frequenti|faq)\b", re.IGNORECASE)
_ANNO = re.compile(r"\b(?:19|20)\d{2}\b")
_FONTE = re.compile(
    r"\b(?:secondo|fonte|fonti|dati|rapporto|report|indagine|studio|ricerca|stima|stime|"
    r"censimento|osservatorio|istituto|ministero|agenzia|autorità|commissione|banca|"
    r"camera\s+di\s+commercio|registro|bilancio|relazione|pubblicat[oaie]|rilevat[oaie]|"
    r"istat|eurostat|ocse|oecd|inps|inail|oms|who|onu|ue|unione\s+europea)\b",
    re.IGNORECASE,
)
_PAROLE_VUOTE = {"come", "cosa", "quale", "quali", "quando", "perché", "della", "delle",
                 "degli", "dello", "nella", "nelle", "sulla", "sulle", "alla", "alle",
                 "dalla", "dalle", "anche", "sono", "come", "guida", "tutto"}


def _norma(testo: str) -> str:
    testo = unicodedata.normalize("NFC", testo.lower()).replace("’", "'")
    testo = re.sub(r"[^\w' ]+", " ", testo)
    return re.sub(r"\s+", " ", testo).strip(" '")


def _radici(keyword: str) -> list:
    return sorted({p[:4] for p in parole(_norma(keyword)) if len(p) >= 4 and p not in _PAROLE_VUOTE})


def _espansione_dopo(sigla: str, dopo: str, parole_vuote: set) -> bool:
    """«GAR, Gruppo Amatori Rosmarino»: le iniziali delle parole che seguono (senza
    articoli e preposizioni) formano la sigla."""
    trovato = re.match(r"\s*[,–—:-]\s*([^.;()]{3,120})", dopo)
    if not trovato:
        return False
    iniziali = "".join(w[0] for w in re.findall(r"[A-Za-zÀ-ÿ’']+", trovato.group(1))
                       if w.lower() not in parole_vuote)
    return iniziali.upper().startswith(sigla)


def carica_soglie(percorso: str | None = None) -> dict:
    with open(percorso or SOGLIE_PREDEFINITE, encoding="utf-8") as file:
        return json.load(file)


def analizza(markdown: str, keyword: str | None = None, soglie: dict | None = None) -> dict:
    """Analizza un articolo in Markdown e restituisce il rapporto come dizionario."""
    s = carica_soglie()
    if soglie:
        s.update(soglie)
    generici = {_norma(v) for v in s["heading_generici"]}
    ancore_generiche = {_norma(v) for v in s["anchor_generici"]}
    connettivo = re.compile(
        r"^\W*(?:" + "|".join(re.escape(v) for v in s["connettivi_iniziali"]) + r")\b[,\s]", re.IGNORECASE)
    senza_misura = [_norma(v) for v in s["sezioni_senza_misura"]]
    bl = [b for b in blocchi(markdown) if b.tipo in ("titolo", "paragrafo", "elenco", "tabella")]
    problemi = []
    avvisi = []  # segnalazioni senza penalità: non entrano nel punteggio
    sigle_non_sciolte = []  # indicatore senza penalità: sigle senza spiegazione alla prima occorrenza

    def segnala(codice, riga, sezione, dettaglio, estratto=""):
        nome, peso = CONTROLLI[codice]
        problemi.append({"codice": codice, "nome": nome, "peso": peso, "giudizio": GIUDIZI.get(codice),
                         "riga": riga, "sezione": sezione, "dettaglio": dettaglio, "estratto": estratto})

    titoli = [(i, b) for i, b in enumerate(bl) if b.tipo == "titolo"]
    corpo = [b for b in bl if b.tipo != "titolo"]
    totale_parole = sum(len(parole(pulisci(b.testo))) for b in corpo)

    # Titoli: H1 unico e nessun salto di livello.
    h1 = [b for _, b in titoli if b.livello == 1]
    if len(h1) != 1:
        riga = h1[1].riga if len(h1) > 1 else 1
        segnala("H1", riga, "", f"{len(h1)} titoli H1: ne serve esattamente uno")
    precedente = 0
    for _, b in titoli:
        if precedente and b.livello > precedente + 1:
            segnala("SALTO", b.riga, pulisci(b.testo), f"da H{precedente} a H{b.livello}")
        precedente = b.livello

    # Titoli finti: il grassetto al posto dello stile di titolo. Word e HTML non
    # portano il grassetto fino allo script: il controllo vale per il Markdown.
    avvertenze = {_norma(v) for v in s["titolo_finto_eccezioni"]}

    def avvertenza(testo):
        """«**Attenzione**», «**Nota bene**» o una riga con i due punti non sono titoli finti."""
        return ":" in testo or _norma(pulisci(testo)).strip(" !.") in avvertenze

    for b in bl:
        if avvertenza(b.testo):
            continue
        if b.tipo == "titolo" and _TUTTO_IN_GRASSETTO.fullmatch(b.testo.strip()):
            segnala("TITOLO_FINTO", b.riga, pulisci(b.testo), "il testo del titolo è tutto in grassetto")
        elif (b.tipo == "paragrafo" and _TUTTO_IN_GRASSETTO.fullmatch(b.testo)
              and len(parole(pulisci(b.testo))) <= s["titolo_finto_max_parole"]
              and re.search(r"[^\W\d_]", b.testo) and not re.search(r"[.:;]\s*(?:\*\*|__)$", b.testo)):
            segnala("TITOLO_FINTO", b.riga, "", "paragrafo breve tutto in grassetto, senza punto: sembra un titolo",
                    pulisci(b.testo)[:120])

    # Titoli generici o che non nominano l’argomento.
    radici = _radici(keyword) if keyword else []
    for _, b in titoli:
        if b.livello == 1:
            continue
        testo = pulisci(b.testo)
        normale = _norma(testo).rstrip("?").strip()
        if normale in generici:
            segnala("GENERICO", b.riga, testo, "etichetta che non dice di cosa parla la sezione")
        elif radici and not any(p.startswith(r) for p in parole(normale) for r in radici):
            segnala("SENZA_ARGOMENTO", b.riga, testo,
                    f"nessuna parola della keyword ({', '.join(radici)}…)")

    # Inizio di ogni sezione: risposta diretta, niente preamboli né rimandi.
    righe_anafora = set()
    for i, b in titoli:
        if b.livello < 2 or b.livello > 4:
            continue
        titolo = pulisci(b.testo)
        dopo = bl[i + 1] if i + 1 < len(bl) else None
        if dopo is None or (dopo.tipo == "titolo" and dopo.livello <= b.livello):
            segnala("VUOTA", b.riga, titolo, "il titolo non ha testo sotto")
            continue
        if dopo.tipo == "titolo":
            continue  # titolo contenitore: le risposte stanno nelle sottosezioni
        if dopo.tipo in ("elenco", "tabella"):
            segnala("RISPOSTA", dopo.riga, titolo,
                    "la sezione si apre con un elenco o una tabella: metti prima una frase che risponde")
            continue
        sequenza = frasi(pulisci(dopo.testo))
        prima = sequenza[0] if sequenza else ""
        if _PREAMBOLO.match(prima):
            segnala("PREAMBOLO", dopo.riga, titolo, "la prima frase prepara invece di rispondere", prima[:120])
        elif _ANAFORA.match(prima):
            righe_anafora.add(dopo.riga)
            segnala("ANAFORA", dopo.riga, titolo, "la prima frase rimanda a qualcosa fuori dalla sezione", prima[:120])
        elif connettivo.match(prima):
            segnala("CONNETTIVO", dopo.riga, titolo,
                    "la prima frase continua un discorso: estratta da sola non si capisce", prima[:120])
        if prima.endswith("?"):
            segnala("RISPOSTA", dopo.riga, titolo, "la sezione si apre con una domanda", prima[:120])
        elif len(parole(prima)) > s["risposta_max_parole"]:
            segnala("RISPOSTA", dopo.riga, titolo,
                    f"prima frase di {len(parole(prima))} parole (massimo {s['risposta_max_parole']})",
                    prima[:120])

    # Testo dei link: «clicca qui» non dice al motore dove porta il link.
    for b in bl:
        for trovato in _LINK.finditer(b.testo):
            if _norma(pulisci(trovato.group(1))) in ancore_generiche:
                segnala("ANCORA", b.riga, "", f"link con testo generico «{pulisci(trovato.group(1))}»",
                        pulisci(b.testo)[:120])

    # Paragrafi che aprono con «Ciò», «Tale», «Questo è…»: rimandano al paragrafo
    # prima senza nominarlo. Quelli già segnalati come ANAFORA non si contano due volte.
    pronomi = {v.lower() for v in s["dimostrativi_pronomi"]}
    determinativi = {v.lower() for v in s["dimostrativi_determinativi"]}
    verbi = {v.lower() for v in s["dimostrativi_verbi"]}
    for b in corpo:
        if b.tipo != "paragrafo" or b.riga in righe_anafora:
            continue
        trovato = _PRIMA_PAROLA.match(pulisci(b.testo))
        if not trovato:
            continue
        parola, separatore, dopo_parola = trovato.group(1).lower(), trovato.group(2), (trovato.group(3) or "").lower()
        if parola == "ciò" and dopo_parola == "che":
            continue  # «Ciò che conta…»: il pronome è relativo e la frase si regge da sola
        if parola in pronomi or (parola in determinativi and (dopo_parola in verbi or "," in separatore)):
            segnala("DIMOSTRATIVO", b.riga, "", f"il paragrafo apre con «{trovato.group(1)}», che rimanda al paragrafo prima senza nominarlo",
                    pulisci(b.testo)[:120])

    # Sigle: alla prima occorrenza nel corpo conviene spiegarle («Gruppo Amatori
    # Rosmarino (GAR)», «GAR, Gruppo Amatori Rosmarino»). È un indicatore: non è un
    # problema e non toglie punti. Le sigle già nell’H1 sono il nome dell’argomento
    # e quelle della lista in soglie.json sono note.
    sigle_note = {v.upper() for v in s["sigle_note"]}
    parole_vuote = {v.lower() for v in s["sigle_parole_vuote"]}
    testo_h1 = " ".join(pulisci(b.testo) for b in h1)
    sigle_viste: set = set()
    for b in corpo:
        if b.tipo not in ("paragrafo", "elenco"):
            continue
        testo = _INDIRIZZO.sub(" ", pulisci(b.testo))
        for trovato in _SIGLA.finditer(testo):
            sigla = trovato.group(1)
            if sigla in sigle_note or sigla in sigle_viste or _NUMERI_ROMANI.match(sigla):
                continue
            prima, dopo = testo[:trovato.start()], testo[trovato.end():]
            if re.search(r"[A-ZÀ-Ý]{2,}\s*$", prima) or re.match(r"\s+[A-ZÀ-Ý]{2,}\b", dopo):
                continue  # parola in maiuscolo accanto a un’altra: enfasi, non una sigla
            sigle_viste.add(sigla)
            if sigla in testo_h1 or _RIFERIMENTO_NORMATIVO.match(dopo):
                continue  # nome dell’argomento, oppure «DM 10/2020»: la sigla è il tipo di atto
            spiegata = (re.match(r"\s*\(", dopo) or re.search(r"\(\s*$", prima)
                        or _espansione_dopo(sigla, dopo, parole_vuote)
                        or re.search(r"\b(?:sigla|acronimo|abbreviazione)\b", testo, re.IGNORECASE))
            if not spiegata:
                a, z = max(0, trovato.start() - 40), min(len(testo), trovato.end() + 40)
                sigle_non_sciolte.append({"sigla": sigla, "riga": b.riga, "estratto": testo[a:z]})

    # Rimandi e paragrafi lunghi.
    for b in corpo:
        if b.tipo == "tabella":
            continue
        testo = pulisci(b.testo)
        for trovato in _RIMANDI.finditer(testo):
            a, z = max(0, trovato.start() - 40), min(len(testo), trovato.end() + 40)
            segnala("RIMANDO", b.riga, "", f"«{trovato.group(0)}»", testo[a:z])
        if b.tipo == "paragrafo" and len(parole(testo)) > s["paragrafo_max_parole"]:
            segnala("PARAGRAFO", b.riga, "",
                    f"{len(parole(testo))} parole (massimo {s['paragrafo_max_parole']})", testo[:80] + "…")

    # FAQ: se c’è, chiude il testo (dopo restano al massimo fonti e note).
    # L’avviso vale solo per i testi lunghi: un articolo breve può non averla.
    h2_titoli = [b for _, b in titoli if b.livello == 2]
    indice_faq = next((n for n, b in enumerate(h2_titoli) if _TITOLO_FAQ.match(pulisci(b.testo))), None)
    if totale_parole <= s["faq_avviso_min_parole"]:
        pass
    elif indice_faq is None:
        avvisi.append({"codice": "FAQ", "riga": 1,
                       "dettaglio": "nessuna sezione «Domande frequenti»: valuta se serve, in chiusura"})
    else:
        dopo_faq = [b for b in h2_titoli[indice_faq + 1:]
                    if not any(re.search(rf"\b{re.escape(v)}\b", _norma(pulisci(b.testo))) for v in senza_misura)]
        if dopo_faq:
            avvisi.append({"codice": "FAQ", "riga": h2_titoli[indice_faq].riga,
                           "dettaglio": f"la sezione FAQ non chiude il testo: segue l’H2 «{pulisci(dopo_faq[0].testo)[:50]}»"})

    # Misura delle sezioni H2.
    sezioni, corrente = [], None
    for b in bl:
        if b.tipo == "titolo" and b.livello <= 2:
            if corrente:
                sezioni.append(corrente)
            corrente = [b, 0] if b.livello == 2 else None
        elif corrente is not None and b.tipo != "titolo":
            corrente[1] += len(parole(pulisci(b.testo)))
    if corrente:
        sezioni.append(corrente)
    for titolo, quante in sezioni:
        normale = _norma(pulisci(titolo.testo))
        if quante == 0 or any(re.search(rf"\b{re.escape(v)}\b", normale) for v in senza_misura):
            continue
        if quante < s["sezione_h2_min_parole"]:
            segnala("MISURA", titolo.riga, pulisci(titolo.testo),
                    f"{quante} parole (minimo {s['sezione_h2_min_parole']})")
        elif quante > s["sezione_h2_max_parole"]:
            segnala("MISURA", titolo.riga, pulisci(titolo.testo),
                    f"{quante} parole (massimo {s['sezione_h2_max_parole']}): dividila")

    # Cifre senza anno o senza fonte (nella frase o in quella prima).
    cifre = 0
    for b in corpo:
        if b.tipo == "tabella":
            continue
        sequenza = frasi(re.sub(r"(\*\*|__)", "", b.testo))
        for n, frase in enumerate(sequenza):
            if not _CIFRA.search(pulisci(frase)):
                continue
            cifre += 1
            finestra = (sequenza[n - 1] + " " if n else "") + frase
            ha_anno = bool(_ANNO.search(finestra))
            ha_fonte = bool(_FONTE.search(pulisci(finestra))) or "](" in finestra or "http" in finestra
            if not (ha_anno and ha_fonte):
                mancano = " e ".join(x for x, ok in (("anno", ha_anno), ("fonte", ha_fonte)) if not ok)
                segnala("CIFRE", b.riga, "", f"manca: {mancano}", pulisci(frase)[:120])

    problemi.sort(key=lambda p: (p["riga"], p["codice"]))
    conteggi: dict = {}
    per_controllo: dict = {}
    for p in problemi:
        conteggi[p["codice"]] = conteggi.get(p["codice"], 0) + 1
        per_controllo[p["codice"]] = per_controllo.get(p["codice"], 0) + p["peso"]
    # Un controllo che scatta molte volte non può affondare da solo il punteggio.
    per_controllo = {codice: min(punti, s["tetto_penalita_per_controllo"]) for codice, punti in per_controllo.items()}
    penalita = sum(per_controllo.values())
    h2 = [b for _, b in titoli if b.livello == 2]
    return {
        "versione": VERSIONE,
        "keyword": keyword,
        "parole": totale_parole,
        "penalita": penalita,
        "penalita_per_controllo": per_controllo,
        "punteggio": max(0, 100 - penalita),
        "problemi_totali": len(problemi),
        "conteggi": conteggi,
        "indicatori": {
            "titoli_h2": len(h2),
            "h2_senza_faq": len([b for b in h2 if not _TITOLO_FAQ.match(pulisci(b.testo))]),
            "sigle_non_sciolte": len(sigle_non_sciolte),
            "h2_in_forma_di_domanda": len([b for b in h2 if not _TITOLO_FAQ.match(pulisci(b.testo))
                                           and pulisci(b.testo).rstrip().endswith("?")]),
            "parole_medie_per_h2": round(sum(q for _, q in sezioni) / len(sezioni)) if sezioni else None,
            "cifre_ogni_100_parole": round(cifre / totale_parole * 100, 2) if totale_parole else 0,
        },
        "problemi": problemi,
        "avvisi": avvisi,
        "sigle_non_sciolte": sigle_non_sciolte,
    }


def in_markdown(rapporto: dict, sorgente: str) -> str:
    r = rapporto
    righe = [
        "# Citabilità: rapporto",
        "",
        f"- Sorgente: {sorgente}" + (f" · keyword: {r['keyword']}" if r["keyword"] else ""),
        f"- Parole: {r['parole']} · problemi: {r['problemi_totali']}",
        f"- Punteggio: **{r['punteggio']}/100** (indicativo)",
        "",
    ]
    if r["problemi"]:
        righe += ["## Problemi", "", "| Riga | Controllo | Giudizio | Sezione | Dettaglio | Estratto |", "|---|---|---|---|---|---|"]
        for p in r["problemi"]:
            celle = [str(p["riga"]), p["codice"], p["giudizio"] or "", p["sezione"], p["dettaglio"], p["estratto"]]
            righe.append("| " + " | ".join(c.replace("|", "\\|") for c in celle) + " |")
    else:
        righe.append("Nessun problema trovato.")
    if r["avvisi"]:
        righe += ["", "## Avvisi (senza penalità)", ""]
        righe += [f"- Riga {a['riga']} · {a['codice']}: {a['dettaglio']}" for a in r["avvisi"]]
    i = r["indicatori"]
    righe += [
        "",
        "## Indicatori",
        "",
        f"- Sezioni H2: {i['titoli_h2']} · parole medie per sezione: {i['parole_medie_per_h2']}",
        f"- H2 in forma di domanda: {i['h2_in_forma_di_domanda']} su {i['h2_senza_faq']} (FAQ esclusa) · indicatore, senza penalità",
        f"- Cifre ogni 100 parole: {i['cifre_ogni_100_parole']}",
        "- Sigle non sciolte: "
        + (", ".join(f"{x['sigla']} (riga {x['riga']})" for x in r["sigle_non_sciolte"]) or "nessuna")
        + " · indicatore, senza penalità",
        "",
    ]
    return "\n".join(righe)


def main(argomenti=None) -> int:
    parser = argparse.ArgumentParser(description="Citabilità di un articolo italiano per i motori generativi.")
    parser.add_argument("sorgente", help="file .md, .txt, .docx, .html oppure URL")
    parser.add_argument("--keyword", default=None, help="keyword principale dell’articolo")
    parser.add_argument("--json", action="store_true", help="rapporto in JSON")
    parser.add_argument("--soglie", default=None, help="file JSON con soglie personalizzate")
    parser.add_argument("--min-punteggio", type=int, default=None,
                        help="esce con 1 se il punteggio è sotto questa soglia")
    opzioni = parser.parse_args(argomenti)
    try:
        markdown = leggi(opzioni.sorgente)
        soglie = carica_soglie(opzioni.soglie) if opzioni.soglie else None
    except (OSError, ValueError) as errore:
        print(f"Errore nella lettura: {errore}", file=sys.stderr)
        return 2
    rapporto = analizza(markdown, opzioni.keyword, soglie)
    rapporto["sorgente"] = opzioni.sorgente
    if opzioni.json:
        print(json.dumps(rapporto, ensure_ascii=False, indent=2))
    else:
        print(in_markdown(rapporto, opzioni.sorgente))
    if opzioni.min_punteggio is not None and rapporto["punteggio"] < opzioni.min_punteggio:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
