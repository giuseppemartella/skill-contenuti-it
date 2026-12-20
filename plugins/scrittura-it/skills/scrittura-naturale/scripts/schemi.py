"""Schemi tipici della scrittura generata dall’AI in italiano.

Ogni schema ha:
- id: sigla breve, usata nei rapporti e nei test;
- nome: come appare nel rapporto;
- peso: 1 se è una spia debole e spesso legittima, 2 se è una spia forte;
- giudizio: "certo" se quasi sempre va riscritto, "dubbio" se decide il modello;
- regex: espressioni regolari, lette senza distinguere maiuscole e minuscole;
- esempio: una frase che lo schema deve trovare (i test lo controllano);
- eccezioni: facoltativo, lista di coppie {"espressione": …, "se_nel_paragrafo": …}:
  un’occorrenza che corrisponde a «espressione» non si segnala se il blocco di
  testo che la contiene corrisponde a «se_nel_paragrafo»;
- esempi_extra: facoltativo, una frase per ogni espressione aggiunta in seguito
  che l’esempio principale non copre (anche questi li controllano i test);
- consiglio: come riscrivere.

Per aggiungere uno schema basta una voce nuova con il suo esempio: i test in
tests/ controllano che ogni espressione si compili e trovi il proprio esempio.
Gli apostrofi si scrivono sempre come ['’], per accettare sia quello dritto sia
quello tipografico.
"""

