"""Test dello script della skill citabilita."""
import json
import subprocess
import sys
import unittest

from aiuti import SKILLS, TESTI, carica, testo

SCRIPT = SKILLS / "citabilita" / "scripts" / "citabilita.py"
citabilita = carica("citabilita", SCRIPT)
KEYWORD = "manutenzione bicicletta"


class ArticoloCitabileTest(unittest.TestCase):
    def test_nessun_problema(self):
        rapporto = citabilita.analizza(testo("articolo-citabile.md"), KEYWORD)
        self.assertEqual(rapporto["problemi"], [], rapporto["problemi"])
        self.assertEqual(rapporto["punteggio"], 100)


class ArticoloNonCitabileTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rapporto = citabilita.analizza(testo("articolo-non-citabile.md"), KEYWORD)
        cls.codici = set(cls.rapporto["conteggi"])

    def test_trova_i_problemi_attesi(self):
        attesi = {"GENERICO", "PREAMBOLO", "SALTO", "SENZA_ARGOMENTO", "ANAFORA",
                  "RIMANDO", "CIFRE", "VUOTA", "MISURA"}
        self.assertTrue(attesi <= self.codici, f"mancano: {sorted(attesi - self.codici)}")

    def test_punteggio_basso(self):
        self.assertLess(self.rapporto["punteggio"], 70)


class CasiPuntualiTest(unittest.TestCase):
    def codici(self, markdown, **opzioni):
        return set(citabilita.analizza(markdown, **opzioni)["conteggi"])

    def test_cifra_con_anno_e_fonte_va_bene(self):
        md = "# Titolo\n\n## Quanti ciclisti usano il casco\n\nSecondo l’indagine nazionale del 2025, il 62% dei ciclisti usa il casco.\n"
        self.assertNotIn("CIFRE", self.codici(md))

    def test_cifra_senza_fonte(self):
        md = "# Titolo\n\n## Quanti ciclisti usano il casco\n\nNel 2025 il 62% dei ciclisti usa il casco.\n"
        self.assertIn("CIFRE", self.codici(md))

    def test_fonte_nella_frase_precedente(self):
        md = ("# Titolo\n\n## Quanti ciclisti usano il casco\n\n"
              "I dati vengono dall’indagine nazionale pubblicata nel 2025. Il 62% dei ciclisti usa il casco.\n")
        self.assertNotIn("CIFRE", self.codici(md))

    def test_misure_tecniche_non_sono_cifre(self):
        md = "# Titolo\n\n## Che pressione serve\n\nLa pressione giusta è tra 3,5 e 5 bar per 200 chilometri.\n"
        self.assertNotIn("CIFRE", self.codici(md))

    def test_link_conta_come_fonte(self):
        md = "# Titolo\n\n## Dato\n\nNel 2024 le vendite sono salite del 12% ([dati](https://esempio.org/report)).\n"
        self.assertNotIn("CIFRE", self.codici(md))

    def test_sezione_che_si_apre_con_un_elenco(self):
        md = "# Titolo\n\n## Che attrezzi servono\n\n- chiave da 5 mm\n- olio per catene\n"
        self.assertIn("RISPOSTA", self.codici(md))

    def test_titolo_contenitore_non_e_vuoto(self):
        md = "# Titolo\n\n## Domande frequenti\n\n### Serve il casco?\n\nIl casco non è obbligatorio per gli adulti, ma riduce le ferite alla testa.\n"
        self.assertNotIn("VUOTA", self.codici(md))

    def test_due_h1(self):
        md = "# Primo\n\nTesto.\n\n# Secondo\n\nTesto.\n"
        self.assertIn("H1", self.codici(md))

    def test_soglie_personalizzate(self):
        md = "# T\n\n## Quanto dura una catena da bici\n\n" + "Una catena da bici dura a lungo se pulita. " * 3 + "\n"
        self.assertIn("MISURA", self.codici(md))
        self.assertNotIn("MISURA", self.codici(md, soglie={"sezione_h2_min_parole": 10}))


