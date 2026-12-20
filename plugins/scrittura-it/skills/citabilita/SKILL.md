---
name: citabilita
description: "Controlla quanto un articolo in italiano è citabile dai motori generativi e dalle risposte AI (AI Overviews, ChatGPT, Perplexity, Claude), cioè GEO e AEO a livello di testo: risposta diretta sotto ogni titolo, sezioni che si capiscono da sole senza rimandi, titoli che nominano l’argomento, sezioni e paragrafi della misura giusta, cifre con anno e fonte. Funziona su Markdown, Word .docx e URL. Usala quando l’utente chiede un controllo GEO o AEO, la citabilità di un testo o come rendere un articolo più adatto alle risposte AI. Non usarla per audit tecnici del sito (robots.txt, dati strutturati, velocità) né per lo stile della scrittura."
argument-hint: "[file o URL] [keyword]"
model: sonnet
allowed-tools: Read, Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/citabilita.py" *)
---

# Citabilità per i motori generativi

Un motore generativo cita un passaggio quando risponde da solo a una domanda, con un dato verificabile. Questa skill controlla che ogni sezione dell’articolo sia un passaggio del genere.

## Procedura

1. **Sorgente e keyword.** Prendi file o URL da `$ARGUMENTS`. Chiedi la keyword principale solo se non si capisce dal titolo H1.
2. **Controllo.** Esegui:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/citabilita.py" "SORGENTE" --keyword "KEYWORD" --json
   ```
   Le soglie stanno in `${CLAUDE_SKILL_DIR}/scripts/soglie.json`. Se nella cartella del progetto c’è un file `soglie-citabilita.json`, passalo con `--soglie`.
3. **Giudizio.** Leggi le sezioni segnalate e scarta i falsi allarmi con i criteri di [references/criteri.md](references/criteri.md). Lo script non capisce il senso: una prima frase di 45 parole può essere una buona risposta, un titolo «Costi» può andare bene in una scheda tecnica. I problemi con `giudizio` «dubbio» (TITOLO_FINTO, CONNETTIVO, DIMOSTRATIVO) si decidono sempre leggendo il contesto.
4. **Controlli del modello.** Per ogni H2 verifica anche, leggendo:
   - che la prima frase risponda alla domanda implicita nel titolo;
   - che le entità (prodotti, enti, luoghi, persone) siano nominate per esteso almeno una volta nella sezione;
   - che le affermazioni verificabili abbiano un dato o una fonte.
5. **Rapporto.** Rispondi con:
   - punteggio dello script in una riga, con la precisazione che è indicativo;
   - gli «avvisi» (per esempio FAQ assente), l’indicatore degli H2 in forma di domanda e l’elenco delle sigle non sciolte in poche righe: non tolgono punti;
   - una tabella `Sezione | Problema | Proposta`, in ordine di testo, con la proposta già scritta (per esempio la nuova prima frase o il nuovo titolo);
   - le cifre senza fonte in un elenco a parte, con la richiesta all’utente di indicare la fonte.
6. **Riscrittura solo su richiesta.** Se l’utente la chiede: riscrivi titoli e prime frasi delle sezioni, togli i rimandi, dividi le sezioni troppo lunghe. Salva in un file nuovo con suffisso `-citabile`, rilancia lo script e riporta il punteggio prima e dopo.

## Regole

- **Mai inventare fonti, anni o dati.** Se una cifra non ha fonte, chiedila all’utente o proponi di cercare la fonte primaria; se non si trova, proponi di togliere la cifra.
- Una fonte primaria è l’ente o il documento che ha prodotto il dato, non l’articolo che lo riporta. Si cita con ente, titolo o descrizione, anno e link.
- Le proposte rispettano la lunghezza e il registro del testo.

## Limiti

- Lo script legge l’HTML della pagina senza eseguire JavaScript.
- Il controllo dei titoli finti (TITOLO_FINTO) vede il grassetto solo nei file Markdown, non in Word e HTML.
- Le tabelle non vengono controllate per le cifre: si presume che abbiano una colonna o una nota con la fonte.
- Le soglie sono valori iniziali, da calibrare sui propri testi (istruzioni in [references/criteri.md](references/criteri.md)).
