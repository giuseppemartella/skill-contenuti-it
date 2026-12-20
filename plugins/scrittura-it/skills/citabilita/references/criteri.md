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

## Calibrare le soglie

1. Scegli 5 articoli tuoi che vengono già citati dai motori generativi o che consideri modelli, e 5 bozze non riviste.
2. Fai girare lo script su tutti e confronta i valori (prima frase, misura delle sezioni, paragrafi).
3. Metti le soglie tra i due gruppi in un file `soglie-citabilita.json` nel progetto (stessa struttura di `scripts/soglie.json`) e passalo con `--soglie`.
4. Annota la data e i testi usati, così la calibrazione si può ripetere.