class FrasiNormaliTest(unittest.TestCase):
    """Italiano normale: nessun problema con penalità, nemmeno «dubbio»."""

    def test_frasi_normali_nessun_problema_e_nessuna_penalita(self):
        rapporto = citabilita.analizza(testo("frasi-normali.md"))
        self.assertEqual([(p["codice"], p["estratto"][:60]) for p in rapporto["problemi"]], [])
        self.assertEqual(rapporto["penalita"], 0)
        self.assertEqual(rapporto["punteggio"], 100)

    def test_frasi_normali_le_sigle_sono_solo_un_indicatore(self):
        rapporto = citabilita.analizza(testo("frasi-normali.md"))
        sigle = {x["sigla"] for x in rapporto["sigle_non_sciolte"]}
        self.assertTrue({"ISEE", "ASL", "TAC", "SEO"} <= sigle)
        self.assertEqual(rapporto["indicatori"]["sigle_non_sciolte"], len(rapporto["sigle_non_sciolte"]))
        self.assertEqual(rapporto["penalita"], 0)


class NuoveRegoleTest(unittest.TestCase):
    """Un test per ogni regola aggiunta dopo la 0.1.0, su temi neutri."""

    def codici(self, markdown, **opzioni):
        return set(citabilita.analizza(markdown, **opzioni)["conteggi"])

    # R8 · titoli finti in grassetto (TITOLO_FINTO, solo Markdown)
    def test_r8_paragrafo_in_grassetto_usato_come_titolo(self):
        md = ("# Orto in vaso\n\n**Quando seminare i pomodori**\n\n"
              "I pomodori si seminano a marzo, in un semenzaio al riparo dal freddo.\n")
        self.assertIn("TITOLO_FINTO", self.codici(md))

    def test_r8_titolo_tutto_in_grassetto(self):
        md = "# Orto in vaso\n\n## **Quando seminare i pomodori**\n\nI pomodori si seminano a marzo.\n"
        self.assertIn("TITOLO_FINTO", self.codici(md))

    def test_r8_peso_basso_e_giudizio_dubbio(self):
        md = "# Orto in vaso\n\n**Quando seminare i pomodori**\n\nI pomodori si seminano a marzo, al riparo dal freddo.\n"
        problemi = [p for p in citabilita.analizza(md)["problemi"] if p["codice"] == "TITOLO_FINTO"]
        self.assertEqual([(p["peso"], p["giudizio"]) for p in problemi], [(1, "dubbio")])

    def test_r8_le_avvertenze_non_sono_titoli_finti(self):
        for riga in ("**Attenzione**", "**Nota**", "**Nota bene**", "**Importante**", "**Attenzione!**"):
            with self.subTest(riga=riga):
                md = f"# Orto in vaso\n\n## Quando seminare\n\n{riga}\n\nI pomodori si seminano a marzo.\n"
                self.assertNotIn("TITOLO_FINTO", self.codici(md))

    def test_r8_le_righe_con_i_due_punti_non_sono_titoli_finti(self):
        for riga in ("**Fonte: ISTAT 2025**", "**Importante: leggere prima di firmare**", "**Domanda 1: quando si semina**"):
            with self.subTest(riga=riga):
                md = f"# Orto in vaso\n\n## Quando seminare\n\n{riga}\n\nI pomodori si seminano a marzo.\n"
                self.assertNotIn("TITOLO_FINTO", self.codici(md))

    def test_r8_un_titolo_in_grassetto_con_i_due_punti_non_scatta(self):
        md = "# Orto in vaso\n\n## **Quando seminare: i pomodori**\n\nI pomodori si seminano a marzo.\n"
        self.assertNotIn("TITOLO_FINTO", self.codici(md))

    def test_r8_grassetto_dentro_una_frase_non_e_un_titolo(self):
        md = ("# Orto in vaso\n\n## Quando seminare\n\n"
              "I pomodori si seminano **a marzo**, in un semenzaio al riparo dal freddo.\n")
        self.assertNotIn("TITOLO_FINTO", self.codici(md))

    def test_r8_frase_intera_in_grassetto_con_il_punto_non_e_un_titolo(self):
        md = "# Orto in vaso\n\n## Quando seminare\n\n**I pomodori si seminano a marzo.**\n"
        self.assertNotIn("TITOLO_FINTO", self.codici(md))

    def test_r8_paragrafo_lungo_in_grassetto_non_e_un_titolo(self):
        frase = " ".join(["pomodoro"] * 20)
        md = f"# Orto in vaso\n\n## Quando seminare\n\n**{frase}**\n"
        self.assertNotIn("TITOLO_FINTO", self.codici(md))

    # R10 · testo del link generico (ANCORA)
    def test_r10_link_con_testo_generico(self):
        for anchor in ("clicca qui", "Leggi qui", "qui", "Approfondisci", "scopri di più", "questo articolo"):
            with self.subTest(anchor=anchor):
                md = f"# Orto\n\n## Come si pota il rosmarino\n\nIl rosmarino si pota a fine inverno, dopo la fioritura. [{anchor}](https://esempio.org/rosmarino)\n"
                self.assertIn("ANCORA", self.codici(md))

    def test_r10_link_descrittivo_non_scatta(self):
        md = ("# Orto\n\n## Come si pota il rosmarino\n\n"
              "Il rosmarino si pota a fine inverno, come spiega la [guida alla potatura](https://esempio.org/rosmarino).\n")
        self.assertNotIn("ANCORA", self.codici(md))

    def test_r10_un_anchor_che_contiene_qui_non_scatta(self):
        md = "# Orto\n\n## Dove si compra\n\nLe piantine si trovano [qui vicino al mercato](https://esempio.org/mercato) il sabato mattina.\n"
        self.assertNotIn("ANCORA", self.codici(md))

    def test_r10_le_immagini_non_contano(self):
        md = "# Orto\n\n## Come si pota\n\nIl rosmarino si pota a fine inverno.\n\n![qui](https://esempio.org/foto.jpg)\n"
        self.assertNotIn("ANCORA", self.codici(md))

    def test_r10_nelle_voci_di_elenco(self):
        md = "# Orto\n\n## Letture\n\nEcco due letture sul rosmarino, scelte tra quelle più chiare:\n\n- [leggi di più](https://esempio.org/uno)\n"
        self.assertIn("ANCORA", self.codici(md))

    # G1 · prima frase che apre con un connettivo (CONNETTIVO) e «vedi sopra» (RIMANDO)
    def test_g1_connettivo_in_apertura(self):
        for apertura in ("Inoltre, il rosmarino resiste al freddo e alla siccità.",
                         "Ma il rosmarino resiste al freddo e alla siccità.",
                         "Infatti il rosmarino resiste al freddo e alla siccità."):
            with self.subTest(apertura=apertura):
                md = f"# Orto\n\n## Quanto resiste il rosmarino al freddo\n\n{apertura}\n"
                self.assertIn("CONNETTIVO", self.codici(md))

    def test_g1_peso_basso_e_giudizio_dubbio(self):
        md = "# Orto\n\n## Quanto resiste il rosmarino al freddo\n\nInoltre, il rosmarino resiste al freddo.\n"
        problemi = [p for p in citabilita.analizza(md)["problemi"] if p["codice"] == "CONNETTIVO"]
        self.assertEqual([(p["peso"], p["giudizio"]) for p in problemi], [(1, "dubbio")])

    def test_g1_anche_invece_oppure_non_scattano(self):
        for apertura in ("Anche i bambini sotto i 12 anni possono iscriversi gratis.",
                         "Invece il bonus spetta a tutti gli iscritti.",
                         "Oppure si può pagare con bonifico entro il 30 giugno."):
            with self.subTest(apertura=apertura):
                md = f"# Orto\n\n## Chi può iscriversi\n\n{apertura}\n"
                self.assertNotIn("CONNETTIVO", self.codici(md))

    def test_g1_apertura_autonoma_non_scatta(self):
        md = "# Orto\n\n## Quanto resiste il rosmarino al freddo\n\nIl rosmarino resiste fino a meno dieci gradi.\n"
        self.assertNotIn("CONNETTIVO", self.codici(md))

    def test_g1_parola_che_inizia_come_un_connettivo_non_scatta(self):
        md = "# Orto\n\n## Che cos’è il mare di foglie\n\nMarzo è il mese giusto per la prima semina.\n"
        self.assertNotIn("CONNETTIVO", self.codici(md))

    def test_g1_il_connettivo_dentro_la_frase_non_scatta(self):
        md = "# Orto\n\n## Quanto resiste il rosmarino al freddo\n\nIl rosmarino resiste al freddo, ma soffre il ristagno d’acqua.\n"
        self.assertNotIn("CONNETTIVO", self.codici(md))

    def test_g1_vedi_sopra_e_un_rimando(self):
        md = "# Orto\n\n## Quanto resiste il rosmarino al freddo\n\nIl rosmarino resiste fino a meno dieci gradi, vedi sopra per le varietà più delicate.\n"
        self.assertIn("RIMANDO", self.codici(md))

    # G2 · paragrafo che apre con un dimostrativo usato come pronome (DIMOSTRATIVO, peso 1)
    TESTA = ("# Orto\n\n## Come si cura il rosmarino\n\n"
             "Il rosmarino si cura con poca acqua e molto sole durante tutto l’anno.\n\n")

    def test_g2_pronome_in_apertura(self):
        for apertura in ("Ciò permette alla pianta di resistere alla siccità.",
                         "Tale scelta riduce il rischio di marciume alle radici.",
                         "Questo significa che il vaso va bucato sul fondo."):
            with self.subTest(apertura=apertura):
                self.assertIn("DIMOSTRATIVO", self.codici(self.TESTA + apertura + "\n"))

    def test_g2_cio_che_non_scatta(self):
        for apertura in ("Ciò che conta è la qualità del terriccio.",
                         "Ciò che serve è poca acqua e molto sole."):
            with self.subTest(apertura=apertura):
                self.assertNotIn("DIMOSTRATIVO", self.codici(self.TESTA + apertura + "\n"))

    def test_g2_questo_con_è_o_sono_non_scatta(self):
        for apertura in ("Questo è un esempio pratico.",
                         "Questa è la ricetta della nonna.",
                         "Questi sono i passaggi da seguire."):
            with self.subTest(apertura=apertura):
                self.assertNotIn("DIMOSTRATIVO", self.codici(self.TESTA + apertura + "\n"))

    def test_g2_questo_seguito_da_un_nome_non_scatta(self):
        self.assertNotIn("DIMOSTRATIVO", self.codici(self.TESTA + "Questo terriccio drena meglio di quello comune.\n"))

    def test_g2_questo_con_la_virgola_scatta(self):
        self.assertIn("DIMOSTRATIVO", self.codici(self.TESTA + "Questo, infatti, evita il ristagno d’acqua.\n"))

    def test_g2_peso_basso_e_giudizio_dubbio(self):
        problemi = citabilita.analizza(self.TESTA + "Ciò permette alla pianta di resistere alla siccità.\n")["problemi"]
        dimostrativi = [p for p in problemi if p["codice"] == "DIMOSTRATIVO"]
        self.assertEqual([(p["peso"], p["giudizio"]) for p in dimostrativi], [(1, "dubbio")])

    def test_g2_non_raddoppia_l_anafora_della_prima_frase(self):
        md = "# Orto\n\n## Come si cura il rosmarino\n\nQuesto permette al rosmarino di restare in vaso.\n"
        codici = self.codici(md)
        self.assertIn("ANAFORA", codici)
        self.assertNotIn("DIMOSTRATIVO", codici)

    def test_g2_solo_i_paragrafi_non_gli_elenchi(self):
        md = self.TESTA + "- ciò che serve è poca acqua\n- tale pianta resiste al sole\n"
        self.assertNotIn("DIMOSTRATIVO", self.codici(md))

    # G3 · sigle senza spiegazione: indicatore nel rapporto, senza penalità
    def corpo_con(self, frase, titolo="Orto"):
        return f"# {titolo}\n\n## Chi organizza la sagra\n\n{frase}\n"

    def sigle(self, markdown, **opzioni):
        return [x["sigla"] for x in citabilita.analizza(markdown, **opzioni)["sigle_non_sciolte"]]

    def test_g3_sigla_non_spiegata(self):
        self.assertEqual(self.sigle(self.corpo_con("Il GAR organizza ogni anno la sagra del rosmarino.")), ["GAR"])

    def test_g3_e_un_indicatore_senza_penalita(self):
        rapporto = citabilita.analizza(self.corpo_con("Il GAR organizza ogni anno la sagra del rosmarino."))
        self.assertNotIn("SIGLA", rapporto["conteggi"])
        self.assertNotIn("SIGLA", citabilita.CONTROLLI)
        self.assertEqual([p["codice"] for p in rapporto["problemi"] if p["codice"] == "SIGLA"], [])
        self.assertEqual(rapporto["indicatori"]["sigle_non_sciolte"], 1)
        con = citabilita.analizza(self.corpo_con("Il GAR organizza ogni anno la sagra del rosmarino."))
        senza = citabilita.analizza(self.corpo_con("Il gruppo organizza ogni anno la sagra del rosmarino."))
        self.assertEqual(con["penalita"], senza["penalita"])
        self.assertEqual(con["punteggio"], senza["punteggio"])

    def test_g3_l_elenco_compare_nel_rapporto_in_markdown(self):
        testo = citabilita.in_markdown(
            citabilita.analizza(self.corpo_con("Il GAR organizza la sagra con la FIAT, ogni anno.")), "prova.md")
        self.assertIn("Sigle non sciolte: GAR (riga 5), FIAT (riga 5) · indicatore, senza penalità", testo)

    def test_g3_senza_sigle_il_rapporto_dice_nessuna(self):
        testo = citabilita.in_markdown(
            citabilita.analizza(self.corpo_con("Il gruppo organizza la sagra ogni anno.")), "prova.md")
        self.assertIn("Sigle non sciolte: nessuna", testo)

    def test_g3_sigla_spiegata_in_vari_modi(self):
        for frase in ("Il Gruppo Amatori Rosmarino (GAR) organizza ogni anno la sagra.",
                      "Il GAR (Gruppo Amatori Rosmarino) organizza ogni anno la sagra.",
                      "Il GAR, Gruppo Amatori Rosmarino, organizza ogni anno la sagra.",
                      "La sigla GAR indica il gruppo che organizza ogni anno la sagra."):
            with self.subTest(frase=frase):
                self.assertEqual(self.sigle(self.corpo_con(frase)), [])

    def test_g3_si_segnala_solo_la_prima_occorrenza(self):
        md = self.corpo_con("Il GAR organizza la sagra. Il GAR sceglie anche le date, e il GAR prepara il programma.")
        self.assertEqual(self.sigle(md), ["GAR"])

    def test_g3_lista_delle_sigle_note(self):
        self.assertEqual(self.sigle(self.corpo_con("Il programma si scarica in PDF dal sito.")), [])
        self.assertEqual(self.sigle(self.corpo_con("Il programma si scarica dal sito. Il GAR lo pubblica in PDF.")), ["GAR"])

    def test_g3_lista_personalizzata_in_soglie(self):
        md = self.corpo_con("Il GAR organizza ogni anno la sagra del rosmarino.")
        self.assertEqual(self.sigle(md, soglie={"sigle_note": ["GAR"]}), [])

    def test_g3_sigla_gia_nel_titolo_h1(self):
        md = self.corpo_con("Il GAR organizza ogni anno la sagra del rosmarino.", titolo="La sagra del GAR")
        self.assertEqual(self.sigle(md), [])

    def test_g3_numeri_romani_riferimenti_normativi_ed_enfasi(self):
        for frase in ("Il convegno si tiene nel secolo XIX, secondo gli atti.",
                      "Lo stabilisce il DM 10/2020 sulle serre.",
                      "Vale la regola: NON TOCCARE le piantine appena nate."):
            with self.subTest(frase=frase):
                self.assertEqual(self.sigle(self.corpo_con(frase)), [])

    def test_g3_gli_indirizzi_web_non_contano(self):
        self.assertEqual(self.sigle(self.corpo_con("Il programma è su https://GAR.esempio.org/orto per tutti.")), [])

    # G4 · FAQ assente o non in chiusura: solo avviso, senza penalità
    CORPO_FAQ = ("# Orto\n\n## Come si pota il rosmarino\n\n"
                 "Il rosmarino si pota a fine inverno, tagliando i rami secchi sopra la seconda gemma.\n\n")
    DOMANDE = ("## Domande frequenti\n\n### Quando si pota il rosmarino?\n\n"
               "Il rosmarino si pota a fine inverno, dopo l’ultima gelata.\n\n")

    def avvisi(self, markdown):
        return citabilita.analizza(markdown, soglie={"faq_avviso_min_parole": 0})["avvisi"]

    def test_g4_faq_in_chiusura_nessun_avviso(self):
        self.assertEqual(self.avvisi(self.CORPO_FAQ + self.DOMANDE), [])

    def test_g4_faq_assente(self):
        avvisi = self.avvisi(self.CORPO_FAQ)
        self.assertEqual([a["codice"] for a in avvisi], ["FAQ"])
        self.assertIn("nessuna sezione", avvisi[0]["dettaglio"])

    def test_g4_faq_non_in_chiusura(self):
        md = self.CORPO_FAQ + self.DOMANDE + "## Come si concima il rosmarino\n\nIl rosmarino in vaso si concima ogni due mesi in primavera.\n"
        avvisi = self.avvisi(md)
        self.assertEqual([a["codice"] for a in avvisi], ["FAQ"])
        self.assertIn("non chiude il testo", avvisi[0]["dettaglio"])

    def test_g4_dopo_la_faq_possono_stare_le_fonti(self):
        md = self.CORPO_FAQ + self.DOMANDE + "## Fonti\n\nManuale dell’orto in vaso, edizione 2025.\n"
        self.assertEqual(self.avvisi(md), [])

    def test_g4_l_avviso_non_toglie_punti_e_non_e_un_problema(self):
        rapporto = citabilita.analizza(self.CORPO_FAQ, soglie={"faq_avviso_min_parole": 0})
        self.assertEqual(len(rapporto["avvisi"]), 1)
        self.assertNotIn("FAQ", rapporto["conteggi"])
        self.assertEqual(rapporto["punteggio"], 100 - rapporto["penalita"])

    def test_g4_l_avviso_compare_nel_rapporto_in_markdown(self):
        testo = citabilita.in_markdown(citabilita.analizza(self.CORPO_FAQ, soglie={"faq_avviso_min_parole": 0}), "prova.md")
        self.assertIn("Avvisi (senza penalità)", testo)

    # R9 · H2 in forma di domanda: solo indicatore, senza penalità
    def test_r9_conta_gli_h2_che_finiscono_con_il_punto_interrogativo(self):
        md = ("# Orto\n\n## Quando si pota il rosmarino?\n\n"
              "Il rosmarino si pota a fine inverno, tagliando i rami secchi sopra la seconda gemma.\n\n"
              "## Potatura e concimazione\n\n"
              "Il rosmarino in vaso si concima ogni due mesi in primavera, con un concime per piante aromatiche.\n\n"
              "## Domande frequenti\n\n### Serve la potatura ogni anno?\n\nSì, una volta l’anno basta.\n")
        indicatori = citabilita.analizza(md)["indicatori"]
        self.assertEqual((indicatori["h2_in_forma_di_domanda"], indicatori["h2_senza_faq"]), (1, 2))

    def test_r9_non_aggiunge_problemi_ne_punti(self):
        senza = "# Orto\n\n## Potatura del rosmarino\n\nIl rosmarino si pota a fine inverno, tagliando i rami secchi sopra la seconda gemma.\n"
        con = senza.replace("Potatura del rosmarino", "Quando si pota il rosmarino?")
        a, b = citabilita.analizza(senza), citabilita.analizza(con)
        self.assertEqual((a["indicatori"]["h2_in_forma_di_domanda"], b["indicatori"]["h2_in_forma_di_domanda"]), (0, 1))
        self.assertEqual(a["punteggio"], b["punteggio"])
        self.assertNotIn("domanda", " ".join(p["codice"].lower() for p in b["problemi"]))

    def test_r9_compare_nel_rapporto_in_markdown(self):
        md = "# Orto\n\n## Quando si pota il rosmarino?\n\nIl rosmarino si pota a fine inverno, tagliando i rami secchi sopra la seconda gemma.\n"
        testo = citabilita.in_markdown(citabilita.analizza(md), "prova.md")
        self.assertIn("H2 in forma di domanda: 1 su 1", testo)

    # G5 · tetto di penalità per controllo
    def test_g5_un_controllo_che_ripete_non_supera_il_tetto(self):
        # Una sola frase per paragrafo: ogni cifra senza anno né fonte vale 3 punti.
        righe = ["# Orto", "", "## Quanto rende un orto in vaso", ""]
        for n in range(12):
            righe += [f"Il vaso numero {n} produce il {10 + n}% in più di pomodori, secondo chi li coltiva.", ""]
        rapporto = citabilita.analizza("\n".join(righe))
        self.assertGreaterEqual(rapporto["conteggi"]["CIFRE"], 10)
        self.assertEqual(rapporto["penalita_per_controllo"]["CIFRE"], 12)

    def test_g5_il_punteggio_usa_la_penalita_con_il_tetto(self):
        righe = ["# Orto", "", "## Quanto rende un orto in vaso", ""]
        for n in range(12):
            righe += [f"Il vaso numero {n} produce il {10 + n}% in più di pomodori, secondo chi li coltiva.", ""]
        rapporto = citabilita.analizza("\n".join(righe))
        self.assertEqual(rapporto["penalita"], sum(rapporto["penalita_per_controllo"].values()))
        self.assertEqual(rapporto["punteggio"], 100 - rapporto["penalita"])
        senza_tetto = 100 - sum(p["peso"] for p in rapporto["problemi"])
        self.assertGreater(rapporto["punteggio"], senza_tetto)

    def test_g5_sotto_il_tetto_la_somma_non_cambia(self):
        # Due cifre senza fonte (3 punti l’una): sotto il tetto di 12 la penalità è la somma dei pesi.
        md = ("# Orto\n\n## Quanto rende un orto in vaso\n\n"
              "Il vaso produce il 20% in più di pomodori.\n\nIl vaso produce il 30% in più di basilico.\n")
        rapporto = citabilita.analizza(md)
        self.assertEqual(rapporto["conteggi"]["CIFRE"], 2)
        self.assertEqual(rapporto["penalita_per_controllo"]["CIFRE"], 6)
        self.assertEqual(rapporto["penalita"], sum(p["peso"] for p in rapporto["problemi"]))
        self.assertEqual(rapporto["punteggio"], 100 - rapporto["penalita"])

    def test_g5_il_tetto_vale_per_ogni_controllo_e_non_sul_totale(self):
        # Il tetto non limita la somma tra controlli diversi: 12 di CIFRE più i punti degli altri.
        righe = ["# Orto", "", "## Quanto rende un orto in vaso", ""]
        for n in range(12):
            righe += [f"Il vaso numero {n} produce il {10 + n}% in più di pomodori, secondo chi li coltiva.", ""]
        righe += ["## Come si pota", "", "Come abbiamo visto sopra, il rosmarino si pota a fine inverno.", ""]
        rapporto = citabilita.analizza("\n".join(righe))
        per_controllo = rapporto["penalita_per_controllo"]
        self.assertEqual(per_controllo["CIFRE"], 12)
        self.assertGreater(len(per_controllo), 1)
        self.assertEqual(rapporto["penalita"], sum(per_controllo.values()))
        self.assertGreater(rapporto["penalita"], 12)

    def test_g5_il_tetto_si_cambia_in_soglie(self):
        righe = ["# Orto", "", "## Quanto rende un orto in vaso", ""]
        for n in range(12):
            righe += [f"Il vaso numero {n} produce il {10 + n}% in più di pomodori, secondo chi li coltiva.", ""]
        rapporto = citabilita.analizza("\n".join(righe), soglie={"tetto_penalita_per_controllo": 6})
        self.assertEqual(rapporto["penalita_per_controllo"]["CIFRE"], 6)

    # G4 · l’avviso FAQ vale solo per i testi sopra le 800 parole
    @staticmethod
    def articolo_di(parole):
        """Un articolo di esattamente `parole` parole nel corpo (titoli esclusi)."""
        frase = "Il rosmarino si pota a fine inverno con le forbici pulite."  # 11 parole
        quante, resto = divmod(parole, 11)
        testo = " ".join([frase] * quante + ["rosmarino"] * resto)
        return f"# Orto\n\n## Come si pota il rosmarino\n\n{testo}.\n"

    def test_g4_sotto_le_800_parole_nessun_avviso(self):
        rapporto = citabilita.analizza(self.articolo_di(800))
        self.assertEqual(rapporto["parole"], 800)
        self.assertEqual(rapporto["avvisi"], [])

    def test_g4_sopra_le_800_parole_scatta_l_avviso(self):
        rapporto = citabilita.analizza(self.articolo_di(801))
        self.assertEqual(rapporto["parole"], 801)
        self.assertEqual([a["codice"] for a in rapporto["avvisi"]], ["FAQ"])

    def test_g4_la_soglia_si_cambia_in_soglie(self):
        self.assertEqual(citabilita.analizza(self.articolo_di(801), soglie={"faq_avviso_min_parole": 1000})["avvisi"], [])

    def test_g4_la_soglia_predefinita_e_800(self):
        self.assertEqual(citabilita.carica_soglie()["faq_avviso_min_parole"], 800)

    def test_g4_un_testo_lungo_con_la_faq_in_chiusura_non_ha_avvisi(self):
        md = self.articolo_di(801) + "\n## Domande frequenti\n\n### Quando si pota il rosmarino?\n\nA fine inverno.\n"
        self.assertEqual(citabilita.analizza(md)["avvisi"], [])


class RigaDiComandoTest(unittest.TestCase):
    def esegui(self, *argomenti):
        return subprocess.run([sys.executable, str(SCRIPT), *argomenti],
                              capture_output=True, text=True, encoding="utf-8")

    def test_json(self):
        esito = self.esegui(str(TESTI / "articolo-non-citabile.md"), "--keyword", KEYWORD, "--json")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertGreater(json.loads(esito.stdout)["problemi_totali"], 5)

    def test_punteggio_minimo(self):
        esito = self.esegui(str(TESTI / "articolo-non-citabile.md"), "--min-punteggio", "90")
        self.assertEqual(esito.returncode, 1)


if __name__ == "__main__":
    unittest.main()