SCHEMI = [
    {
        "id": "CONTR",
        "nome": "Contrapposizione «non è X, ma Y»",
        "peso": 2,
        "giudizio": "dubbio",
        "regex": [
            r"\bnon\s+(?:è|era|sono|erano|si\s+tratta(?:va)?)\s+(?:(?:solo|soltanto|semplicemente|più|tanto)\s+)?[^.!?;:]{1,80}?[,;]\s*(?:ma|bensì|quanto)\b",
            r"\bnon\s+(?:solo|soltanto|semplicemente)\b[^.!?;]{1,80}?\bma\s+(?:anche|pure|soprattutto)\b",
            r"\bpiù\s+che\s+(?:un|una|uno|un['’]|di|il|lo|la|l['’]|i|gli|le)\b[^.!?;]{1,60}?,\s*(?:è|sono|si\s+tratta)\b",
            r"\bnon\b[^.!?;:]{1,70}?\bbensì\b",
        ],
        "esempio": "Non è solo una bicicletta, ma uno stile di vita.",
        "esempi_extra": [
            "Non l’acqua bensì il vento secco rovina le piante.",
            "Non solo il rosmarino resiste al freddo, ma anche la salvia.",
            "Più che un orto, è un piccolo laboratorio.",
        ],
        "consiglio": "Afferma direttamente Y. Nega X solo se il lettore crede davvero X.",
    },
    {
        "id": "APERT",
        "nome": "Apertura di maniera sul «mondo di oggi»",
        "peso": 2,
        "giudizio": "certo",
        "regex": [
            r"\bnel(?:l['’])?\s*(?:mondo|panorama|contesto|scenario)\s+(?:\w+\s+)?(?:di\s+oggi|odierno|attuale|contemporaneo|moderno|digitale|in\s+continua\s+evoluzione|sempre\s+più\s+\w+)",
            r"\bnell['’]\s*era\s+(?:digitale|moderna|di\s+internet|dell['’]\s*intelligenza\s+artificiale|dei\s+social)",
            r"\bal\s+giorno\s+d['’]\s*oggi\b",
            r"\boggigiorno\b",
            r"\bin\s+un\s+mondo\s+(?:sempre\s+più|in\s+cui|dove|che\s+cambia)\b",
            r"\bin\s+un['’]\s*epoca\s+in\s+cui\b",
        ],
        "esempio": "Nel panorama digitale di oggi le aziende devono comunicare meglio.",
        "esempi_extra": [
            "Nell’era digitale anche il panettiere ha un sito.",
            "Al giorno d’oggi il pane si compra anche online.",
            "Oggigiorno il pane si compra anche online.",
            "In un mondo sempre più veloce il pane resta lento.",
            "In un’epoca in cui tutto corre, il pane lievita piano.",
        ],
        "consiglio": "Togli la frase e comincia dal fatto o dalla risposta.",
    },
    {
        "id": "PASS",
        "nome": "Formula di passaggio",
        "peso": 2,
        "giudizio": "certo",
        "regex": [
            r"\bma\s+c['’]\s*è\s+di\s+più\b",
            r"\b(?:ed\s+)?è\s+(?:proprio\s+)?(?:qui|qua|questo\s+il\s+momento\s+in\s+cui)\s+che\s+entra(?:no)?\s+in\s+gioco\b",
            r"\bentra(?:no)?\s+in\s+gioco\b",
            r"\b(?:vediamo|scopriamo|analizziamo|esploriamo|capiamo)(?:lo|la|li|le)?\s+insieme\b",
            r"\bandiamo\s+(?:a\s+)?(?:vedere|scoprire|analizzare|capire|esplorare)\b",
            r"\bpassiamo\s+a\s+vedere\b",
            r"\bma\s+andiamo\s+con\s+ordine\b",
            r"\bfacciamo\s+un\s+passo\s+indietro\b",
            r"\bnei\s+(?:prossimi|seguenti)\s+paragrafi\b",
            r"\bin\s+questo\s+articolo\s+(?:vedremo|scopriremo|analizzeremo|esploreremo|parleremo|ti\s+spiegheremo)\b",
            r"\bin\s+questa\s+guida\s+(?:vedremo|scopriremo|analizzeremo|esploreremo|parleremo|ti\s+spiegheremo)\b",
            r"\bsenza\s+(?:ulteriori\s+indugi|perdere\s+altro\s+tempo)\b",
            r"\bmettiti\s+comod[oa]\b",
            r"\bprima\s+di\s+(?:entrare\s+nel\s+vivo|addentrarci|immergerci|tuffarci)\b",
        ],
        "esempio": "Ma c’è di più: ecco cosa succede dopo.",
        "esempi_extra": [
            "In questa guida vedremo come potare le rose.",
            "Ora passiamo a vedere come si impasta la pizza.",
            "Ed è proprio qui che entra in gioco il lievito.",
            "Qui entrano in gioco farina e acqua.",
            "Vediamo insieme come si prepara il sugo.",
            "Andiamo a scoprire come si cura il basilico.",
            "Ma andiamo con ordine.",
            "Facciamo un passo indietro e guardiamo il terreno.",
            "Nei prossimi paragrafi parliamo di semi e terra.",
            "In questo articolo vedremo come potare le rose.",
            "Senza ulteriori indugi, cominciamo a seminare.",
            "Mettiti comodo e prepara la farina.",
            "Prima di entrare nel vivo, un’occhiata agli attrezzi.",
        ],
        "consiglio": "Togli la formula: il titolo o la frase successiva fanno già il passaggio.",
    },
    {
        "id": "CONN",
        "nome": "Connettivo o premessa vuota",
        "peso": 1,
        "giudizio": "dubbio",
        "regex": [
            r"\bè\s+(?:importante|fondamentale|essenziale|bene|utile)\s+(?:sottolineare|notare|ricordare|considerare|evidenziare|precisare|sapere)\s+che\b",
            r"\bva\s+(?:sottolineato|ricordato|detto|precisato|evidenziato)\s+che\b",
            r"\bvale\s+la\s+pena\s+(?:di\s+)?(?:sottolineare|ricordare|notare|evidenziare)\b",
            r"\bnon\s+bisogna\s+(?:dimenticare|sottovalutare)\b",
            r"\boccorre\s+(?:sottolineare|precisare|evidenziare)\s+che\b",
            r"\bin\s+(?:definitiva|ultima\s+analisi)\b",
            r"\ba\s+(?:tal|questo)\s+proposito\b",
            r"\bin\s+quest['’]\s*ottica\b",
        ],
        "esempio": "È importante sottolineare che la catena va pulita.",
        "esempi_extra": [
            "Va sottolineato che il lievito va sciolto prima.",
            "Vale la pena ricordare che l’orto vuole sole.",
            "Non bisogna dimenticare l’acqua della sera.",
            "Occorre precisare che il terriccio deve drenare.",
            "In definitiva il pane è acqua e farina.",
            "A tal proposito, il forno va acceso prima.",
            "In quest’ottica la pazienza conta.",
        ],
        "consiglio": "Togli la premessa e lascia l’affermazione.",
    },
    {
        "id": "AGG",
        "nome": "Aggettivo o intensificatore di riempimento",
        "peso": 1,
        "giudizio": "dubbio",
        "regex": [
            r"\b(?:fondamental[ei]|cruciali?|essenzial[ei]|imprescindibil[ei]|indispensabil[ei])\b",
            r"\b(?:incredibil[ei]|rivoluzionari[oaie]?|innovativ[oaie])\b",
            r"\bun(?:a)?\s+ver[oa]\s+e\s+propri[oa]\b|\bver[ie]\s+e\s+propri[ie]\b",
            r"\ba\s+360\s+gradi\b",
            r"\b(?:vasta|ampia)\s+gamma\b",
            r"\b(?:perfett|ideal)[oaie]?\s+per\b",
            r"\bassolutamente\b",
            r"\b(?:radicalmente|enormemente)\b",
        ],
        "esempio": "Il casco è un vero e proprio alleato fondamentale.",
        "esempi_extra": [
            "La cucina è cambiata radicalmente negli ultimi vent’anni.",
            "Il prezzo delle uova è aumentato enormemente.",
            "Il corso di cucito è innovativo.",
            "Il negozio vende semi a 360 gradi.",
            "Il negozio offre una vasta gamma di semi.",
            "Il terriccio è perfetto per i gerani.",
            "Il basilico è assolutamente delizioso.",
        ],
        "consiglio": "Sostituisci l’aggettivo con il dato o l’effetto concreto, oppure toglilo.",
    },
    {
        "id": "PROMO",
        "nome": "Promessa o aggettivo enfatico",
        "peso": 1,
        "giudizio": "dubbio",
        "regex": [
            r"\bimperdibil[ei]\b",
            r"\bstrepitos[oaie]\b",
            r"\brisultati\s+garantiti\b",
            r"\beliminare\s+tutti\s+gli\s+errori\b",
        ],
        "esempio": "Un’offerta imperdibile per chi ama l’orto.",
        "esempi_extra": [
            "Il corso ha avuto un successo strepitoso.",
            "Con questo metodo i risultati garantiti arrivano in due settimane.",
            "Il programma permette di eliminare tutti gli errori di ortografia.",
        ],
        "consiglio": "Togli la promessa e scrivi il fatto: che cosa si ottiene, in quanto tempo, a quali condizioni.",
    },
    {
        "id": "GERGO",
        "nome": "Gergo aziendale vuoto",
        "peso": 1,
        "giudizio": "dubbio",
        "regex": [
            r"\bvalore\s+aggiunto\b",
            r"\bla\s+vera\s+differenza\b",
        ],
        "eccezioni": [
            # «imposta sul valore aggiunto» e l’IVA nei testi fiscali non sono gergo.
            {"espressione": r"\bvalore\s+aggiunto\b", "se_nel_paragrafo": r"\b(?:IVA|imposta)\b"},
        ],
        "esempio": "La vera differenza sta nel filo scelto.",
        "esempi_extra": [
            "Il corso offre un valore aggiunto a chi cuce da anni.",
        ],
        "consiglio": "Nomina la cosa concreta: che cosa offre, a chi, con quale effetto.",
    },
    {
        "id": "ANNUN",
        "nome": "Annuncio del contenuto o della tabella",
        "peso": 1,
        "giudizio": "dubbio",
        "regex": [
            r"\b(?:al\s+termine|alla\s+fine)\s+trovi\b",
            r"\bla\s+tabella\s+riassume\b",
            r"\bgli\s+esempi\s+mostrano\b",
        ],
        "esempio": "Alla fine trovi la ricetta completa del pane.",
        "esempi_extra": [
            "Al termine trovi un elenco degli attrezzi necessari.",
            "La tabella riassume i tempi di cottura.",
            "Gli esempi mostrano come cambia l’impasto con l’acqua fredda.",
        ],
        "consiglio": "Togli l’annuncio e scrivi il contenuto: introduci tabella ed esempi con quello che dicono.",
    },
    {
        "id": "APEFF",
        "nome": "Apertura a effetto",
        "peso": 1,
        "giudizio": "dubbio",
        "regex": [
            r"\buno\s+degli\s+aspetti\s+più\b",
            r"\bil\s+dato\s+che\s+sorprende\b",
            r"\bpoco\s+not[oaie]\s+ma\b",
            r"\bun\s+errore\s+(?:strutturale\s+)?che\s+(?:molti|molte)\b",
        ],
        "esempio": "Uno degli aspetti più trascurati del pane è la temperatura dell’acqua.",
        "esempi_extra": [
            "Il dato che sorprende è il tempo di lievitazione.",
            "È un trucco poco noto ma molto usato nei forni di quartiere.",
            "Un errore che molti fanno è tagliare il pane ancora caldo.",
            "Un errore strutturale che molti fanno è infornare a freddo.",
        ],
        "consiglio": "Parti direttamente dal dato, dalla notizia o dall’errore, senza annunciarli.",
    },
    {
        "id": "METAF",
        "nome": "Metafora logora",
        "peso": 1,
        "giudizio": "dubbio",
        "regex": [
            r"\bviaggio\s+(?:alla\s+scoperta|attraverso|nel\s+mondo|nell['’]\s*universo|tra)\b",
            r"\b(?:tassell[oi]|chiave\s+di\s+volta|linfa\s+vitale|bussola|arazzo|sinfonia)\b",
            r"\bpilastr[oi]\b",
            r"\bpunto\s+di\s+riferimento\b",
            r"\bnavigare\s+(?:tra|nel|nella|nei|nelle|in)\b",
            r"\b(?:immerg|addentr)(?:ersi|iamoci|arci|erci|iamo)\b",
            r"\buniverso\s+(?:di|del|della|dei|delle)\b",
            r"\bfare\s+la\s+differenza\b|\bfa\s+la\s+differenza\b",
            r"\bgame[\s-]?changer\b",
            r"\bil\s+segreto\s+(?:è|sta)\b",
        ],
        "esempio": "La catena è la chiave di volta di un viaggio alla scoperta della città.",
        "esempi_extra": [
            "L’acqua è il pilastro dell’orto.",
            "Il vivaio è un punto di riferimento per chi coltiva.",
            "Navigare tra le varietà di pomodoro non è facile.",
            "Vale la pena immergersi nell’orto.",
            "L’universo di sapori del basilico è ampio.",
            "Un buon terriccio fa la differenza.",
            "Il lievito madre è un game changer.",
            "Il segreto è l’acqua fredda.",
        ],
        "consiglio": "Dì la cosa letteralmente: quale effetto, su che cosa, quanto.",
    },
    {
        "id": "CALCHI",
        "nome": "Calco dall’inglese",
        "peso": 1,
        "giudizio": "dubbio",
        "regex": [
            r"\bgioca(?:re|no|ndo)?\s+un\s+ruolo\b",
            r"\bin\s+termini\s+di\b",
            r"\bassicur(?:ati|arsi|arti|atevi|iamoci)\s+di\b",
            r"\brealizzare\s+che\b",
            r"\b(?:va|vanno|andrà|andranno)\s+a\s+(?:impattare|migliorare|creare|definire|influire|incidere)\b",
            r"\bimpatt(?:are|a|ano)\s+(?:su|sul|sulla|sui|sulle)\b",
        ],
        "esempio": "La pressione delle gomme gioca un ruolo chiave.",
        "esempi_extra": [
            "In termini di costi l’orto rende poco.",
            "Assicurati di annaffiare la sera.",
            "Devi realizzare che il vaso è troppo piccolo.",
            "Il freddo va a impattare sul raccolto.",
            "Il freddo impatta sul raccolto.",
        ],
        "consiglio": "Usa il verbo italiano: «conta», «incide», «controlla che», «accorgersi».",
    },
    {
        "id": "VAGO",
        "nome": "Autorità vaga senza fonte",
        "peso": 2,
        "giudizio": "dubbio",
        "regex": [
            r"\b(?:molti|numerosi|diversi|tanti)\s+(?:esperti|studi|ricercatori|specialisti)\b",
            r"\bstudi\s+(?:recenti\s+)?(?:dimostrano|hanno\s+dimostrato|mostrano|confermano|rivelano)\b",
            r"\bsecondo\s+(?:gli|molti)\s+esperti\b",
            r"\bè\s+(?:noto|risaputo|ormai\s+dimostrato|dimostrato)\s+che\b",
            r"\bla\s+scienza\s+(?:dice|conferma|dimostra)\b",
            r"\b(?:molte|numerose|diverse|tante)\s+analisi\s+(?:mostrano|dimostrano|confermano|indicano|suggeriscono)\b",
            r"\bgli\s+esperti\s+(?:dicono|sostengono)\b",
        ],
        "esempio": "Studi dimostrano che pedalare migliora l’umore.",
        "esempi_extra": [
            "Diverse analisi indicano che il pane integrale sazia di più.",
            "Gli esperti sostengono che la pasta madre vada rinfrescata ogni giorno.",
            "Molti esperti consigliano di potare a febbraio.",
            "Secondo gli esperti il pane va conservato in tela.",
            "È noto che il lievito teme il freddo.",
            "La scienza conferma che l’acqua serve alle piante.",
        ],
        "consiglio": "Nomina la fonte (ente, studio, anno) oppure togli l’affermazione.",
    },
    {
        "id": "CHIUS",
        "nome": "Chiusura di maniera",
        "peso": 2,
        "giudizio": "certo",
        "regex": [
            r"\bin\s+conclusione\b",
            r"\bper\s+concludere\b",
            r"\bconcludendo\b",
            r"\bspero\s+che\s+(?:questo|quest['’])\s*(?:articolo|guida|post)\b",
            r"\bsperiamo\s+che\s+(?:questo|quest['’])\s*(?:articolo|guida|post)\b",
            r"\bnon\s+(?:ti\s+|vi\s+)?resta\s+che\b",
            r"\b(?:che|cosa)\s+aspett(?:i|ate)\b",
            r"\bbuona\s+lettura\b",
            r"\bora\s+(?:sai|hai|conosci)\s+(?:tutto|tutti|tutte)\b",
        ],
        "esempio": "In conclusione, non resta che salire in sella!",
        "esempi_extra": [
            "Per concludere, il pane vuole tempo.",
            "Concludendo, il pane vuole tempo.",
            "Spero che questo articolo ti sia utile.",
            "Speriamo che questo post ti sia utile.",
            "Che aspetti a seminare?",
            "Buona lettura e buon orto.",
            "Ora sai tutto sulla potatura.",
        ],
        "consiglio": "Chiudi con un’azione o un criterio concreto, non con un riassunto.",
    },
    {
        "id": "ECCO",
        "nome": "Frase che comincia con «Ecco»",
        "peso": 1,
        "giudizio": "dubbio",
        "regex": [
            r"(?:^|(?<=[.!?:]\s))ecco\s+(?:perché|come|cosa|quali|quindi|allora|dunque)\b",
        ],
        "esempio": "Ecco perché conviene controllare i freni.",
        "consiglio": "Collega le frasi con il contenuto, non con un annuncio.",
    },
]

