"""Test dello script della skill scrittura-naturale."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from aiuti import SKILLS, TESTI, carica, testo

SCRIPT = SKILLS / "scrittura-naturale" / "scripts" / "naturale.py"
naturale = carica("naturale", SCRIPT)
schemi = carica("schemi", SCRIPT.parent / "schemi.py")


class SchemiTest(unittest.TestCase):
    def test_ogni_schema_trova_i_propri_esempi(self):
        for schema in schemi.SCHEMI:
            with self.subTest(schema=schema["id"]):
                espressioni = [re.compile(r, re.IGNORECASE) for r in schema["regex"]]
                for esempio in [schema["esempio"], *schema.get("esempi_extra", [])]:
                    self.assertTrue(any(e.search(esempio) for e in espressioni),
                                    f"{schema['id']} non trova l’esempio «{esempio}»")

    def test_ogni_espressione_trova_un_proprio_esempio(self):
        # Una espressione senza esempio potrebbe non funzionare e nessun test se ne accorgerebbe.
        for schema in schemi.SCHEMI:
            esempi = [schema["esempio"], *schema.get("esempi_extra", [])]
            for regex in schema["regex"]:
                with self.subTest(schema=schema["id"], regex=regex):
                    espressione = re.compile(regex, re.IGNORECASE)
                    self.assertTrue(any(espressione.search(e) for e in esempi),
                                    f"{schema['id']}: nessun esempio per {regex}")

    def test_le_eccezioni_sono_espressioni_valide(self):
        for schema in schemi.SCHEMI:
            for eccezione in schema.get("eccezioni", []):
                with self.subTest(schema=schema["id"]):
                    self.assertEqual(set(eccezione), {"espressione", "se_nel_paragrafo"})
                    re.compile(eccezione["espressione"])
                    re.compile(eccezione["se_nel_paragrafo"])

    def test_campi_obbligatori(self):
        sigle = set()
        for schema in schemi.SCHEMI:
            with self.subTest(schema=schema.get("id")):
                for campo in ("id", "nome", "peso", "giudizio", "regex", "esempio", "consiglio"):
                    self.assertIn(campo, schema)
                self.assertIn(schema["giudizio"], ("certo", "dubbio"))
                self.assertIn(schema["peso"], (1, 2))
                self.assertNotIn(schema["id"], sigle, "sigla ripetuta")
                sigle.add(schema["id"])

    def test_citazioni_tra_virgolette_ignorate(self):
        rapporto = naturale.analizza("Evita formule come «È importante sottolineare che» e “in conclusione”.")
        self.assertEqual(rapporto["segnalazioni"], [])
        rapporto = naturale.analizza("È importante sottolineare che la catena va pulita.")
        self.assertIn("CONN", rapporto["conteggi"])

    def test_apostrofo_dritto_e_tipografico(self):
        for frase in ("Ma c'è di più.", "Ma c’è di più."):
            with self.subTest(frase=frase):
                rapporto = naturale.analizza(frase)
                self.assertIn("PASS", rapporto["conteggi"])


class NuoveRegoleTest(unittest.TestCase):
    """Un test per ogni regola aggiunta dopo la 0.1.0, su temi neutri."""

    def sigle(self, markdown, **opzioni):
        return set(naturale.analizza(markdown, **opzioni)["conteggi"])

    # R1 · «In questa guida vedremo…» è una formula di passaggio (PASS)
    def test_r1_in_questa_guida_vedremo(self):
        self.assertIn("PASS", self.sigle("In questa guida vedremo come potare le rose."))
        self.assertIn("PASS", self.sigle("In questa guida scopriremo come conservare le erbe aromatiche."))

    def test_r1_una_guida_senza_annuncio_non_scatta(self):
        self.assertNotIn("PASS", self.sigle("La guida dell’orto sta nel cassetto del tavolo."))

    # R3 · promesse enfatiche (PROMO) ed eccezioni di «straordinario» (AGG)
    def test_r3_promesse_enfatiche(self):
        for frase in ("Un’offerta imperdibile per chi ama l’orto.",
                      "Il corso ha avuto un successo strepitoso.",
                      "Con questo metodo i risultati garantiti arrivano in due settimane.",
                      "Il programma permette di eliminare tutti gli errori di ortografia."):
            with self.subTest(frase=frase):
                self.assertIn("PROMO", self.sigle(frase))

    def test_r3_eliminare_gli_errori_senza_tutti_non_scatta(self):
        for frase in ("Il programma permette di eliminare gli errori di ortografia.",
                      "Il correttore aiuta a eliminare gli errori di battitura."):
            with self.subTest(frase=frase):
                self.assertNotIn("PROMO", self.sigle(frase))

    def test_r3_straordinario_non_e_piu_un_aggettivo_di_riempimento(self):
        for frase in ("Il risultato è straordinario.",
                      "La manutenzione straordinaria del tetto costa più di quella ordinaria.",
                      "L’assemblea generale straordinaria dei condòmini si tiene a marzo.",
                      "Le ore di lavoro straordinario si pagano di più.",
                      "Il commissario straordinario ha firmato.",
                      "La cassa integrazione straordinaria è stata prorogata.",
                      "Nel 2026 il governo ha varato un decreto straordinario."):
            with self.subTest(frase=frase):
                self.assertNotIn("AGG", self.sigle(frase))

    # R4 · «non … bensì» (CONTR, giudizio «dubbio»); le varianti con «serve / basta / significa / riguarda … ma» non esistono più
    def test_r4_non_bensi(self):
        for frase in ("Non l’acqua bensì il vento secco rovina le piante.",
                      "Non lo so, bensì lo immagino."):
            with self.subTest(frase=frase):
                self.assertIn("CONTR", self.sigle(frase))

    def test_r4_il_giudizio_resta_dubbio(self):
        rapporto = naturale.analizza("Non l’acqua bensì il vento secco rovina le piante.")
        trovate = [s for s in rapporto["segnalazioni"] if s["id"] == "CONTR"]
        self.assertEqual([s["giudizio"] for s in trovate], ["dubbio"])

    def test_r4_le_varianti_con_ma_non_scattano(self):
        for frase in ("Non serve la ricevuta, ma il codice fiscale.",
                      "Non serve un forno costoso ma un po’ di pazienza.",
                      "Non basta annaffiare l’orto, ma bisogna farlo all’ora giusta.",
                      "Non significa rinunciare al dolce, ma sceglierne uno più leggero.",
                      "Non riguarda te, ma tuo fratello.",
                      "Non serve lavare le insalate già pronte.",
                      "Il treno parte alle otto e arriva a Pisa a mezzogiorno."):
            with self.subTest(frase=frase):
                self.assertNotIn("CONTR", self.sigle(frase))

    def test_r4_una_sola_segnalazione_per_frase(self):
        # «non è … , bensì» è coperta da due espressioni: la frase si segnala una volta sola.
        rapporto = naturale.analizza("Non è l’acqua, bensì il vento secco a rovinare le piante.")
        self.assertEqual(rapporto["conteggi"].get("CONTR"), 1)

    # R6 · paragrafi che aprono in grassetto (GRASSAP, solo Markdown)
    def paragrafi(self, quanti, in_grassetto):
        righe = []
        for n in range(quanti):
            apertura = "**Il basilico vuole sole.**" if n < in_grassetto else "Il basilico vuole sole."
            righe.append(f"{apertura} Va annaffiato la sera, senza bagnare le foglie.\n")
        return "\n".join(righe)

    def test_r6_piu_della_meta_in_grassetto(self):
        rapporto = naturale.analizza(self.paragrafi(8, 6))
        self.assertEqual(rapporto["conteggi"].get("GRASSAP"), 1)
        segnalazione = next(s for s in rapporto["segnalazioni"] if s["id"] == "GRASSAP")
        self.assertEqual((segnalazione["peso"], segnalazione["giudizio"]), (1, "dubbio"))

    def test_r6_meta_o_meno_non_scatta(self):
        self.assertNotIn("GRASSAP", self.sigle(self.paragrafi(8, 4)))

    def test_r6_servono_almeno_sei_paragrafi(self):
        self.assertNotIn("GRASSAP", self.sigle(self.paragrafi(5, 5)))

    def test_r6_il_grassetto_a_meta_paragrafo_non_conta(self):
        testo = "\n".join("L’orto vuole **sole** e acqua alla sera.\n" for _ in range(8))
        self.assertNotIn("GRASSAP", self.sigle(testo))

    # R5 · apostrofi dritti: indicatore facoltativo, fuori dall’indice
    def test_r5_spento_di_default(self):
        rapporto = naturale.analizza("Nell'orto c'è il basilico.")
        self.assertIsNone(rapporto["apostrofi_dritti"])

    def test_r5_conta_gli_apostrofi_dritti(self):
        rapporto = naturale.analizza("Nell'orto c'è il basilico.\n\nL’aglio va in terra.", apostrofi=True)
        self.assertEqual(rapporto["apostrofi_dritti"], {"quanti": 2, "righe": [1]})

    def test_r5_non_cambia_indice_ne_segnalazioni(self):
        testo = "Nell'orto c'è il basilico. Il rosmarino resiste al freddo."
        senza = naturale.analizza(testo)
        con = naturale.analizza(testo, apostrofi=True)
        for chiave in ("punti", "indice", "livello", "segnalazioni_totali", "segnalazioni"):
            self.assertEqual(senza[chiave], con[chiave], chiave)

    def test_r5_salta_codice_indirizzi_e_html(self):
        testo = ("Esempio con `print('ciao')` in linea.\n\n"
                 "```\nprint('ciao')\nl'orto = 1\n```\n\n"
                 "Vedi [la pagina](https://esempio.org/l'orto) e https://esempio.org/c'e.\n\n"
                 '<a title="l\'orto">link</a>\n')
        self.assertEqual(naturale.analizza(testo, apostrofi=True)["apostrofi_dritti"]["quanti"], 0)

    def test_r5_le_virgolette_singole_non_sono_apostrofi(self):
        rapporto = naturale.analizza("Il cartello dice 'chiuso' fino a lunedì.", apostrofi=True)
        self.assertEqual(rapporto["apostrofi_dritti"]["quanti"], 0)

    def test_r5_opzione_da_riga_di_comando(self):
        with tempfile.TemporaryDirectory() as cartella:
            file = Path(cartella) / "orto.md"
            file.write_text("Nell'orto c'è il basilico.\n", encoding="utf-8")
            normale = subprocess.run([sys.executable, str(SCRIPT), str(file)],
                                     capture_output=True, text=True, encoding="utf-8")
            con = subprocess.run([sys.executable, str(SCRIPT), str(file), "--apostrofi"],
                                 capture_output=True, text=True, encoding="utf-8")
        self.assertNotIn("Apostrofi dritti", normale.stdout)
        self.assertIn("Apostrofi dritti: 2", con.stdout)
        self.assertIn("fuori dall’indice", con.stdout)

    # T1 · iperboli «radicalmente», «enormemente» (AGG, giudizio «dubbio»)
    def test_t1_iperboli(self):
        for frase, parola in (("La cucina è cambiata radicalmente negli ultimi vent’anni.", "radicalmente"),
                              ("Il prezzo delle uova è aumentato enormemente.", "enormemente")):
            with self.subTest(frase=frase):
                trovate = [s for s in naturale.analizza(frase)["segnalazioni"] if s["id"] == "AGG"]
                self.assertEqual(len(trovate), 1)
                self.assertIn(parola, trovate[0]["estratto"])
                self.assertEqual(trovate[0]["giudizio"], "dubbio")

    def test_t1_profondamente_non_scatta(self):
        for frase in ("Dormi profondamente.",
                      "Ha cambiato profondamente idea.",
                      "Il lievito madre ha profondamente influenzato il sapore del pane.",
                      "La nuova legge ha profondamente modificato il codice."):
            with self.subTest(frase=frase):
                self.assertNotIn("AGG", self.sigle(frase))

    def test_t1_parole_simili_non_scattano(self):
        self.assertNotIn("AGG", self.sigle("La profondità della pentola è di dodici centimetri."))

    # T2 · gergo aziendale (GERGO, giudizio «dubbio»)
    def test_t2_gergo(self):
        for frase in ("Il corso offre un valore aggiunto a chi cuce da anni.",
                      "La vera differenza sta nel filo scelto."):
            with self.subTest(frase=frase):
                rapporto = naturale.analizza(frase)
                self.assertIn("GERGO", rapporto["conteggi"])
                self.assertEqual({s["giudizio"] for s in rapporto["segnalazioni"]}, {"dubbio"})

    def test_t2_ecosistema_non_scatta(self):
        for frase in ("Il laboratorio di cucito è un ecosistema creativo.",
                      "Gli ecosistemi marini cambiano con la temperatura dell’acqua.",
                      "L’ecosistema del lago è stato studiato nel 2024."):
            with self.subTest(frase=frase):
                self.assertNotIn("GERGO", self.sigle(frase))

    def test_t2_valore_aggiunto_nei_testi_fiscali_non_scatta(self):
        for frase in ("Il valore aggiunto è indicato in fattura (IVA).",
                      "L’imposta sul valore aggiunto si versa ogni trimestre.",
                      "Il valore aggiunto, per l’imposta, è la differenza tra vendite e acquisti."):
            with self.subTest(frase=frase):
                self.assertNotIn("GERGO", self.sigle(frase))

    def test_t2_l_eccezione_vale_solo_per_valore_aggiunto(self):
        # Nello stesso paragrafo «la vera differenza» si segnala ancora; «valore aggiunto» no.
        frase = "L’IVA è stata pagata: il valore aggiunto è in fattura e la vera differenza sta altrove."
        trovate = [s["estratto"] for s in naturale.analizza(frase)["segnalazioni"] if s["id"] == "GERGO"]
        self.assertEqual(len(trovate), 1)
        self.assertIn("la vera differenza", trovate[0])

    def test_t2_valore_aggiunto_senza_iva_scatta(self):
        self.assertIn("GERGO", self.sigle("Il corso offre un valore aggiunto a chi cuce da anni."))

    def test_t2_frasi_neutre_non_scattano(self):
        self.assertNotIn("GERGO", self.sigle("La differenza tra i due fili è di mezzo millimetro."))
        self.assertNotIn("GERGO", self.sigle("Il valore dell’IVA si legge in fondo allo scontrino."))

    # T3 · annunci del contenuto (ANNUN, giudizio «dubbio»)
    def test_t3_annunci(self):
        for frase in ("Alla fine trovi la ricetta completa del pane.",
                      "Al termine trovi un elenco degli attrezzi necessari.",
                      "La tabella riassume i tempi di cottura.",
                      "Gli esempi mostrano come cambia l’impasto con l’acqua fredda."):
            with self.subTest(frase=frase):
                rapporto = naturale.analizza(frase)
                self.assertIn("ANNUN", rapporto["conteggi"])
                self.assertEqual({s["giudizio"] for s in rapporto["segnalazioni"]}, {"dubbio"})

    def test_t3_formule_non_approvate_non_scattano(self):
        for frase in ("Di seguito i tempi di cottura.", "La tabella mostra i tempi di cottura.",
                      "Per approfondire c’è il manuale del forno.",
                      "Come si vede dalla foto, il tetto è crollato."):
            with self.subTest(frase=frase):
                self.assertNotIn("ANNUN", self.sigle(frase))

    # T4 · aperture a effetto (APEFF, giudizio «dubbio»)
    def test_t4_aperture_a_effetto(self):
        for frase in ("Uno degli aspetti più trascurati del pane è la temperatura dell’acqua.",
                      "Il dato che sorprende è il tempo di lievitazione.",
                      "È un trucco poco noto ma molto usato nei forni di quartiere.",
                      "Un errore che molti fanno è tagliare il pane ancora caldo.",
                      "Un errore strutturale che molte fanno è infornare a freddo."):
            with self.subTest(frase=frase):
                rapporto = naturale.analizza(frase)
                self.assertIn("APEFF", rapporto["conteggi"])
                self.assertEqual({s["giudizio"] for s in rapporto["segnalazioni"]}, {"dubbio"})

    def test_t4_frasi_neutre_non_scattano(self):
        for frase in ("Il pane si conserva in un sacchetto di tela.",
                      "Un errore di battitura nella ricetta ha cambiato le dosi.",
                      "Lo stampo è poco noto in Liguria.",
                      "La buona notizia è che la febbre è scesa."):
            with self.subTest(frase=frase):
                self.assertNotIn("APEFF", self.sigle(frase))

    # T5 · «passiamo a vedere» (PASS); «in pratica» e «in altre parole» come connettivi ripetuti (INIZI)
    def test_t5_passiamo_a_vedere(self):
        self.assertIn("PASS", self.sigle("Ora passiamo a vedere come si impasta la pizza."))

    def test_t5_connettivi_ripetuti_tre_volte(self):
        for connettivo in ("In pratica", "In altre parole"):
            with self.subTest(connettivo=connettivo):
                testo = (f"{connettivo} la pasta lievita al caldo. {connettivo} il forno va acceso prima. "
                         f"{connettivo} l’acqua si aggiunge poco alla volta.")
                self.assertIn("INIZI", self.sigle(testo))

    def test_t5_una_o_due_volte_non_scatta(self):
        testo = ("In pratica la pasta lievita al caldo. Il forno va acceso prima. "
                 "In altre parole l’acqua si aggiunge poco alla volta.")
        self.assertNotIn("INIZI", self.sigle(testo))

    def test_t5_immagina_non_e_tra_le_formule(self):
        self.assertEqual(self.sigle("Immagina di impastare con le mani fredde."), set())

    # T6 · autorità vaga: «diverse analisi», «gli esperti dicono / sostengono» (VAGO)
    def test_t6_autorita_vaga(self):
        for frase in ("Diverse analisi indicano che il pane integrale sazia di più.",
                      "Numerose analisi confermano il dato.",
                      "Molte analisi mostrano lo stesso risultato.",
                      "Tante analisi dimostrano che il lievito va sciolto.",
                      "Diverse analisi suggeriscono di abbassare la temperatura.",
                      "Gli esperti sostengono che la pasta madre vada rinfrescata ogni giorno.",
                      "Gli esperti dicono che il forno va preriscaldato."):
            with self.subTest(frase=frase):
                self.assertIn("VAGO", self.sigle(frase))

    def test_t6_analisi_senza_verbo_di_conferma_non_scatta(self):
        for frase in ("Ho fatto molte analisi dopo la visita.",
                      "Diverse analisi del sangue sono state eseguite.",
                      "Le analisi del laboratorio sono pronte dopo tre giorni.",
                      "Tante analisi in un solo giorno stancano il paziente."):
            with self.subTest(frase=frase):
                self.assertNotIn("VAGO", self.sigle(frase))

    def test_t6_fonte_nominata_non_scatta(self):
        for frase in ("Le analisi del laboratorio provinciale del 2025 indicano un’acidità bassa.",
                      "Il panettiere Rossi sostiene che la pasta madre vada rinfrescata ogni giorno."):
            with self.subTest(frase=frase):
                self.assertNotIn("VAGO", self.sigle(frase))

    # T7 · i titoli con «, non» sono italiano normale: nessun controllo li cerca
    def test_t7_titoli_con_non_dopo_la_virgola_non_scattano(self):
        for titolo in ("Il pane fatto in casa, non quello del supermercato",
                       "Se il forno è spento, non infornare",
                       "Quando il lievito è scaduto, non usarlo"):
            with self.subTest(titolo=titolo):
                rapporto = naturale.analizza(f"# {titolo}\n\nIl pane lievita meglio al caldo.\n")
                self.assertEqual(rapporto["segnalazioni"], [])

    # T7 · i due punti con una frase breve sono italiano normale: nessuno schema li cerca
    def test_t7_due_punti_con_frase_breve_non_scattano(self):
        for frase in ("Il forno non perdona: scotta.",
                      "La pasta madre vuole cure: acqua e farina.",
                      "Ingredienti: farina e acqua.",
                      "Ci sono due opzioni: A o B.",
                      "Il medico ha spiegato: tre volte.",
                      "La capitale è Roma: Milano no."):
            with self.subTest(frase=frase):
                self.assertEqual(self.sigle(frase), set())

    # T8 · frasi lunghe: indicatore con soglia in configurazione, senza penalità
    @staticmethod
    def frase_di(parole):
        """Una frase di esattamente `parole` parole, con l’iniziale maiuscola."""
        return " ".join(["Farina"] + ["farina"] * (parole - 2) + ["farina."])

    def test_t8_conta_le_frasi_oltre_la_soglia(self):
        testo = f"{self.frase_di(31)} Il pane lievita. {self.frase_di(30)}\n"
        self.assertEqual(len(self.frase_di(31).split()), 31)
        lunghe = naturale.analizza(testo)["indicatori"]["frasi_lunghe"]
        self.assertEqual((lunghe["soglia"], lunghe["quante"], lunghe["righe"]), (30, 1, [1]))

    def test_t8_la_soglia_sta_in_soglie_json(self):
        soglie = json.loads((SCRIPT.parent / "soglie.json").read_text(encoding="utf-8"))
        self.assertEqual(soglie["frase_lunga_parole"], 30)

    def test_t8_soglia_personalizzata(self):
        testo = f"{self.frase_di(21)} Il pane lievita.\n"
        self.assertEqual(naturale.analizza(testo)["indicatori"]["frasi_lunghe"]["quante"], 0)
        personalizzata = naturale.analizza(testo, soglie={"frase_lunga_parole": 20})["indicatori"]["frasi_lunghe"]
        self.assertEqual((personalizzata["soglia"], personalizzata["quante"]), (20, 1))

    def test_t8_non_cambia_punti_indice_e_segnalazioni(self):
        corto = "Il pane lievita al caldo. Il forno va acceso prima.\n"
        lungo = f"{self.frase_di(45)} Il forno va acceso prima.\n"
        for chiave in ("punti", "livello", "segnalazioni_totali"):
            self.assertEqual(naturale.analizza(corto)[chiave], naturale.analizza(lungo)[chiave], chiave)
        self.assertEqual(naturale.analizza(lungo)["segnalazioni"], [])

    def test_t8_le_tabelle_non_contano(self):
        tabella = "| tempo | note |\n|---|---|\n| " + self.frase_di(40) + " | ok |\n"
        self.assertEqual(naturale.analizza(tabella)["indicatori"]["frasi_lunghe"]["quante"], 0)

    def test_t8_riga_di_comando_con_soglie(self):
        with tempfile.TemporaryDirectory() as cartella:
            testo = Path(cartella) / "pane.md"
            testo.write_text(f"{self.frase_di(21)} Il pane lievita.\n", encoding="utf-8")
            soglie = Path(cartella) / "mie-soglie.json"
            soglie.write_text('{"frase_lunga_parole": 20}', encoding="utf-8")
            normale = subprocess.run([sys.executable, str(SCRIPT), str(testo)],
                                     capture_output=True, text=True, encoding="utf-8")
            con = subprocess.run([sys.executable, str(SCRIPT), str(testo), "--soglie", str(soglie)],
                                 capture_output=True, text=True, encoding="utf-8")
        self.assertIn("Frasi oltre 30 parole: 0 · indicatore, senza punti", normale.stdout)
        self.assertIn("Frasi oltre 20 parole: 1 (righe 1) · indicatore, senza punti", con.stdout)


class TestoAITest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rapporto = naturale.analizza(testo("testo-ai.md"))
        cls.sigle = set(cls.rapporto["conteggi"])

    def test_trova_gli_schemi_attesi(self):
        attesi = {"CONTR", "APERT", "PASS", "CONN", "AGG", "METAF", "CALCHI", "VAGO",
                  "CHIUS", "DOMRET", "INIZI", "MAIUSC", "ELENCHI", "TRATT", "ESCL"}
        self.assertTrue(attesi <= self.sigle, f"mancano: {sorted(attesi - self.sigle)}")

    def test_livello_alto(self):
        self.assertEqual(self.rapporto["livello"], "alto")


class TestoUmanoTest(unittest.TestCase):
    def test_nessuna_segnalazione_certa(self):
        rapporto = naturale.analizza(testo("testo-umano.md"))
        certe = [s for s in rapporto["segnalazioni"] if s["giudizio"] == "certo"]
        self.assertEqual(certe, [])
        self.assertEqual(rapporto["livello"], "basso")

    def test_articolo_citabile_e_anche_naturale(self):
        rapporto = naturale.analizza(testo("articolo-citabile.md"))
        self.assertEqual(rapporto["livello"], "basso")

    # Frasi di italiano normale: nessuna segnalazione «certo». Quelle «dubbio» che restano
    # sono elencate qui, così ogni cambio di regola si vede: se ne togli una, aggiorna l’elenco.
    DUBBIO_SU_FRASI_NORMALI = {
        "AGG": ["un gioco rivoluzionario"],
        "APEFF": ["Il dato che sorprende", "Uno degli aspetti più delicati", "Un errore che molti commettono"],
        "CONTR": ["Non è stato facile, ma", "Non lo so, bensì"],
        "GERGO": ["La vera differenza"],
        "PROMO": ["uno spettacolo strepitoso"],
        "VAGO": ["Gli esperti dicono"],
    }

    def test_frasi_normali_nessuna_segnalazione_certa(self):
        rapporto = naturale.analizza(testo("frasi-normali.md"))
        certe = [(s["id"], s["estratto"]) for s in rapporto["segnalazioni"] if s["giudizio"] == "certo"]
        self.assertEqual(certe, [])

    def test_frasi_normali_le_segnalazioni_dubbio_sono_quelle_elencate(self):
        rapporto = naturale.analizza(testo("frasi-normali.md"))
        trovate: dict = {}
        for segnalazione in rapporto["segnalazioni"]:
            self.assertEqual(segnalazione["giudizio"], "dubbio")
            trovate.setdefault(segnalazione["id"], []).append(segnalazione["estratto"])
        self.assertEqual(sorted(trovate), sorted(self.DUBBIO_SU_FRASI_NORMALI))
        for codice, attese in self.DUBBIO_SU_FRASI_NORMALI.items():
            with self.subTest(schema=codice):
                self.assertEqual(len(trovate[codice]), len(attese))
                for frammento in attese:
                    self.assertTrue(any(frammento in estratto for estratto in trovate[codice]),
                                    f"{codice}: manca «{frammento}» in {trovate[codice]}")

    def test_i_testi_umani_non_hanno_nessuna_segnalazione(self):
        for nome in ("testo-umano.md", "articolo-citabile.md"):
            with self.subTest(testo=nome):
                rapporto = naturale.analizza(testo(nome))
                self.assertEqual(rapporto["segnalazioni"], [])
                self.assertEqual(rapporto["indice"], 0.0)


class RigaDiComandoTest(unittest.TestCase):
    def esegui(self, *argomenti):
        return subprocess.run([sys.executable, str(SCRIPT), *argomenti],
                              capture_output=True, text=True, encoding="utf-8")

    def test_json(self):
        esito = self.esegui(str(TESTI / "testo-ai.md"), "--json")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        dati = json.loads(esito.stdout)
        self.assertGreater(dati["segnalazioni_totali"], 10)

    def test_soglia_superata_esce_con_1(self):
        esito = self.esegui(str(TESTI / "testo-ai.md"), "--max-indice", "5")
        self.assertEqual(esito.returncode, 1)

    def test_soglia_rispettata_esce_con_0(self):
        esito = self.esegui(str(TESTI / "testo-umano.md"), "--max-indice", "5")
        self.assertEqual(esito.returncode, 0, esito.stdout)

    def test_file_inesistente_esce_con_2(self):
        esito = self.esegui(str(TESTI / "non-esiste.md"))
        self.assertEqual(esito.returncode, 2)


if __name__ == "__main__":
    unittest.main()
