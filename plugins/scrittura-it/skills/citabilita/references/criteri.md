# Criteri di citabilità

I motori generativi recuperano passaggi, non articoli interi. Un passaggio viene citato quando risponde da solo, con parole chiare e un dato verificabile. Ogni controllo dello script serve a questo.

## I controlli

| Sigla | Cosa controlla | Perché conta | Quando è un falso allarme |
|---|---|---|---|
| H1 | Un solo titolo H1 | Il titolo dice al motore di cosa parla la pagina | In un Word senza stili di titolo: chiedi all’utente quale riga è il titolo |
| SALTO | Nessun salto da H2 a H4 | La gerarchia aiuta a capire quale passaggio risponde a quale domanda | Mai: si corregge sempre |
| GENERICO | Titoli come «Introduzione», «Costi», «Conclusioni» | Un titolo generico non dice al motore quale domanda copre la sezione | In schede tecniche o pagine prodotto con struttura fissa |
| SENZA_ARGOMENTO | Titoli senza nessuna parola della keyword | La sezione, estratta da sola, perde l’argomento | Quando il titolo nomina un sinonimo o un’entità precisa |
| VUOTA | Titolo senza testo sotto | Nessun passaggio da citare | Mai |
| RISPOSTA | Prima frase oltre 40 parole, domanda, elenco in apertura | La risposta deve stare nelle prime righe | Definizioni tecniche lunghe ma complete |
| PREAMBOLO | «Prima di rispondere», «Vediamo», «Dipende» | Il passaggio citato sarebbe il preambolo, non la risposta | «Dipende» seguito subito dai criteri in una frase |
| ANAFORA | «Questo», «Ciò», «Tale» a inizio sezione | Estratto da solo, «questo» non rimanda a niente | Quando il nome segue subito («Questo modello di freno, il V-brake, …») |
| RIMANDO | «Come abbiamo visto», «più avanti», «di cui sopra» | Il motore non ha il resto dell’articolo | Rimandi con link a una pagina diversa |
| MISURA | Sezioni H2 sotto 60 o sopra 450 parole | Troppo corte non bastano come risposta; troppo lunghe mescolano più domande | FAQ, fonti e note sono escluse |
| PARAGRAFO | Paragrafi oltre 110 parole | Un paragrafo lungo diluisce la risposta | Citazioni lunghe e testi normativi |
| CIFRE | Cifre senza anno o senza fonte nella frase o in quella prima | Un dato senza periodo e fonte non è verificabile, e invecchia | Misure tecniche stabili (pressioni, dimensioni) |
| TITOLO_FINTO | Titolo scritto in grassetto, o paragrafo breve (fino a 15 parole) tutto in grassetto e senza punto (peso 1, giudizio «dubbio») | Per un motore non è un titolo: la sezione perde la domanda a cui risponde | Non si segnalano «Attenzione», «Nota», «Nota bene», «Importante» (lista `titolo_finto_eccezioni` in `soglie.json`) né le righe con i due punti. Vale solo per i file Markdown: nei Word e nelle pagine web il grassetto non arriva allo script |
| ANCORA | Link con testo «clicca qui», «leggi qui», «qui», «approfondisci», «scopri di più», «leggi di più», «questo articolo» | Il testo del link dice al motore e al lettore dove porta: «qui» non dice niente | Mai, salvo che «qui» sia dentro un testo più lungo («qui vicino al mercato»: non si segnala) |
| CONNETTIVO | La prima frase sotto un titolo comincia con «Inoltre», «Infatti», «Quindi», «Ma», «Perciò», «Dunque»… (peso 1, giudizio «dubbio») | Estratta da sola, la frase continua un discorso che il lettore non ha | «Anche», «Invece» e «Oppure» non sono nella lista: aprono spesso una frase che si regge da sola («Anche i bambini sotto i 12 anni possono iscriversi gratis.») |
| DIMOSTRATIVO | Un paragrafo (non il primo sotto un titolo, già coperto da ANAFORA) che apre con «Ciò», «Tale», «Esso» o «Questo permette / significa / dipende…» | Il paragrafo rimanda al precedente senza nominarlo; è un controllo debole (peso 1, giudizio «dubbio») | «Questo è», «Questa è», «Questi sono» e «Ciò che conta…» non si segnalano; «Questo» seguito subito dal nome neppure; il pronome è accettabile se il referente è nella frase prima |

