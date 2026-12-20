# Registro delle modifiche

Il formato segue [Keep a Changelog](https://keepachangelog.com/it/1.1.0/) e le versioni seguono il [versionamento semantico](https://semver.org/lang/it/).

## [0.2.0] - 2026-12-20

**Soglie e fasce restano i valori iniziali della 0.1.0, non calibrate:** non avevo un gruppo di testi adatto al confronto. La calibrazione su testi scritti a mano è rimandata a una versione successiva. Gli indici e i punteggi di questa versione sono quindi indicativi.

### Aggiunto

`scrittura-naturale` (da 18 a 23 schemi e controlli):
- Schemi nuovi: `PROMO` (promesse enfatiche: «imperdibile», «strepitoso», «risultati garantiti», «eliminare tutti gli errori»), `GERGO` (gergo aziendale vuoto), `ANNUN` (annunci del contenuto o della tabella), `APEFF` (aperture a effetto).
- Controllo nuovo: `GRASSAP` (paragrafi che aprono in grassetto, solo Markdown).
- Schemi estesi: `PASS` («in questa guida vedremo», «passiamo a vedere»), `CONTR` («non … bensì»), `AGG` («radicalmente», «enormemente»), `VAGO` («molte / diverse / numerose / tante analisi» solo se seguite da «mostrano», «dimostrano», «confermano», «indicano» o «suggeriscono»; «gli esperti dicono / sostengono»), `INIZI` («in pratica» e «in altre parole» tra i connettivi ripetuti).
- Eccezioni per singola espressione (campo `eccezioni` in `schemi.py`): «valore aggiunto» non scatta se nel paragrafo ci sono «IVA» o «imposta».
- Indicatori senza punti, fuori dall’indice: frasi lunghe (soglia in `scripts/soglie.json`, opzione `--soglie`; le parole si contano separando il testo con gli spazi) e apostrofi dritti (opzione `--apostrofi`, spenta di default).
- Campo `esempi_extra` nelle voci di `schemi.py`: ogni espressione di ogni schema ha un esempio che la trova, e un test lo controlla per ognuna.

`citabilita` (da 12 a 16 controlli):
- Controlli nuovi: `TITOLO_FINTO` (titolo in grassetto al posto dello stile di titolo; peso 1, giudizio «dubbio»; non scatta su «Attenzione», «Nota», «Nota bene», «Importante» né sulle righe con i due punti; solo Markdown), `ANCORA` (testo del link generico), `CONNETTIVO` (sezione che si apre con «Inoltre», «Infatti», «Quindi», «Ma»…; peso 1, giudizio «dubbio»), `DIMOSTRATIVO` (paragrafo che apre con «Ciò», «Tale», «Esso» o «Questo permette / significa…»; peso 1, giudizio «dubbio»; non scatta su «Questo è», «Questi sono», «Ciò che»).
- `RIMANDO` riconosce anche «vedi sopra».
- Indicatore senza penalità: sigle non sciolte alla prima occorrenza, con l’elenco nel rapporto (lista delle sigle note in `soglie.json`).
- Avviso senza penalità: FAQ assente o non in chiusura, solo oltre le 800 parole (`faq_avviso_min_parole`).
- Indicatore senza penalità: H2 in forma di domanda.
- Campo `giudizio` nei problemi; chiavi `avvisi`, `sigle_non_sciolte`, `penalita` e `penalita_per_controllo` nel rapporto JSON.

Test e documentazione:
- 156 test automatici (erano 43), su temi neutri e senza testi di clienti.
- `tests/testi/frasi-normali.md`: frasi di italiano normale che nessun controllo deve segnalare con giudizio «certo» né penalizzare. Le segnalazioni «dubbio» che restano sono elencate nel test.
- `regole.md`, `criteri.md`, le due SKILL e i README aggiornati.

### Modificato
- Il punteggio di `citabilita` toglie al massimo 12 punti per controllo (`tetto_penalita_per_controllo`): i punteggi della 0.1.0 non sono confrontabili con quelli di questa versione.

### Limiti noti
- Le fasce dell’indice di `scrittura-naturale` stanno nel codice (`FASCE` in `naturale.py`), non in `soglie.json`.
- Le frasi lunghe si contano separando le parole con gli spazi: un numero o un trattino isolato conta come una parola.
- Nell’indicatore delle sigle una sigla dopo l’apostrofo di un articolo elisa («l’ISEE», «un’API») non viene vista.

### Da fare prima della 1.0
- Calibrare le soglie di `citabilita` e le fasce di `scrittura-naturale` su testi scritti a mano.
- Misurare il costo medio di un articolo con `stesura-seo-geo` e riportarlo nel README.

## [0.1.0] - 2026-12-19

### Aggiunto
- Plugin `scrittura-it` con tre skill: `scrittura-naturale`, `citabilita`, `stesura-seo-geo`.
- Script in Python, solo libreria standard, che leggono Markdown, Word (.docx), HTML e URL.
- 43 test automatici sugli script e sulla coerenza del repository, eseguiti a ogni push.
- 12 casi di prova per `claude plugin eval`: tre per skill più uno in cui la skill non deve attivarsi.
- Controllo di esportazione con elenco privato delle parole vietate e hook prima del push.

### Da fare prima della 1.0
- Calibrare le soglie di `citabilita` e le fasce di `scrittura-naturale` su testi reali.
- Misurare il costo medio di un articolo con `stesura-seo-geo` e riportarlo nel README.
