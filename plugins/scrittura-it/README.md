# scrittura-it

Tre skill per testi in italiano: scrittura naturale, citabilità per i motori generativi, stesura di articoli SEO e GEO. Versione 0.2.0.

## Installazione

```
/plugin install scrittura-it --marketplace giuseppemartella/skill-contenuti-it
```

Oppure, dal terminale: `claude plugin marketplace add giuseppemartella/skill-contenuti-it` e poi `claude plugin install scrittura-it@martella-skill`.

## scrittura-naturale

Trova gli schemi tipici della scrittura AI e propone riscritture senza applicarle. Riscrive il file solo su richiesta, in una copia con suffisso `-naturale`.

- Schemi e controlli: 23, descritti in [skills/scrittura-naturale/references/regole.md](skills/scrittura-naturale/references/regole.md).
- Per aggiungerne uno: una voce in `scripts/schemi.py`. Ogni espressione deve avere un esempio che la trovi (`esempio` o `esempi_extra`): i test lo controllano per ognuna.
- Indicatori senza punti, fuori dall’indice: frasi oltre 30 parole, contate separando le parole con gli spazi (soglia in `scripts/soglie.json`; le fasce dell’indice stanno nel codice) e, con `--apostrofi`, apostrofi dritti.
- Modello: Sonnet.

## citabilita

Controlla che ogni sezione di un articolo sia un passaggio citabile: risposta diretta, nessun rimando, titolo con l’argomento, misura giusta, cifre con anno e fonte. Non inventa fonti: le chiede.

- Controlli: 16, più un avviso (FAQ in chiusura, per i testi sopra le 800 parole) e due indicatori (H2 in forma di domanda, sigle non sciolte), tutti senza penalità, descritti in [skills/citabilita/references/criteri.md](skills/citabilita/references/criteri.md).
- Soglie in `scripts/soglie.json`; un file `soglie-citabilita.json` nel progetto le sostituisce.
- Modello: Sonnet.

## stesura-seo-geo

Dalla keyword all’articolo in cinque fasi: impostazioni, ricerca con tetto (6 ricerche, 5 pagine), brief e scaletta da approvare, stesura, controlli con le altre due skill, consegna in Markdown con un rapporto.

- Si ferma sempre dopo la scaletta e aspetta l’approvazione.
- Un file `profilo-stile.md` nel progetto cambia registro, lunghezza, metadati e link interni (modello in [skills/stesura-seo-geo/references/profilo-stile-esempio.md](skills/stesura-seo-geo/references/profilo-stile-esempio.md)).
- Modello: Opus. Si può cambiare nel frontmatter di `SKILL.md`.
- Costo medio per articolo: da misurare.

## Casi di prova

In `evals/`, dodici casi per `claude plugin eval`: per ogni skill tre richieste in cui deve attivarsi e una in cui non deve. I casi `rapido` non usano la ricerca web; i casi `costoso` sì.

```bash
claude plugin eval . --tag rapido --allow-tools Write "Bash(python3 *)"
claude plugin eval . --tag costoso --allow-tools Write WebSearch WebFetch "Bash(python3 *)" --max-cost-usd 10
```

## Risultati delle prove

| Data | Modello | Casi | Con il plugin | Senza | Differenza | Costo |
|---|---|---|---|---|---|---|
| da fare | | | | | | |
