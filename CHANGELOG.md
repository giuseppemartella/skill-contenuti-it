# Registro delle modifiche

Il formato segue [Keep a Changelog](https://keepachangelog.com/it/1.1.0/) e le versioni seguono il [versionamento semantico](https://semver.org/lang/it/).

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
