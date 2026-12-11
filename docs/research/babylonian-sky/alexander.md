# Babylonian sky backup: research on the Chaldaean warning to Alexander (324–323 BCE)

*Revision 3. Quotations were re-checked against the translations themselves, fetched with curl from LacusCurtius, Livius, Gutenberg, Lexundria and attalus.org. Revision 3 adds the SAA 8 and SAA 10 texts, fetched from ORACC (§4; changes in §8).*

## Verification status (read first)

- **Tags.**
  - **[V]** means the text was quoted from a page I downloaded; the URL is given.
  - **[S]** means the wording comes only from a web-search extract, because the page itself could not be fetched.
  - All former **[M]** (from-memory) quotations have now been checked and replaced with [V] text. The corrections are listed in §7.
- **How ORACC was reached** (`oracc.museum.upenn.edu`).
  - The server sends only its leaf certificate and omits the intermediate "InCommon RSA Server CA 2", so TLS verification fails with the standard CA store.
  - The missing intermediate was supplied from crt.sh and verified against the USERTrust RSA root. With it added to the CA bundle, curl verified the full chain; TLS verification was never disabled.
  - Text pages are fetched as `https://oracc.museum.upenn.edu/saao/saa08/<P-number>/html` (SAA 8, Hunger 1992) and `.../saao/saa10/<P-number>/html` (SAA 10, Parpola 1993). The translations quoted in §4 are copied from these pages.
  - To find the texts, the project JSON (`https://oracc.museum.upenn.edu/json/saao-saa08.zip`, `saao-saa10.zip`: catalogue and lemmatised transliterations) was searched for the lemmas *antalû* "eclipse", *Sagmegar* "Jupiter", the month names and the four lands. The line numbers given are ORACC's.
- **What could not be fetched:**
  - **EclipseWise.** A Cloudflare challenge blocks curl.
  - **NASA GSFC.** The host is not allowed.
  - Eclipse catalogue figures therefore come from search extracts **[S]**, plus my own PyEphem 4.2.1 computation (ΔT about 4 h; Babylon 32.54°N, 44.42°E).
  - The WebFetch tool could not resolve any host. curl worked for the allowed hosts.

---

## 1. Annotated source list

### Classical (Greek/Latin)

