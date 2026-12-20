---
name: scrittura-naturale
description: "Controlla un testo in italiano (Markdown, Word .docx o pagina web) e trova gli schemi tipici della scrittura generata dall’AI, come la contrapposizione «non è X, ma Y», le aperture sul «mondo di oggi», le formule di passaggio, i connettivi vuoti, gli aggettivi di riempimento, le domande retoriche e il ritmo uniforme; propone riscritture senza applicarle. Usala quando l’utente chiede di rendere un testo più naturale, di togliere il tono da AI o di controllare lo stile di un testo italiano prima di consegnarlo o pubblicarlo. Non usarla per testi in altre lingue né per la sola correzione di refusi."
argument-hint: "[file o URL]"
model: sonnet
allowed-tools: Read, Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/naturale.py" *)
---

# Scrittura naturale

Trova i tic della scrittura AI in un testo italiano. Lo script fa il lavoro meccanico; tu giudichi i casi dubbi e proponi le riscritture.

## Procedura

1. **Sorgente.** Usa `$ARGUMENTS` se c’è; altrimenti chiedi il file (Markdown, testo, .docx) o l’URL. Se l’utente incolla il testo in chat, salvalo in un file temporaneo `.md` nella cartella corrente.
2. **Scansione.** Esegui:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/naturale.py" "SORGENTE" --json
   ```
   Lo script usa solo la libreria standard di Python 3.9 o successivo e non modifica il file. Se l’utente scrive con l’apostrofo tipografico (’) e lo chiede, aggiungi `--apostrofi`: conta gli apostrofi dritti come indicatore a parte, fuori dall’indice. Il rapporto riporta anche, senza punti, le frasi oltre la soglia di `scripts/soglie.json` (30 parole): proponi di spezzarle solo se la lettura ne soffre.
3. **Giudizio.** Per ogni segnalazione:
   - `certo`: va riscritta, salvo che stia in una citazione o in un nome proprio;
   - `dubbio`: decidi leggendo il contesto con [references/regole.md](references/regole.md). Una sola occorrenza in un testo lungo spesso è legittima; conta la frequenza.
4. **Controlli che lo script non fa.** Leggi il testo e applica la sezione «Controlli del modello» di [references/regole.md](references/regole.md): triadi di aggettivi, chiusure morali, entusiasmo di maniera, ripetizione meccanica della keyword, paragrafi che ripetono il titolo.
5. **Rapporto.** Rispondi con:
   - indice e livello dello script, in una riga;
   - una tabella `Riga | Schema | Testo | Proposta`, solo per le segnalazioni che confermi, in ordine di riga;
   - le segnalazioni scartate in una riga sola, con il motivo;
   - al massimo tre osservazioni sul testo nel suo insieme.
6. **Riscrittura solo su richiesta.** Non modificare il file se l’utente non lo chiede. Quando lo chiede: lascia invariati significato, dati, link e lunghezza (più o meno 10%), salva in un file nuovo con suffisso `-naturale`, rilancia lo script sul file nuovo e riporta l’indice prima e dopo.

## Regole per le proposte

- Riscrivi la frase, non solo la parola: sostituire «fondamentale» con «essenziale» non risolve niente.
- Preferisci il verbo concreto e il soggetto esplicito.
- Togli invece di sostituire quando la formula non porta informazione («È importante sottolineare che»).
- Non introdurre fatti, dati o fonti nuovi.
- Rispetta il registro del testo (tu, voi, impersonale) e le scelte del brand.

## Limiti

- L’indice misura la densità degli schemi, non dice chi ha scritto il testo: un testo umano può avere un indice alto e un testo generato un indice basso.
- Le pagine web vengono lette dall’HTML: i contenuti caricati con JavaScript non arrivano allo script.
- Il grassetto arriva allo script solo dai file Markdown: GRASS e GRASSAP non vedono quello dei Word e delle pagine web.
- Le fasce dell’indice sono valori iniziali, da calibrare sui propri testi. Stanno nel codice (`FASCE` in `scripts/naturale.py`), non in `soglie.json`.
- Le frasi lunghe si contano separando le parole con gli spazi: un numero o un trattino isolato conta come una parola.
