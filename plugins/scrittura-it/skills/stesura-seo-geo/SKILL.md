---
name: stesura-seo-geo
description: "Scrive un articolo in italiano ottimizzato per Google e per i motori generativi (SEO, GEO e AEO) partendo da una keyword. Fa una ricerca con un tetto di consultazioni, analizza i primi risultati, prepara brief e scaletta da approvare, poi scrive con risposta diretta sotto ogni titolo, dati con anno e fonte primaria, FAQ e sintesi iniziale, e chiude con i controlli di scrittura naturale e citabilità. Usala quando l’utente chiede di scrivere un articolo, un post per il blog o una guida a partire da una keyword o da un argomento. Non usarla per rivedere un testo esistente né per testi brevi come post social, newsletter o schede prodotto."
argument-hint: "[keyword principale]"
model: opus
allowed-tools: Read, Write, WebSearch, WebFetch, Bash(python3 "${CLAUDE_SKILL_DIR}/../scrittura-naturale/scripts/naturale.py" *), Bash(python3 "${CLAUDE_SKILL_DIR}/../citabilita/scripts/citabilita.py" *)
---

# Stesura SEO e GEO

Dalla keyword all’articolo, in cinque fasi. La fase 2 si ferma sempre per l’approvazione.

## Fase 0 · Impostazioni

- Keyword principale: `$ARGUMENTS`. Se manca, chiedila.
- Se nella cartella del progetto c’è `profilo-stile.md`, leggilo: prevale sui valori predefiniti. Modello in [references/profilo-stile-esempio.md](references/profilo-stile-esempio.md).
- Valori predefiniti: 1.200-1.800 parole, registro del «tu», title fino a 60 caratteri, meta description tra 140 e 155 caratteri, file Markdown.
- Chiedi in **un solo messaggio** solo quello che manca e non si deduce: pubblico, obiettivo dell’articolo (informare, portare a un servizio), link interni da inserire. Se l’utente non risponde, procedi con i valori predefiniti e scrivilo nel brief.

## Fase 1 · Ricerca, con tetti fissi

- Al massimo **6 ricerche** e **5 pagine lette** in tutto. Se servono di più, fermati e chiedi.
- Leggi i primi risultati organici per la keyword: annota titoli H2 ricorrenti, domande coperte, dati citati, lacune.
- Per ogni dato risali alla **fonte primaria** (ente, istituto, documento ufficiale) e annota ente, titolo, anno e URL. Un articolo che riporta un dato non è la fonte. Se la fonte primaria non si trova, il dato non entra.
- Se è collegato uno strumento per le keyword (per esempio un connettore SEO), usalo per volumi e keyword correlate; altrimenti salta questo punto.

## Fase 2 · Brief e scaletta, poi STOP

Prepara il brief con il modello di [references/brief-modello.md](references/brief-modello.md): intento di ricerca, pubblico, angolo distintivo rispetto ai concorrenti, scaletta (H1, H2, H3) con la risposta prevista per ogni H2 in una riga, dati e fonti, link interni ed esterni, domande per le FAQ.

**Fermati e chiedi l’approvazione di scaletta e link.** Non scrivere l’articolo prima del via libera esplicito. Applica le modifiche richieste e mostra di nuovo solo le parti cambiate.

## Fase 3 · Stesura

Segui [references/regole-stesura.md](references/regole-stesura.md). In breve:

- un solo H1 con la keyword; sotto, un blocco «In breve» di 2-4 frasi che risponde alla domanda principale;
- sotto ogni H2, una prima frase che risponde da sola, entro 40 parole, con il soggetto per esteso;
- ogni sezione si capisce senza le altre: niente «come abbiamo visto», niente «questo» a inizio sezione;
- titoli che nominano l’argomento, non etichette come «Costi» o «Conclusioni»;
- ogni cifra con anno e fonte nella stessa frase o in quella prima, con il link alla fonte primaria;
- FAQ da 3 a 5 domande reali, con risposte da 40 a 80 parole;
- l’ultima sezione dà un’azione o un criterio, non un riassunto.

Salva in `SLUG.md` nella cartella corrente, con lo slug ricavato dalla keyword (minuscole, trattini, senza articoli).

## Fase 4 · Controlli

Esegui i due script e correggi finché non restano segnalazioni `certo` né problemi di tipo RISPOSTA, RIMANDO, CIFRE o VUOTA:

```bash
python3 "${CLAUDE_SKILL_DIR}/../scrittura-naturale/scripts/naturale.py" SLUG.md
python3 "${CLAUDE_SKILL_DIR}/../citabilita/scripts/citabilita.py" SLUG.md --keyword "KEYWORD"
```

Al massimo **due giri** di correzione; poi riporta quello che resta. Se gli script non ci sono (skill copiata da sola), usa [references/controlli-manuali.md](references/controlli-manuali.md).

## Fase 5 · Consegna

Crea `SLUG-rapporto.md` con: title e meta description con il numero di caratteri, keyword correlate usate, fonti (ente, titolo, anno, URL), esito dei controlli prima e dopo, punti che chiedono una verifica umana (dati recenti, affermazioni delicate). In chat: due righe di sintesi e i nomi dei due file.

Se l’utente vuole un Word e `pandoc` è installato: `pandoc SLUG.md -o SLUG.docx`.

## Cosa non fare

- Non inventare dati, citazioni, nomi di esperti, prezzi o date.
- Non superare i tetti di ricerca senza chiedere.
- Non pubblicare né caricare niente: la skill produce solo file locali.
- Non scrivere prima dell’approvazione della scaletta, anche se l’utente sembra avere fretta: chiedi conferma con una riga.