| Source | What it gives | Translation fetched |
|---|---|---|
| **Diodorus 17.112** | Chaldaeans learn "by the configuration of the stars" of the king's death in Babylon. Their envoy Belephantes goes through Nearchus. The remedy is to re-erect the tomb of Belus and pass the city by. Anaxarchus and the philosophers talk Alexander round. | C. B. Welles, Loeb vol. VIII (1963): LacusCurtius https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Diodorus_Siculus/17F*.html ; Livius https://www.livius.org/sources/content/diodorus/alexander-and-the-chaldaeans/ [V] |
| **Diodorus 17.116** | Portents. (a) "one of the natives who was kept in bonds" sits on the royal chair in robe and diadem; Alexander "put the man to death in accordance with" the seers' judgement and recalls "the prediction of the Chaldaeans". (b) The diadem is lost in the swamp, and an oarsman puts it on his own head. | Welles, LacusCurtius 17F* [V] |
| **Diodorus 17.107** | Self-immolation of "the Indian **Caranus**" (Welles's form) at the frontier of Susianê, aged 73. **It contains no Babylon prophecy.** | Welles, LacusCurtius 17F* [V] |
| **Diodorus 2.30–31** | Chaldaean doctrine: the planets as "Interpreters", 30 "counselling gods", 12 gods who "hold chief authority" (each with a month and sign), 24 stars beyond the zodiac called "Judges of the Universe". 2.31.2 says they made predictions "also to Alexander". | C. H. Oldfather, Loeb vol. I (1933): https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Diodorus_Siculus/2A*.html [V]. Commentary: A. Jones & J. M. Steele, "Diodorus on the Chaldeans" (2018), https://archive.nyu.edu/handle/2451/63368 |
| **Arrian 7.2–3** | The Taxila sages, Dandamis and Calanus. Megasthenes (7.2.4) says Calanus "had very little power over his desires". Calanus falls ill "in the country of Persis"; his pyre (7.3). | E. J. Chinnock (1884), Gutenberg #46976: https://www.gutenberg.org/cache/epub/46976/pg46976.txt [V] |
| **Arrian 7.16.5–17.6** | Oracle of Belus; "do not … enter the city looking towards the west"; Alexander's suspicion about the temple revenues; the marshes. | Chinnock [V]; de Sélincourt via Livius https://www.livius.org/sources/content/arrian/anabasis/alexander-and-the-chaldaeans/ [V] |
| **Arrian 7.18** | Peithagoras and the lobeless livers. 7.18.6: Calanus "would meet him at Babylon". | Chinnock [V] |
| **Arrian 7.22** | The fillet (diadem) is caught on a reed by an Assyrian royal tomb; a sailor wears it; "the prophets had directed him not to permit that head to be safe which had worn the royal fillet". | Chinnock [V] |
| **Arrian 7.24.1–3** | The man on the empty throne; "According to a Persian law"; he is tortured. **Arrian does not say he was executed.** | Chinnock [V]; de Sélincourt via Livius https://www.livius.org/sources/content/arrian/anabasis/the-substitute-king/ [V] |
| **Plutarch, *Alex.* 65, 69, 73–75** | 65: Sphines, nicknamed "Calanus" from "Cale". 69: pyre "in Persia", "should soon see in Babylon". 73–74: the Chaldaeans via Nearchus, ravens, the lobeless liver, ass and lion, Dionysius of Messenia. 75: diviners fill the palace; death "on the thirtieth day of the month Daesius" (citing Aristobulus). | B. Perrin, Loeb VII (1919), Lexundria https://lexundria.com/plut_alex/73/prr (and /65, /69, /74, /75) [V] |
| **Justin 12.13.3–5** | "one of the Magi" gives the warning; Alexander diverts to Borsippa; Anaxarchus persuades him back. | J. S. Watson (1853), https://www.attalus.org/translate/justin11.html (covers books 11–12) [V] |
| **Appian, *BC* 2.153** | The Chaldeans urge postponement and say he should not enter "looking toward the setting sun". The marsh forces a western entry. He "jeered at the Chaldeans". | H. White (1913), LacusCurtius https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Appian/Civil_Wars/2*.html [V] |
| **Strabo 15.1.64–68** | 15.1.64–65: Onesicritus and Calanus/Mandanis. 15.1.66: Nearchus counts Calanus among the *non-Brachmane* sophists who "investigate natural phenomena". 15.1.68: Pasargadae, 73rd year; Megasthenes' censure. | H. L. Jones, Loeb (1930), https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Strabo/15A3*.html [V] |
| **Cicero, *De div.* 1.47 (cf. 1.64–65)** | Callanus's deathbed prophecy, "I shall see you very soon". Cicero files it under the prophetic power of the dying. | W. A. Falconer, Loeb (1923), https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Cicero/de_Divinatione/1*.html [V] |

### Cuneiform and modern

- **ADART I** (Sachs & Hunger 1988):
  - **−322 B** = BM 45962 (LBAT 209), pp. 204–207. Translation on Livius: https://www.livius.org/sources/content/oriental-varia/a-contemporary-account-of-the-death-of-alexander/ [V]. British Museum record: https://www.britishmuseum.org/collection/object/W_1881-0706-403
  - **−330** (Gaugamela eclipse), quoted on Livius: https://www.livius.org/articles/person/alexander-the-great/alexander-3.6-last-days/ [V]
- **L. Depuydt**, *Die Welt des Orients* 28 (1997) 117–135 (11 June 323, c. 4–5 pm).
- **F. Rochberg-Halton**, *Aspects of Babylonian Celestial Divination* (AfO Beiheft 22, 1988): EAE 15–22.
- **E. Reiner & D. Pingree**, *Babylonian Planetary Omens* 1–4.
- **H. Hunger**, SAA 8 (1992), online as SAAo/SAA08: https://oracc.museum.upenn.edu/saao/saa08/ [V]. **S. Parpola**, SAA 10 (1993), online as SAAo/SAA10: https://oracc.museum.upenn.edu/saao/saa10/ [V]; and LAS II (AOAT 5/2, 1983).
- **U. Koch-Westenholz**, *Mesopotamian Astrology* (1995).
- **A. R. George & J. Taniguchi**, *JCS* 76 (2024) 127–162.
- **The substitute king and Alexander:**
  - K. A. D. Smelik, *Talanta* 10/11 (1978/79) 92–111.
  - R. J. van der Spek, "Darius III, Alexander the Great and Babylonian Scholarship", *Achaemenid History* 13 (2003) 289–346. Livius's whole "last days" article credits this paper.
  - J. Bottéro, *Akkadica* 9 (1978).
  - W. G. Lambert, *AfO* 18–19.
  - H. Bowden, *Alexander the Great: A Very Short Introduction* (2014).
  - A. B. Bosworth, "Calanus and the Brahman Opposition" (1998), cited in Thayer's note to Diodorus 17.107.
- **Calanus:** G. Halkias, *JOCBS* 8 (2015), abstract at https://jocbs.org/index.php/jocbs/article/view/111 [V]: it "situates the religious identity of the Indian gymnosophist Kalanos in early ascetic traditions of Buddhism in NW India that upheld the practice of ritual suicide by immolation".

---

## 2. Key passages (all [V])

**Diodorus 17.112.2–4 (Welles; LacusCurtius 17F\*).**
> "While he was still three hundred furlongs from the city, the scholars called Chaldaeans, who have gained a great reputation in astrology and are accustomed to predict future events by a method based on age-long observations, chose from their number the eldest and most experienced. By the configuration of the stars they had learned of the coming death of the king in Babylon, and they instructed their representatives to report to the king the danger which threatened. They told their envoys also to urge upon the king that he must under no circumstances make his entry into the city; that he could escape the danger if he re-erected the tomb of Belus which had been demolished by the Persians, but he must abandon his intended route and pass the city by. The leader of the Chaldaean envoys, whose name was Belephantes, was not bold enough to address the king directly but secured a private audience with Nearchus…"

Notes on 17.112:
- Alexander then camped "at a distance of two hundred furlongs".
- The philosophers, "notably … Anaxarchus", changed his mind, so that he "came to despise all prophetic arts, and especially that which was held in high regard by the Chaldaeans" (17.112.4–5).
- Livius's note: "His real name was Bêl-apla-iddin." This is Livius's identification; no source for it is given on the page.
- This is the only Alexander source that gives an astral basis for the warning.

**Diodorus 17.116.4.**
> "Alexander referred the portent to the seers for interpretation and put the man to death in accordance with their judgement, hoping that the trouble which was forecast by his act might light upon the man's own head… He recalled the prediction of the Chaldaeans and was angry with philosophers who had persuaded him to enter Babylon."

**Diodorus 2.30.3–31.4 (Oldfather; LacusCurtius 2A\*).**
- 2.30.3: "…the study of the influence of the five stars known as planets, which they call 'Interpreters'".
- 2.30.4: "…these alone, by virtue of following each its own course, point out future events, thus interpreting to mankind the design of the gods. For sometimes by their risings, sometimes by their settings, and again by their colour…"
- 2.30.6: "thirty stars, which they designate as 'counselling gods'; of these one half oversee the regions above the earth and the other half those beneath the earth".
- 2.30.7: "Twelve of these gods, they say, hold chief authority, and to each of these the Chaldaeans assign a month and one of the signs of the zodiac".
- 2.31.2: "they have made predictions, they say, not only to numerous other kings, but also to Alexander, who defeated Darius".
- 2.31.4: "Beyond the circle of the zodiac they designate twenty-four other stars… those which are visible they assign to the world of the living, [while] those which are invisible they regard as being adjacent to the dead, and so they call them 'Judges of the Universe.'"
- 2.31.6 (note the tension with Livius below): on solar eclipses they "do not presume to predict it or to define the times of its occurrence with any precision".

**Arrian 7.16.5–6 (Chinnock).**
> "When Alexander had crossed the river Tigres with his army and was marching to Babylon, he was met by the Chaldaean philosophers; who, having led him away from his Companions, besought him to suspend his march to that city. For they said that an oracular declaration had been made to them by the god Belus, that his entrance into Babylon at that time would not be for his good. But he answered their speech with a line from the poet Euripides to this effect: 'He the best prophet is that guesses well.' But said the Chaldaeans:—'O king, do not at any rate enter the city looking towards the west, nor leading the army advancing in that direction; but rather go right round towards the east.'"

**Arrian 7.17.1–6 (Chinnock).**
- "But he had a suspicion that the Chaldaeans were trying to prevent his entrance into Babylon at that time with reference rather to their own advantage than to the declaration of the oracle."
- The temple of Belus "had been razed to the ground by Xerxes"; "the Chaldaeans were appropriating the property of the god".
- He tried to wheel east but met "ground covered with marshes and shoals. Thus, partly by his own will and partly against his will, he disobeyed the god."

**Arrian 7.18.1–5 (Chinnock).**
- Peithagoras "was a diviner who derived his knowledge of the future from the inspection of the inward parts of animals".
- For Hephaestion, "there was no lobe visible upon the liver"; for Alexander "the liver of the victim … was also destitute of a lobe".
- Asked what it portended, "he said that it was a very disastrous one".

**Arrian 7.18.6 (Chinnock).**
> "When he was going to the funeral pyre to die, he gave the parting salutation to all his other companions; but he refused to approach Alexander to give him the salutation, saying he would meet him at Babylon and there salute him. At the time indeed this remark was treated with neglect; but afterwards, when Alexander had died at Babylon, it came to the recollection of those who had heard it, and they thought forsooth that it was a divine intimation of Alexander's approaching end."

**Arrian 7.24.1–3 (Chinnock).**
> "A certain man of obscure condition (some say that he was even one of the men kept under guard without being in chains)… ascended the throne, and sat down upon it. According to a Persian law, they did not make him rise from the throne; but rent their garments and beat their breasts and faces as if on account of a great evil… the man confessed nothing, except that it came into his mind at the time to act thus. Even more for this reason the diviners explained that this occurrence boded no good to him."

**Plutarch, *Alex.* 73.1–74.1 (Perrin; Lexundria).**
> "As he was on his way to enter Babylon, Nearchus (who had joined him again after sailing through the ocean into the Euphrates) told the king that certain Chaldaeans had met him and advised that Alexander should keep away from Babylon. Alexander paid no heed to this, but continued on his march; and when he was arrived at the walls, he saw many ravens flying about and clawing one another, and some of them fell dead at his feet."

- 73.2: "…when the seer told that the victim's liver had no lobe, 'Ah me!' said Alexander, 'a forcible omen!' and did Pythagoras no harm."
- 73.3: "the largest and handsomest lion in his menagerie was attacked by a tame ass and kicked to death… the young men who were playing with him beheld a man seated on the king's throne, in silence, wearing the royal diadem and robes."
- 73.4: "…the god Serapis had come to him and loosed his chains and brought him to this spot, bidding him put on the robe and diadem and sit on the throne and hold his peace."
- 74.1: "Alexander put the man out of the way, as the seers directed".

**Plutarch 75.1.**
> "…sacrificers, purifiers, and diviners filled his palace."

**Justin 12.13.3–5 (Watson).**
> "…one of the Magi warned him 'not to enter the city,' for that the 'place would be fatal to him.' He accordingly avoided Babylon, and turned aside to Borsippa, a city on the other side of the Euphrates… Here again he was persuaded by Anaxarchus the philosopher, to slight the predictions of the Magi as fallacious and uncertain."

**Appian *BC* 2.153 (White).**
> "…the Chaldeans urged him to postpone his entrance for the present. He replied with the iambic verse, 'He is the best prophet who can guess right.' Again, the Chaldeans urged him not to march his army into the city while looking toward the setting sun, but to go around and enter facing the east… being impeded by a lake and marshy ground, he disregarded this second prophecy also, and entered the city looking toward the west."

---

## 3. Timeline, 324–323 BCE (proleptic Julian)

| Date | Event | Source |
|---|---|---|
| early 324 (or late 325) | Calanus's pyre. Locations given: "in the country of Persis" (Arrian 7.3), "In Persia" (Plut. 69), Pasargadae (Strabo 15.1.68), frontier of Susianê (Diod. 17.107). | [V] |
| spring 324 | Susa weddings (Diod. 17.107.6; Arrian 7.4). | [V] |
| 8 May 324 | Partial lunar eclipse, visible at Babylon (umbral magnitude ≈0.94). | My computation |
| summer–autumn 324 | Opis mutiny; Hephaestion dies at Ecbatana. | Arrian 7.8–14 |
| 1 Nov 324 | Total lunar eclipse, Moon below the horizon at Babylon. | My computation |
| early spring 323 | The Chaldaean warning: Belephantes via Nearchus (Diodorus, Plutarch); in person beyond the Tigris (Arrian); "one of the Magi" and the Borsippa detour (Justin). Livius dates the entry to "April 323". | [V] |
| **28 Apr 323** | **Total lunar eclipse**, greatest at 09:10:44 UT1, umbral magnitude 1.430 [S, EclipseWise "−0322 Apr 28"]. My computation agrees (09:07 UT, 1.44). At Babylon it falls around local noon, so it was **invisible**. Using Livius's equation 29 Nisannu = 12 May, it falls on about **Nisannu 15**. | [S] + computation |
| 12 May 323 | Livius: "A solar eclipse was also possible on the 29th Nisannu (12 May)". My computation finds a marginal partial solar eclipse somewhere on Earth at this new moon, not visible from Babylon. | [V] Livius + computation |
| May 323 | Throne episode, "In May 323" per Livius. Marsh voyage and diadem (Arrian 7.22; Diod. 17.116.5–7). Lobeless livers (Arrian 7.18; Plut. 73). | [V] |
| ~1–2 June 323 | Medius's party; fever (Plut. 75.3; Arrian 7.24.4–25). | [V] |
| **11 June 323** | ADART −322 B, headed "[Year fourteen of Alexander, Month Two]": "**The twenty-ninth: The king died. Clouds.**" Livius argues that a day-type entry means 11 June, between morning and evening; Depuydt gives c. 4–5 pm. Plutarch/Aristobulus give "the thirtieth day of the month Daesius". The tablet also has a broken mention of "the Gate of Bêl", which Livius links to the Chaldaean advice. | [V] Livius |
| 7 Oct 323 | Partial solar eclipse, visible at Babylon in the afternoon [S, EclipseWise "−0322 Oct 07"; computation magnitude ≈0.6]. This matches Livius's "28 Ulûlu" date. | see §3a |
| 21 Oct 323 | Total lunar eclipse; the Moon rose eclipsed at Babylon. | My computation |

### 3a. Background and the Livius "28 Ulûlu" claim

**Gaugamela eclipse.** Livius quotes ADART −330 [V]:
> "Month Ulûlu, day 13: There was a lunar eclipse. It was completely covered at the moment when Jupiter set and Saturn rose. [...] During totality the west wind blew, during clearing the east wind. During the eclipse, deaths and plague occurred."

**The "eight years" omen.** Livius also quotes an EAE "29th Ahû-tablet" omen [V]:
> "If on either the 13th or 14th day of Ulûlu the moon is dark [...]: an intruder will [lacuna] with the princes of the west; for eight years he will exercise the kingship…"

**The 28 Ulûlu claim.** Livius goes on [V]:
> "Lingering doubts must have been removed when the Chaldaeans calculated that on 28 Ulûlu, there was to be an eclipse of the sun, the symbol of the Macedonian dynasty."

- **Livius cites no cuneiform text for this calculation.** The page's only reference is a general note crediting van der Spek 2003 ("I owe much to this article").
- The eclipse itself is real: 7 Oct 323, partial at Babylon, which falls at the end of Ulûlu.
- That the Chaldaeans *computed it in advance and acted on it* is Livius's reconstruction, not something a published tablet attests as far as I could check.
- Diodorus 2.31.6 says, conversely, that the Chaldaeans do not predict solar eclipses with precision.

**Was there a relevant lunar eclipse?** None was *visible* at Babylon in spring 323.
- The total eclipse of 28 April 323 fell in Nisannu. In the EAE month scheme Nisannu belongs to Akkad, i.e. Babylonia (§4; month I is among the months not found stated in SAA 8 / SAA 10, so this assignment is still [S]).
- It was invisible but computable. **No source I found, Livius included, links it to the episode.** That link is my own hypothesis.

---

## 4. Enūma Anu Enlil (EAE): structure and omen grammar

**Structure.** About 68–70 tablets in four sections:
- **Sîn (Moon)**, about 1–22; lunar eclipses are **15–22** (Rochberg-Halton 1988).
- **Šamaš (Sun)**, about 23–36.
- **Adad (weather)**, about 37–49.
- **Ištar (planets and stars)**, about 50–70; EAE 63 is the Venus Tablet.

The exact boundaries vary between sources [S]: Wikipedia "Enuma Anu Enlil"; CCP https://ccp.yale.edu/P461229 . Livius describes "seventy tablets of this Book of Heaven", whose scholars were "*tupsar Enuma Anu Enlil*" [V].

**Grammar.** Each entry has a protasis *šumma* ("If") + sky condition, followed by an apodosis giving the outcome for the king, the land, the army or the harvest.
- Eclipse protases vary by month, day, watch, the side where the shadow begins and clears, duration, colour, wind, and the planets present.
- George & Taniguchi (2024) argue most were generated by "a purely theoretical or speculative system" [S].

**Four lands.** The schemes below were first taken from search extracts [S: Koch-Westenholz 1995; Brown 2000; Jastrow]. Revision 3 checked each against the SAA 8 reports and SAA 10 letters on ORACC [V]. Amurru appears in Hunger's and Parpola's translations as "the Westland".
- **The principle.** SAA 8 316 (Munnabitu), o 3–5, https://oracc.museum.upenn.edu/saao/saa08/P238143/html [V]: "The evil of an eclipse affects the one identified by the month, the one identified by the day, the one identified by the watch, the one identified by the beginning, where (the eclipse) begins and where the moon pulls off its eclipse and drops it; these (people) receive its evil."
- **Quadrants of the disk:** right Akkad, left Elam, top Amurru, bottom Subartu. Verified [V], SAA 8 316 o 11–12: "The right side of the moon means Akkad, the left side of the moon means Elam, the upper part of the [moon means the Westl]and, the lower part of the moon means Subartu." The extracts had said that sources disagree on the orientation; SAA 8 316 gives right and left without saying from whose viewpoint.
- **Shadow direction:** S Elam, N Akkad, E Subartu, W Amurru. Consistent with ORACC [V]:
  - SAA 8 316 o 8–10: "(The moon) pulled the amount of its eclipse to the south and west; that is evil for Elam and the Westland. That it became clear from the east and north, is good for Subartu and Akkad."
  - SAA 8 469 (Bel-šuma-iškun), r 6, https://oracc.museum.upenn.edu/saao/saa08/P237316/html : "The eclipse of the moon which took place in Marchesvan (VIII) began [in the east]. That is bad for Subartu."
- **Day:** 13th / 14th / 15th / 16th = Akkad / Elam / Amurru / Subartu. The 14th, 15th and 16th are verified [V]; the 13th = Akkad was not found and stays [S].
  - 14th = Elam: SAA 8 487 (Nadinu), o 6–8, https://oracc.museum.upenn.edu/saao/saa08/P238060/html : "Iyyar (II) means Elam, the 14th day means Elam, the morning watch means [Elam]"; also SAA 8 004, 300, 336.
  - 15th = Amurru: SAA 8 174 ([B]amaya), r 1, https://oracc.museum.upenn.edu/saao/saa08/P336470/html : "Sivan (III) means the Westland; the 15th day means the Westland."
  - 16th = Subartu: SAA 8 102 (Akkullanu), o 2, https://oracc.museum.upenn.edu/saao/saa08/P336418/html : "The 16th day (refers to) Subartu ... [......]; but in truth, [it is] a bad omen for Akkad."
- **Watch: corrected.** The extracts gave evening / middle / morning = Akkad / Elam / Subartu. ORACC has **evening = Akkad** and **morning = Elam** [V]. No assignment of the middle watch was found.
  - SAA 8 004 ([Issar-šumu-ereš]), o 10, https://oracc.museum.upenn.edu/saao/saa08/P336570/html : "The morning watch means Elam; the 14th day means Elam; Sivan (III) means the Westland; the north wind means Akkade." The same assignment is in SAA 8 351 r 2 ("The morning watch (means) Elam"), SAA 8 103 r 2 and SAA 8 487 o 8.
  - SAA 8 535, r 9–10, https://oracc.museum.upenn.edu/saao/saa08/P236933/html : "The month Sivan (III) means the W[es]tland, the 15th day means the W[estland]; the evening watch means Akkad." The same is in SAA 8 300 r 15 and SAA 8 336 r 10–11.
  - The engine does not use the watch scheme (modules/babylonian/data/lands.json).
- **Month:**
  - I, V, IX = Akkad
  - II, VI, X = Elam
  - III, VII, XI = Amurru
  - IV, VIII, XII = Subartu
- **Month scheme on ORACC.** Seven months are stated in SAA 8 / SAA 10, and every one agrees with the scheme [V]. Months **I, VII, VIII, IX and XII** were not found stated, so for them the scheme is still [S]. No text was found that contradicts it.
  - II Iyyar = Elam: SAA 8 487 o 6–8 (quoted above).
  - III Sivan = Amurru: SAA 8 500 (Šuma-iddin), o 3, https://oracc.museum.upenn.edu/saao/saa08/P237299/html : "Sivan (III) means the Westland; it is bad for the Westland." Also SAA 8 004, 174, 300, 316, 336, 535; and SAA 10 26 (Issar-šumu-ereš), r 3'–5', https://oracc.museum.upenn.edu/saao/saa10/P333990/html : "the 14th day (signifies) the Eastland, the month Sivan (III) (signifies) the Westland, and the relevant 'decision' (pertains) to Ur."
  - IV Tammuz = Subartu: SAA 8 106 (Akkullanu), r 2, https://oracc.museum.upenn.edu/saao/saa08/P336384/html : "Tammuz (IV) means Subartu."
  - V Ab = Akkad: SAA 8 372 (Nabû-šuma-iškun), r 4–5, https://oracc.museum.upenn.edu/saao/saa08/P237891/html : "Ab (V) means Akkad. It is good for the king my lord."
  - VI Elul = Elam: SAA 8 251 (Nergal-eṭir), r 6, https://oracc.museum.upenn.edu/saao/saa08/P237863/html : "In Elul (VI) the moon will make an eclipse (concerning) Elam." This one is a prediction, not a "means" statement.
  - X Tebet = Elam: SAA 8 120 (Bulluṭu), o 4, https://oracc.museum.upenn.edu/saao/saa08/P336406/html : "Tebet (X) means Elam." Also SAA 8 472 o 6, https://oracc.museum.upenn.edu/saao/saa08/P237541/html : "Tebet (X) means Elam."
  - XI Shebat = Amurru: SAA 8 527, r 1–3, https://oracc.museum.upenn.edu/saao/saa08/P237311/html : "Shebat (XI) means the Westland [...] the 15th day means the Westland [......] bad for the Westland [......]."

**Example omens.**
1. "If on either the 13th or 14th day of Ulûlu the moon is dark [...]: an intruder will [...] with the princes of the west; for eight years he will exercise the kingship; he will conquer the enemy army; there will be abundance and riches in his path…" EAE, "29th Ahû-tablet", via Livius [V].
2. "(r 5) If the moon becomes visible on the 1st day: good for Akkad, bad for Elam and the Westland." SAA 8 373 (Nabû-šuma-iškun), r 5–7, https://oracc.museum.upenn.edu/saao/saa08/P237886/html [V]. SAA 8 372 r 1 has the same omen.
3. "[If on the 14th day the moon] is seen together with the sun: reliable speech; the land will become happy; [the cattle of Akkad] will lie in the steppe undisturbed." SAA 8 459 ([Bel-le'i, descend]ant of Egibi), o 1–2, https://oracc.museum.upenn.edu/saao/saa08/P237950/html [V]
4. "If the moon is surrounded by a halo, and Jupiter stands in it: the king will be shut up." SAA 8 370 (Nabû-šuma-iškun), o 1–2, https://oracc.museum.upenn.edu/saao/saa08/P237883/html [V]. The report goes on (o 3–4): "(But) its halo was not closed; (so) it does not portend evil."
5. **Jupiter in an eclipse.** "If during the eclipse, Jupiter stands there: well-being for the king, a famous noble will die in his stead." SAA 10 90 (Akkullanu), r 10'–11', https://oracc.museum.upenn.edu/saao/saa10/P333998/html [V]. Akkullanu quotes it as what "the Ser[ie]s itself has said … in connection with this Nisan (I) eclipse", in a letter about the substitute king.
   - Revision 2 had the wording "If an eclipse (of the moon) takes place and the planet Jupiter is present in that eclipse, the king is safe; a noble dignitary will die in his stead", quoted secondhand (brewminate.com) as EAE 20. **The data now uses the attested wording above.**
   - The same omen in the reports [V]:
     - SAA 8 300 (Zakir), r 12, https://oracc.museum.upenn.edu/saao/saa08/P240140/html : "[If in its eclipse] Jupiter stands there: well-being for the king; a famous noble will die in his stead."
     - SAA 8 535, r 5–6, https://oracc.museum.upenn.edu/saao/saa08/P236933/html : "[If in this eclipse] Jupiter stands there: well-being for the king; [in his stead, a] famous [noble] will die."
     - SAA 8 316 (Munnabitu), r 3–4, applied to an observed eclipse: "In the eclipse [of the moon] Jupiter stood there: well-being for the king, a famous important person will die in his stead. The king should have much trust in this omen."
   - Related [V]:
     - SAA 8 502, r 10–11, https://oracc.museum.upenn.edu/saao/saa08/P238776/html : "Jupiter will stand in its eclipse; well-being for the king my lord."
     - SAA 10 57 (Balasî), https://oracc.museum.upenn.edu/saao/saa10/P334489/html : "The king sho[uld not] be afraid of this eclipse! The planets Jupiter, Venus and [Sa]turn were present [during the eclipse]."
     - SAA 10 75 (Nabû-ahhe-eriba), https://oracc.museum.upenn.edu/saao/saa10/P334278/html : "The planets Jupiter and Venus were present during the eclipse, until it cleared. With the king, my lord, (all) is well; it is evil for the Westland."
   - **The tablet number.** None of these texts gives a tablet number: SAA 10 90 says only "the Series". SAA 8 535's primary publication is Rochberg-Halton's ABCD (pp. 280f.), the edition of the eclipse tablets EAE 15–22. "EAE 20" for this omen still rests on the secondhand quotation [S]; the engine's text does not print a tablet number.
6. "If an eclipse becomes obscured from its centre all at once [and] clear all at once: a king will die, destruction of Elam." Old Babylonian, George & Taniguchi 2024, via Live Science [S]
7. An eclipse beginning in the south and clearing → "downfall of Subartu and Akkad". Same source [S, paraphrase]
   - The Neo-Assyrian omen quoted in SAA 8 004, r 4, https://oracc.museum.upenn.edu/saao/saa08/P336570/html , reads differently [V]: "If an eclipse begins in the south and clears in the north: fall of Elam; it will not come close to Akkad."

**Substitute king (*šar pūḫi*).**
- **The rite.** Known from Neo-Assyrian letters (SAA 10; Parpola 1983) and Lambert's ritual fragment. A substitute is enthroned, the king withdraws, and the evil falls on the substitute.
- **SAA 10 352** (Mar-Issar, "Burial of the Substitute King"), https://oracc.museum.upenn.edu/saao/saa10/P334301/html [V]. Verified: the substitute is Damqî.
  - o 5–12: "[Damqî], the son of the prelate of Akka[d], who had ru[led] Assyria, Babylon(ia) [and] all the countries, [di]ed with his queen on the night o[f the xth day as] a substitute for the king, my lord, [and for the sake of the li]fe of Šamaš-šumu-uki[n]. He went to his fate for their redemption."
  - o 13ff.: "We prepared the burial chamber. He and his queen were decorated, treated, displayed, buried and wailed over. The burnt-offering was made, all portents were cancelled…"
  - r 10ff.: "…still, during the (validity) period of the eclipse and the approach of the gods he may not go into open country."
  - r 18ff.: "When [an eclipse] afflicting Babylonia takes place, [he] may serve as a substitute for the king, my lord…"
  - The name is restored at o 5 but preserved at b.e. 24 (ORACC transliteration {1}SIG₅-i), in the passage translated "…a prophetess had prophesied, saying to the son of the prelate, Damqî: 'You will take over the kingship!'" The sender's name is restored in o 1; ORACC's catalogue gives the sender as Mar-Issar.
- **SAA 10 90** (Akkullanu, "Why did the King Enthrone a Substitute?"), https://oracc.museum.upenn.edu/saao/saa10/P333998/html [V].
  - o 5ff.: "Concerning the substitute image about which the king, [my lord], wrote to his servant: 'It was sitting (on the throne) in the city of Akkad from the 14th of Tammuz (IV) till the 5th of Ab (V)' — for what purpose did they act in this way?"
  - r 7'ff.: "Per[haps the king s]ays: 'What is the subst[itu]te (then)?' — the Ser[ie]s itself has said (as follows) in connection with this Nisan (I) eclipse: 'If during the eclipse, Jupiter stands there: well-being for the king, a famous noble will die in his stead.'" This is the Jupiter omen of example 5.
- **Livius's reading** [V]: "Probably, the astronomers and their colleagues staged the ancient ritual known as the 'substitute king'". Livius lists two weak points:
  1. "our Greek sources don't mention any ritual";
  2. "we have no evidence for Babylon itself: the palace archive … has not yet been excavated".
- **Other views.** Smelik, van der Spek and Bowden take the identification seriously; others doubt it [S].
- **Source differences:**
  - Diodorus and Plutarch have the man killed on the seers' advice.
  - Arrian reports only torture.
  - Plutarch's man is a Messenian freed by "Serapis".
  - Diodorus's is a "native" kept in bonds.
- **The forum "throne of Alexander" tablet** remains unverified; do not use it.

---

## 5. Calanus (Kalanos)

**Identity.**
- Plut. 65.3 [V]: "His real name was Sphines, but because he greeted those whom he met with 'Cale,' the Indian word of salutation, the Greeks called him Calanus." Bosworth (1998) argues the name is an artefact of interpreting (per Thayer's note).
- Nearchus (Strabo 15.1.66) [V]: "the Brachmanes engaged in affairs of state… but that the other sophists investigate natural phenomena; and that Calanus is one of these". So the earliest witness does **not** call him a Brahmin.
- Modern positions:
  - Brahmin: common in reference works [S].
  - Early Buddhist: Halkias 2015 [V abstract].
  - Jain: generally rejected [S].
  - Ājīvika: no solid source found.

**Character.**
- Megasthenes, in Arrian 7.2.4 [V]: Calanus "had very little power over his desires".
- Megasthenes, in Strabo 15.1.68 [V]: "suicide is not a dogma among the philosophers"; Calanus was "a man who was without self-control and a slave to the table of Alexander".

**The prophecy** [V]:
- Arrian 7.18.6: "he would meet him at Babylon and there salute him". It is reported, and was treated as a divine sign only in hindsight.
- Plut. 69.3: "the king, whom, he declared, he should soon see in Babylon".
- Cicero *Div.* 1.47: "'Thank you, nothing, except that I shall see you very soon.' So it turned out, for Alexander died in Babylon a few days later." Cicero 1.64–65 classes it with the foreknowledge of the dying.
- **Diodorus 17.107 has no prophecy.**

**No ancient source gives any calendrical, astral or jyotiṣa basis for it.**
- The ancient framing is a deathbed or holy-man prophecy (Cicero) or hindsight (Arrian).
- Horoscopic astrology reached India later, via Greek material (*Yavanajātaka*, CE era).
- **Suggestion:** if it is represented at all, quote it with its sources and that framing, and compute nothing from it.

---

## 6. Implications for the backup engine

- **Firmly grounded:** EAE-style "If X: Y" readings of lunar and solar eclipses and planetary phenomena. These are keyed by month, day, watch, direction or quadrant to the four lands, and by Jupiter's presence.
- **Scope:** they concern king and land, not individuals.
- **The 323 narrative pattern:** a portent is computed or observed, mapped to a land and its king, and answered by ritual remedy (tomb of Belus; avoiding the west; a substitute). Diodorus 17.112 and 2.30–31 are the classical descriptions of it.

---

## 7. Changes from revision 1

- **Arrian 7.24.** I had written that the man was "tortured and killed". Arrian says only that he was put "to the torture". The killing is in Diodorus 17.116 and Plutarch 74.1.
- **Diodorus 17.107.**
  - Welles spells the name **Caranus** and places the pyre at the frontier of Susianê. It has no Babylon prophecy.
  - Diodorus 17.116 also contains the diadem-in-the-swamp portent, not just Arrian 7.22.
- **Diodorus 2.30.7.** Oldfather's wording is "hold chief authority", not "lords". Added 2.31.2 (predictions "also to Alexander") and 2.31.6 (no precise solar-eclipse prediction).
- **Arrian 7.18.6** wording corrected: "parting salutation … meet him at Babylon and there salute him". Added Arrian's hindsight comment.
- **Arrian 7.17.** The temple was "razed … by Xerxes" (Diodorus says "the Persians").
- **Plutarch 73.1.** Corrected to "advised that Alexander should keep away from Babylon". Exact "Ah me! … a forcible omen!", lion and ass, and 74.1 wording added. Plutarch puts the Calanus pyre "In Persia". Death date "thirtieth day of the month Daesius" added.
- **Justin.** Verified: "one of the Magi" and Borsippa.
- **Appian.** Verified full passage, including "looking toward the setting sun" and the jeering at the Chaldeans.
- **Strabo.** Verified 15.1.68 (Pasargadae, Megasthenes' censure). New 15.1.66: Nearchus puts Calanus among the non-Brachmane sophists.
- **Cicero 1.47.** Verified Falconer wording, "Thank you, nothing, except that I shall see you very soon".
- **Astronomical Diary −322 B.**
  - Exact Livius wording is "The twenty-ninth: The king died. Clouds."
  - The tablet is dated "Year fourteen of Alexander". The earlier "Philip III year 1" phrasing was dropped.
  - The broken mention of "the Gate of Bêl" was noted.
- **Livius "28 Ulûlu".** Confirmed that Livius says it, and that **no cuneiform source is cited** (only a general credit to van der Spek 2003). Added Livius's "29th Nisannu (12 May)" solar-eclipse possibility, with my check of it.
- **New quotations from Livius:** the EAE "29th Ahû-tablet" eight-year omen and the ADART −330 eclipse text.
- **Halkias.** Claim confirmed from the abstract.
- **Still [S] at revision 2:** all SAA 8 / SAA 10 / EAE 20 items and the EclipseWise figures. The SAA items were checked on ORACC in revision 3 (§8).

---

## 8. Changes from revision 2 (ORACC)

- **How ORACC was reached:** see the top of this file.
- **Verified [V]:** SAA 8 373 r 5–7, SAA 8 459 o 1–2 and SAA 8 370 o 1–2. The wording and line numbers were as given; URLs added (§4, examples 2–4).
- **The Jupiter-in-eclipse omen.** It is attested on ORACC with different wording from the secondhand "EAE 20" quotation. The primary form is SAA 10 90 r 10'–11', where Akkullanu quotes "the Series": "If during the eclipse, Jupiter stands there: well-being for the king, a famous noble will die in his stead." It recurs in SAA 8 300 r 12, SAA 8 535 r 5–6 and SAA 8 316 r 3–4. The data and module docs now use the SAA 10 90 wording. The tablet number (EAE 20) is not given on ORACC and stays [S] (§4, example 5).
- **SAA 10 352:** verified. Mar-Issar reports the death and burial of the substitute Damqî and his queen (§4).
- **Four lands:**
  - The quadrants are verified (SAA 8 316).
  - Shadow direction is consistent with SAA 8 316 and 469.
  - Days: 14th Elam, 15th Westland and 16th Subartu are verified; the 13th is not found.
  - **Watch corrected:** morning = Elam, not Subartu (SAA 8 004, 103, 351, 487); evening = Akkad. The middle watch was not found.
  - Month scheme: II, III, IV, V, VI, X and XI are attested and agree with it. I, VII, VIII, IX and XII were not found stated and stay [S].
- **Example 7** (Old Babylonian, [S]): the Neo-Assyrian south-to-north omen of SAA 8 004 r 4 is added for comparison.
- **Still [S]:** the 13th-day and middle-watch assignments, months I, VII, VIII, IX and XII of the month scheme, the EAE 20 tablet number, the George & Taniguchi items and the EclipseWise figures.
