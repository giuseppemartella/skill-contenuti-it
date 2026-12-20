#!/usr/bin/env python3
"""Trova gli schemi tipici della scrittura generata dall’AI in un testo italiano.

Uso:
    python3 naturale.py SORGENTE [--json] [--max-indice N]

SORGENTE può essere un file Markdown o di testo, un Word (.docx), un file HTML
o un URL. Lo script non modifica niente: produce un rapporto. Con --max-indice
esce con codice 1 se l’indice supera la soglia (utile negli hook e nei test).

Solo libreria standard di Python 3.9 o successivo.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from documento import blocchi, frasi, leggi, parole, pulisci  # noqa: E402
from schemi import CONNETTIVI_INIZIALI, MINUSCOLE_NEI_TITOLI, SCHEMI  # noqa: E402

VERSIONE = "0.1.0"
# Fasce dell’indice (punti ogni 1.000 parole). Valori iniziali, da calibrare
# sui propri testi: vedi references/regole.md.
FASCE = ((8.0, "basso"), (20.0, "medio"))

_COMPILATI = [(s, [re.compile(r, re.IGNORECASE) for r in s["regex"]]) for s in SCHEMI]
_VIRGOLETTE = re.compile(r"«[^»]{1,300}»|“[^”]{1,300}”|\"[^\"]{1,300}\"")


def _estratto(testo: str, inizio: int, fine: int, margine: int = 40) -> str:
    a, b = max(0, inizio - margine), min(len(testo), fine + margine)
    return ("…" if a else "") + testo[a:b].strip() + ("…" if b < len(testo) else "")


def _segnalazione(codice, nome, peso, giudizio, riga, estratto, consiglio):
    return {"id": codice, "nome": nome, "peso": peso, "giudizio": giudizio,
            "riga": riga, "estratto": estratto, "consiglio": consiglio}


def livello(indice: float) -> str:
    for soglia, nome in FASCE:
        if indice < soglia:
            return nome
    return "alto"


def analizza(markdown: str) -> dict:
    """Analizza un testo Markdown e restituisce il rapporto come dizionario."""
    tutti = [b for b in blocchi(markdown) if b.tipo in ("titolo", "paragrafo", "elenco", "tabella")]
    corpo = [b for b in tutti if b.tipo != "titolo"]
    titoli = [b for b in tutti if b.tipo == "titolo"]
    testo_corpo = " ".join(pulisci(b.testo) for b in corpo)
    n_parole = max(1, len(parole(testo_corpo)))
    segnalazioni = []

    # 1. Schemi con espressioni regolari. Le parole tra virgolette («…», “…”)
    # sono citazioni o esempi: non si segnalano.
    occupati: dict = {}
    for blocco in tutti:
        testo = pulisci(blocco.testo)
        citazioni = [(m.start(), m.end()) for m in _VIRGOLETTE.finditer(testo)]
        for schema, espressioni in _COMPILATI:
            spazi = occupati.setdefault((blocco.riga, schema["id"]), [])
            for espressione in espressioni:
                for trovato in espressione.finditer(testo):
                    if any(trovato.start() < f and trovato.end() > i for i, f in spazi):
                        continue
                    if any(i <= trovato.start() and trovato.end() <= f for i, f in citazioni):
                        continue
                    spazi.append((trovato.start(), trovato.end()))
                    segnalazioni.append(_segnalazione(
                        schema["id"], schema["nome"], schema["peso"], schema["giudizio"],
                        blocco.riga, _estratto(testo, trovato.start(), trovato.end()),
                        schema["consiglio"]))

    # Frasi del corpo, per i controlli che guardano la sequenza.
    frasi_corpo = []
    for blocco in corpo:
        if blocco.tipo == "tabella":
            continue
        for frase in frasi(pulisci(blocco.testo)):
            frasi_corpo.append((blocco, frase))

    # 2. Domanda retorica seguita dalla risposta («Il risultato? Un testo chiaro.»).
    for blocco in corpo:
        if blocco.tipo == "tabella":
            continue
        sequenza = frasi(pulisci(blocco.testo))
        for domanda, risposta in zip(sequenza, sequenza[1:]):
            if domanda.endswith("?") and len(parole(domanda)) <= 6 and not risposta.endswith("?"):
                segnalazioni.append(_segnalazione(
                    "DOMRET", "Domanda retorica con risposta immediata", 2, "certo",
                    blocco.riga, f"{domanda} {risposta[:60]}",
                    "Scrivi l’affermazione direttamente, senza la domanda di lancio."))

    # 3. Stesso connettivo all’inizio di tre o più frasi.
    aperture: dict = {}
    for blocco, frase in frasi_corpo:
        minuscola = frase.lower()
        for connettivo in CONNETTIVI_INIZIALI:
            if re.match(rf"{re.escape(connettivo)}\b", minuscola):
                aperture.setdefault(connettivo.replace("’", "'"), []).append(blocco.riga)
                break
    for connettivo, righe in aperture.items():
        if len(righe) >= 3:
            segnalazioni.append(_segnalazione(
                "INIZI", "Stesso connettivo a inizio frase", len(righe) - 2, "certo",
                righe[0], f"«{connettivo.capitalize()}» apre {len(righe)} frasi (righe {', '.join(map(str, righe))})",
                "Togli il connettivo dove la frase regge da sola; varia gli altri."))

    # 4. Titoli con le maiuscole all’inglese.
    for blocco in titoli:
        voci = re.findall(r"[^\W\d_]+", pulisci(blocco.testo))
        candidate = [v for v in voci[1:] if v.lower() not in MINUSCOLE_NEI_TITOLI and not v.isupper()]
        if len(candidate) >= 2 and sum(v[0].isupper() for v in candidate) / len(candidate) >= 0.6:
            segnalazioni.append(_segnalazione(
                "MAIUSC", "Titolo con le maiuscole all’inglese", 1, "certo", blocco.riga,
                pulisci(blocco.testo),
                "In italiano solo la prima parola e i nomi propri vanno in maiuscolo."))

    # 5. Elenchi con l’etichetta in grassetto e i due punti.
    etichettate = [b for b in corpo if b.tipo == "elenco"
                   and re.match(r"\s*\*\*[^*]{1,60}?(?::\*\*|\*\*\s*:)", b.testo)]
    if len(etichettate) >= 3:
        segnalazioni.append(_segnalazione(
            "ELENCHI", "Elenco con etichette in grassetto e due punti", 2, "dubbio",
            etichettate[0].riga, f"{len(etichettate)} voci del tipo «**Etichetta:** testo»",
            "Se le voci sono frasi brevi, scrivile come paragrafo o come elenco semplice."))

    # 6. Indicatori di densità.
    trattini = testo_corpo.count("—") + len(re.findall(r"\s–\s", testo_corpo))
    esclamativi = sum(pulisci(b.testo).count("!") for b in corpo)
    grassetti = sum(len(re.findall(r"\*\*[^*]+\*\*", b.testo)) for b in corpo)
    trattini_mille = trattini / n_parole * 1000
    grassetti_mille = grassetti / n_parole * 1000
    if trattini_mille > 4:
        riga = next((b.riga for b in corpo if "—" in b.testo or " – " in b.testo), 1)
        segnalazioni.append(_segnalazione(
            "TRATT", "Lineette in eccesso", 1, "dubbio", riga,
            f"{trattini} lineette ({trattini_mille:.1f} ogni 1.000 parole)",
            "Usa virgole, due punti o parentesi; tieni la lineetta per pochi incisi."))
    if esclamativi >= 2 and esclamativi > n_parole / 300:
        riga = next((b.riga for b in corpo if "!" in b.testo), 1)
        segnalazioni.append(_segnalazione(
            "ESCL", "Punti esclamativi in eccesso", 1, "certo", riga,
            f"{esclamativi} punti esclamativi su {n_parole} parole",
            "Togli l’enfasi: il contenuto deve bastare."))
    if grassetti_mille > 10:
        segnalazioni.append(_segnalazione(
            "GRASS", "Grassetti in eccesso", 1, "dubbio", corpo[0].riga if corpo else 1,
            f"{grassetti} grassetti ({grassetti_mille:.1f} ogni 1.000 parole)",
            "Tieni il grassetto per pochi concetti chiave, non per ogni frase."))

    # 7. Ritmo: frasi tutte della stessa lunghezza.
    lunghezze = [len(parole(f)) for b, f in frasi_corpo if b.tipo == "paragrafo" and len(parole(f)) >= 3]
    variazione = None
    if len(lunghezze) >= 10:
        media = statistics.mean(lunghezze)
        variazione = statistics.pstdev(lunghezze) / media if media else 0.0
        if variazione < 0.25:
            segnalazioni.append(_segnalazione(
                "RITMO", "Ritmo uniforme", 2, "dubbio", corpo[0].riga,
                f"{len(lunghezze)} frasi, media {media:.0f} parole, variazione {variazione:.2f}",
                "Alterna frasi brevi e lunghe; spezza le frasi costruite tutte allo stesso modo."))

    segnalazioni.sort(key=lambda s: (s["riga"], s["id"]))
    punti = sum(s["peso"] for s in segnalazioni)
    indice = round(punti / n_parole * 1000, 1)
    conteggi: dict = {}
    for s in segnalazioni:
        conteggi[s["id"]] = conteggi.get(s["id"], 0) + 1
    return {
        "versione": VERSIONE,
        "parole": n_parole,
        "segnalazioni_totali": len(segnalazioni),
        "punti": punti,
        "indice": indice,
        "livello": livello(indice),
        "conteggi": conteggi,
        "indicatori": {
            "frasi": len(frasi_corpo),
            "lunghezza_media_frasi": round(statistics.mean(lunghezze), 1) if lunghezze else None,
            "variazione_lunghezza": round(variazione, 2) if variazione is not None else None,
            "lineette_ogni_mille": round(trattini_mille, 1),
            "esclamativi": esclamativi,
            "grassetti_ogni_mille": round(grassetti_mille, 1),
        },
        "segnalazioni": segnalazioni,
    }


def in_markdown(rapporto: dict, sorgente: str) -> str:
    r = rapporto
    righe = [
        "# Scrittura naturale: rapporto",
        "",
        f"- Sorgente: {sorgente}",
        f"- Parole: {r['parole']} · segnalazioni: {r['segnalazioni_totali']}",
        f"- Indice: **{r['indice']}** punti ogni 1.000 parole · livello **{r['livello']}** (indicativo)",
        "",
    ]
    if r["conteggi"]:
        righe += ["## Schemi trovati", "", "| Schema | Occorrenze |", "|---|---|"]
        nomi = {s["id"]: s["nome"] for s in r["segnalazioni"]}
        for codice, quante in sorted(r["conteggi"].items(), key=lambda v: -v[1]):
            righe.append(f"| {codice} · {nomi[codice]} | {quante} |")
        righe += ["", "## Segnalazioni", "", "| Riga | Schema | Giudizio | Estratto |", "|---|---|---|---|"]
        for s in r["segnalazioni"]:
            estratto = s["estratto"].replace("|", "\\|")
            righe.append(f"| {s['riga']} | {s['id']} | {s['giudizio']} | {estratto} |")
    else:
        righe.append("Nessuno schema trovato.")
    i = r["indicatori"]
    righe += [
        "",
        "## Indicatori",
        "",
        f"- Frasi: {i['frasi']} · lunghezza media: {i['lunghezza_media_frasi']} parole · variazione: {i['variazione_lunghezza']}",
        f"- Lineette ogni 1.000 parole: {i['lineette_ogni_mille']} · punti esclamativi: {i['esclamativi']} · grassetti ogni 1.000 parole: {i['grassetti_ogni_mille']}",
        "",
    ]
    return "\n".join(righe)


def main(argomenti=None) -> int:
    parser = argparse.ArgumentParser(description="Schemi della scrittura AI in un testo italiano.")
    parser.add_argument("sorgente", help="file .md, .txt, .docx, .html oppure URL")
    parser.add_argument("--json", action="store_true", help="rapporto in JSON")
    parser.add_argument("--max-indice", type=float, default=None,
                        help="esce con 1 se l’indice supera questa soglia")
    opzioni = parser.parse_args(argomenti)
    try:
        markdown = leggi(opzioni.sorgente)
    except (OSError, ValueError) as errore:
        print(f"Errore nella lettura di {opzioni.sorgente}: {errore}", file=sys.stderr)
        return 2
    rapporto = analizza(markdown)
    rapporto["sorgente"] = opzioni.sorgente
    if opzioni.json:
        print(json.dumps(rapporto, ensure_ascii=False, indent=2))
    else:
        print(in_markdown(rapporto, opzioni.sorgente))
    if opzioni.max_indice is not None and rapporto["indice"] > opzioni.max_indice:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