## Avvisi, indicatori e punteggio

- **Avvisi senza penalità.** Se la pagina non ha una sezione «Domande frequenti» o la FAQ non chiude il testo (dopo possono stare solo «Fonti», «Note» e simili), il rapporto lo scrive sotto «Avvisi», con il codice FAQ, ma solo se il testo supera le 800 parole (`faq_avviso_min_parole` in `soglie.json`): un articolo breve può non averla. Non è un problema e non toglie punti.
- **Indicatore: H2 in forma di domanda.** Il rapporto riporta quanti H2 (FAQ esclusa) finiscono con il punto interrogativo. Un titolo-domanda aiuta il motore a legarlo a una domanda dell’utente, ma non è un obbligo: non c’è penalità.
- **Indicatore: sigle non sciolte.** Il rapporto elenca le sigle di 2-6 lettere maiuscole che alla prima occorrenza nel corpo non hanno una spiegazione («Gruppo Amatori Rosmarino (GAR)», «GAR, Gruppo Amatori Rosmarino»). Non è un problema e non toglie punti: la decide chi legge. Non sono elencate le sigle già nel titolo H1, quelle della lista `sigle_note` in `soglie.json` (aggiungi le tue), i numeri romani e i riferimenti normativi («DM 10/2020»). Una sigla dopo l’apostrofo di un articolo elisa («l’ISEE», «un’API») oggi non viene vista.
- **Giudizio.** Ogni problema ha il campo `giudizio`: «dubbio» per TITOLO_FINTO, CONNETTIVO e DIMOSTRATIVO (decidi leggendo il contesto), vuoto per gli altri.
- **Punteggio.** Parte da 100 e toglie il peso di ogni problema. Un singolo controllo non può togliere più di 12 punti (`tetto_penalita_per_controllo` in `soglie.json`): una pagina con trenta cifre senza fonte resta segnalata, ma il punteggio non crolla per un solo difetto ripetuto. Il rapporto JSON riporta `penalita` e `penalita_per_controllo`.

## Cifre

Lo script considera «cifre» le percentuali, gli importi in euro o dollari, i numeri con le migliaia separate dal punto e quelli seguiti da «mila», «milioni», «miliardi». Le misure semplici («3,5 bar», «200 chilometri») non contano.

## Come si scrive una buona prima frase

- Riprende il soggetto del titolo per esteso: «La catena della bicicletta va lubrificata…», non «Va lubrificata…».
- Dà la risposta in forma di fatto, con il numero se c’è.
- Sta entro le 40 parole. Le spiegazioni vengono dopo.

Esempio. Titolo: «Quanto spesso lubrificare la catena della bicicletta».
- Prima: «Prima di rispondere, bisogna capire che tipo di uso fai della bici, perché le variabili sono molte.»
- Dopo: «La catena della bicicletta va lubrificata ogni 200-300 chilometri, o dopo ogni uscita sotto la pioggia.»

## Come si cita una cifra

«Secondo [ente] ([titolo del documento], [anno]), [dato]», con il link alla fonte primaria. Se il dato riguarda un periodo diverso dall’anno di pubblicazione, indica il periodo: «nel 2024, secondo il rapporto pubblicato nel 2025».

## Liste da adattare

In `soglie.json`, oltre alle misure e al limite di parole dell’avviso FAQ: `heading_generici`, `anchor_generici` (testi di link da evitare), `connettivi_iniziali`, `titolo_finto_eccezioni`, `sigle_note` (sigle che non servono spiegare: aggiungi le tue) e le liste dei dimostrativi. Se un file `soglie-citabilita.json` sostituisce solo alcune voci, le altre restano quelle predefinite.

## Calibrare le soglie

1. Scegli 5 articoli tuoi che vengono già citati dai motori generativi o che consideri modelli, e 5 bozze non riviste.
2. Fai girare lo script su tutti e confronta i valori (prima frase, misura delle sezioni, paragrafi).
3. Metti le soglie tra i due gruppi in un file `soglie-citabilita.json` nel progetto (stessa struttura di `scripts/soglie.json`) e passalo con `--soglie`.
4. Annota la data e i testi usati, così la calibrazione si può ripetere.
