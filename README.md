# Skill per contenuti in italiano

[![Test](https://github.com/giuseppemartella/skill-contenuti-it/actions/workflows/test.yml/badge.svg)](https://github.com/giuseppemartella/skill-contenuti-it/actions/workflows/test.yml)
![Licenza MIT](https://img.shields.io/badge/licenza-MIT-blue)

Skill per Claude Code che aiutano a scrivere e rivedere testi in italiano per Google e per i motori generativi (SEO, GEO e AEO). Gli strumenti di questo tipo sono quasi tutti pensati per l’inglese: queste regole partono dall’italiano.

*[English version](README.en.md)*

## Cosa contiene

Il repository è un marketplace di plugin. Per ora contiene un plugin, **scrittura-it**, con tre skill:

| Skill | Cosa fa | Comando |
|---|---|---|
| **scrittura-naturale** | Trova gli schemi tipici della scrittura AI in italiano (contrapposizione «non è X, ma Y», aperture sul «mondo di oggi», formule di passaggio, calchi, promesse enfatiche, ritmo uniforme) e propone riscritture | `/scrittura-it:scrittura-naturale testo.md` |
| **citabilita** | Controlla se un articolo è citabile dai motori generativi: risposta diretta sotto ogni titolo, sezioni autonome, titoli con l’argomento, link con testo descrittivo, elenco delle sigle da spiegare, cifre con anno e fonte | `/scrittura-it:citabilita https://…` |
| **stesura-seo-geo** | Dalla keyword all’articolo: ricerca con tetto, brief e scaletta da approvare, stesura, controlli finali con le altre due skill | `/scrittura-it:stesura-seo-geo "keyword"` |

Le skill si attivano anche da sole, quando la richiesta corrisponde («rendi più naturale questo testo», «è citabile per ChatGPT?», «scrivimi un articolo su…»).

## Installazione

Serve Claude Code. Dal terminale:

```bash
claude plugin marketplace add giuseppemartella/skill-contenuti-it
claude plugin install scrittura-it@martella-skill
```

Oppure da una sessione di Claude Code:

```
/plugin marketplace add giuseppemartella/skill-contenuti-it
/plugin install scrittura-it@martella-skill
```

Gli script usano solo la libreria standard di Python 3.9 o successivo: niente da installare. Il plugin aggiunge circa 500 token al contesto di ogni sessione (le descrizioni delle tre skill); il resto si carica solo quando una skill si attiva.

## Esempio

Testo di partenza:

> Nel panorama urbano di oggi, scegliere la bicicletta giusta non è solo una questione di estetica, ma un vero e proprio investimento sulla qualità della vita. Ma c’è di più: la bici gioca un ruolo fondamentale nella mobilità sostenibile.

Estratto del rapporto di `scrittura-naturale`:

| Riga | Schema | Giudizio | Estratto |
|---|---|---|---|
| 3 | APERT | certo | Nel panorama urbano di oggi, scegliere la bicicletta giusta… |
| 3 | CONTR | dubbio | …non è solo una questione di estetica, ma un vero e proprio investimento… |
| 3 | PASS | certo | …Ma c’è di più: la bici gioca un ruolo fondamentale… |
| 3 | CALCHI | dubbio | …la bici gioca un ruolo fondamentale… |

Proposta, con lo stesso contenuto:

> La bicicletta giusta rende più comodi gli spostamenti in città e riduce l’uso dell’auto.

## Come funziona

Ogni skill divide il lavoro in due parti:

- **uno script** fa i controlli meccanici (espressioni regolari, conteggi, struttura dei titoli) e produce un rapporto in Markdown o JSON;
- **il modello** giudica i casi dubbi, fa i controlli che uno script non può fare (triadi, chiusure morali, risposta che non risponde) e scrive le proposte.

Gli script si usano anche senza Claude:

```bash
python3 plugins/scrittura-it/skills/scrittura-naturale/scripts/naturale.py articolo.md
python3 plugins/scrittura-it/skills/citabilita/scripts/citabilita.py articolo.docx --keyword "manutenzione bicicletta"
```

Leggono Markdown, testo, Word (.docx), HTML e URL.

## Qualità

- **Test automatici** sugli script e sulla coerenza del repository, a ogni push, con Python 3.11 e 3.13: `python3 -m unittest discover -s tests -v`.
- **Casi di prova** per `claude plugin eval`: per ogni skill tre richieste in cui deve attivarsi e una in cui non deve, con criteri di giudizio scritti prima. Dalla cartella del plugin:
  ```bash
  claude plugin eval . --tag rapido --allow-tools Write "Bash(python3 *)"
  ```
  I casi con il tag `costoso` usano anche la ricerca web e costano di più.
- **Controllo di esportazione** prima di ogni push, per non pubblicare per errore nomi, percorsi o credenziali.

## Limiti

- Gli indici e i punteggi sono indicativi: misurano schemi e struttura, non dicono chi ha scritto un testo né garantiscono una citazione.
- Le soglie e le fasce sono valori iniziali, da calibrare sui propri testi (istruzioni in `references/` di ogni skill). Le fasce dell’indice di `scrittura-naturale` stanno nel codice (`FASCE` in `naturale.py`), non nel file delle soglie; le frasi lunghe si contano separando le parole con gli spazi. Nella 0.2.0 non sono state calibrate, perché non avevo un gruppo di testi adatto al confronto.
- Le pagine web vengono lette dall’HTML, senza eseguire JavaScript.
- `stesura-seo-geo` usa la ricerca web e il modello Opus: costa più delle altre due. Il costo medio per articolo sarà indicato qui dopo le prime misure.

## Licenza

[MIT](LICENSE). Puoi usare, modificare e ridistribuire le skill, anche per lavoro.

## Autore

Giuseppe Martella, SEO content writer e formatore. Scrivo e rivedo contenuti per siti con attenzione a SEO, GEO e AEO, e insegno a usare l’AI nella scrittura e nei processi di lavoro.

[giuseppemartella.it](https://giuseppemartella.it) · [LinkedIn](https://www.linkedin.com/in/giuseppe-martella-seo-copywriter/)

Per audit dei contenuti, installazione delle skill in un team, formazione o configurazioni su misura per un settore, scrivimi dal sito.