# Connettivi che, se aprono tre o più frasi dello stesso testo, diventano un tic.
CONNETTIVI_INIZIALI = [
    "inoltre", "infatti", "tuttavia", "pertanto", "quindi", "di conseguenza",
    "in sintesi", "insomma", "ovviamente", "naturalmente", "chiaramente",
    "innanzitutto", "in primo luogo", "infine", "allo stesso tempo",
    "d'altra parte", "d’altra parte", "in pratica", "in altre parole",
]

# Parole che nei titoli italiani restano minuscole: servono a capire se un
# titolo usa le maiuscole all’inglese («Come Scegliere La Bici Giusta»).
MINUSCOLE_NEI_TITOLI = {
    "a", "ad", "al", "allo", "alla", "ai", "agli", "alle", "con", "da", "dal",
    "dallo", "dalla", "dai", "dagli", "dalle", "di", "del", "dello", "della",
    "dei", "degli", "delle", "e", "ed", "in", "nel", "nello", "nella", "nei",
    "negli", "nelle", "il", "lo", "la", "i", "gli", "le", "l", "per", "su",
    "sul", "sullo", "sulla", "sui", "sugli", "sulle", "tra", "fra", "o", "un",
    "una", "uno", "che", "come", "non", "se", "ma", "più", "cosa", "quando",
}
