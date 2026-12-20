# Regole di scrittura naturale

Ogni schema ha una sigla, che compare nel rapporto dello script. Per ognuno: che cosa cerca, quando è legittimo, un esempio prima e dopo.

## Schemi cercati dallo script

### CONTR · Contrapposizione «non è X, ma Y»
Nega una cosa che nessuno sosteneva per far sembrare più forte l’affermazione vera.
- Legittima quando il lettore crede davvero X (per esempio una convinzione diffusa da correggere).
- Prima: «La manutenzione non è solo una questione di estetica, ma un investimento sulla sicurezza.»
- Dopo: «Una bici con freni regolati si ferma in meno spazio.»

### APERT · Apertura sul «mondo di oggi»
Frasi d’ingresso che potrebbero aprire qualsiasi articolo: «Nel panorama digitale di oggi», «Al giorno d’oggi», «Nell’era dell’intelligenza artificiale».
- Quasi mai legittima. Si toglie e si comincia dalla risposta.

### PASS · Formula di passaggio
«Ma c’è di più», «Ed è qui che entra in gioco», «Vediamo insieme», «Andiamo a scoprire», «In questo articolo vedremo».
- Il titolo successivo fa già il passaggio: la formula si toglie.

### CONN · Premessa vuota
«È importante sottolineare che», «Va detto che», «Vale la pena ricordare», «In definitiva», «A tal proposito».
- Si toglie la premessa e resta l’affermazione. Se l’affermazione senza premessa sembra debole, il problema è l’affermazione.

### AGG · Aggettivo di riempimento
«Fondamentale», «cruciale», «essenziale», «imprescindibile», «un vero e proprio», «a 360 gradi», «vasta gamma», «perfetto per», «assolutamente».
- Una occorrenza ogni tanto è normale. Diventa un tic quando compare in quasi ogni paragrafo.
- Prima: «Il casco è fondamentale.» Dopo: «Il casco riduce le ferite alla testa nelle cadute.» (con la fonte, se è un dato).

### METAF · Metafora logora
«Viaggio alla scoperta», «tassello», «chiave di volta», «pilastro», «bussola», «linfa vitale», «immergersi», «universo di», «fare la differenza», «il segreto è».
- Si dice la cosa alla lettera: quale effetto, su che cosa, quanto.

### CALCHI · Calco dall’inglese
«Giocare un ruolo» (*play a role*), «in termini di», «assicurati di» (*make sure*), «realizzare che» (*realize*), «va a impattare».
- Alternative: «conta», «incide», «per quanto riguarda» o una costruzione diretta, «controlla che», «accorgersi», «incide su».

### VAGO · Autorità vaga
«Studi dimostrano», «molti esperti», «è noto che», «la scienza conferma».
- Si nomina la fonte (ente, studio, anno) o si toglie la frase. Mai inventare la fonte.

### CHIUS · Chiusura di maniera
«In conclusione», «Per concludere», «Non resta che», «Che aspetti?», «Speriamo che questo articolo».
- L’ultima sezione dà un’azione o un criterio, non un riassunto.

### ECCO · Frase che comincia con «Ecco»
«Ecco perché», «Ecco come». Una volta va bene; ripetuta diventa un annuncio al posto del contenuto.

### DOMRET · Domanda retorica con risposta immediata
«Il risultato? Un testo più chiaro.» Si scrive l’affermazione: «Il testo diventa più chiaro.»

### INIZI · Stesso connettivo a inizio frase
«Inoltre» o «Infatti» che aprono tre o più frasi. Molte frasi reggono senza connettivo.

### MAIUSC · Maiuscole all’inglese nei titoli
«Come Scegliere La Bicicletta Giusta». In italiano solo la prima parola e i nomi propri.

### ELENCHI · Elenco con etichette in grassetto
Tre o più voci del tipo «**Telaio:** leggero e resistente». Va bene per schede tecniche; nei testi discorsivi spezza il ragionamento.

### TRATT, ESCL, GRASS · Densità di lineette, punti esclamativi e grassetti
Segnalati solo oltre una soglia: più di 4 lineette ogni 1.000 parole, più di un punto esclamativo ogni 300 parole, più di 10 grassetti ogni 1.000 parole.

### RITMO · Ritmo uniforme
Almeno dieci frasi con lunghezze quasi uguali (variazione sotto 0,25). Si alternano frasi brevi e lunghe.

## Controlli del modello

Lo script non li vede: li fai tu leggendo il testo.

1. **Triadi.** Tre aggettivi o tre sostantivi in fila, uno dopo l’altro, per abitudine («veloce, semplice ed efficace»). Tienine uno, quello vero.
2. **Simmetrie.** Paragrafi costruiti tutti allo stesso modo: affermazione, spiegazione, frase a effetto.
3. **Chiusure morali.** Frasi finali che tirano la lezione («Perché, alla fine, conta la passione»).
4. **Entusiasmo di maniera.** Superlativi e promesse senza un fatto sotto.
5. **Keyword ripetuta.** La parola chiave esatta in quasi ogni frase, anche dove un pronome o un sinonimo sarebbero naturali.
6. **Paragrafo eco.** Il primo paragrafo di una sezione ripete il titolo con altre parole senza aggiungere niente.
7. **Genericità.** Frasi che resterebbero vere in qualsiasi articolo sullo stesso argomento.

## Indice

Lo script somma i pesi delle segnalazioni (1 o 2) e li riporta a 1.000 parole.

| Indice | Livello |
|---|---|
| sotto 8 | basso |
| da 8 a 20 | medio |
| oltre 20 | alto |

Sono valori iniziali. Per calibrarli: fai girare lo script su 5 testi che consideri ben scritti e su 5 bozze non revisionate, poi metti le soglie tra i due gruppi e cambia `FASCE` in `scripts/naturale.py`.
