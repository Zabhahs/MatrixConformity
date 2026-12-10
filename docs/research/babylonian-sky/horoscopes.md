# Babylonian Sky Backup: Research Report for Implementation

Scope: what the cuneiform horoscopes and nativity omens contain, how to compute an equivalent reading with the repo's Swiss Ephemeris (`modules/astrofait/`), and what remains unverified.

**Method and limits.** WebFetch could not reach the target sites from this session (astro.com, en.wikipedia.org and caeno.org failed DNS, so the network allowlist blocks them). All web evidence below therefore comes from WebSearch result extracts. I did not read full pages. To make up for this I did three things:
- read the Swiss Ephemeris source in the repo directly (`modules/astrofait/sweph.h`, `swephexp.h`, `sefstars.txt`);
- compiled it in the scratchpad and ran checks: ayanamsha values, Normal Star coordinates, and recomputing three ancient horoscopes;
- marked every statement I could not confirm against a source extract as **[unverified]** and listed them all in §9.

Fidelity warning: omen wording quoted as "per search extract" is close to the source but not checked letter by letter. Check every apodosis against Sachs 1952 (JCS 6:49–75) or Rochberg 1998 before it ships as reading text.

---

## 1. The horoscope corpus

### 1.1 Size, date range, provenance
- Rochberg, *Babylonian Horoscopes* (Transactions of the American Philosophical Society 88/1, 1998, xi+164 pp.) edits all known cuneiform horoscopes plus the related "birth notes", 32 texts in total ([Penn Press](https://www.pennpress.org/9780871698810/babylonian-horoscopes/); [NYU AWDL scan](https://sites.dlib.nyu.edu/viewer/books/isaw_aphs000011/1)).
- Rochberg distinguishes **23 horoscopes from Babylon and 5 from Uruk**, which differ in construction and formulation (Rochberg 1998, via [Pilloni 2024, JANEH](https://www.degruyterbrill.com/document/doi/10.1515/janeh-2023-0014/html) and the [Scribd copy](https://www.scribd.com/document/1004630834/Babylonian-Horoscopes-by-Francesca-Rochberg)). A French survey counts 28 preserved tablets ([Sophia Historica](https://www.sophiahistorica.com/article/babylone-invente-horoscope-tablettes-cuneiformes)).
- **Date range.** The earliest texts are BH 1 and BH 2 (410 BCE, from Babylon and Nippur). The rest fall between 298 and 69 BCE. Robson notes that the earliest texts are different in kind: their nativity data are eclipses, conjunctions and other ominous events. The Seleucid and Parthian texts list the Sun, the Moon and the five planets for the birth day (E. Robson, review of Rochberg 2004, [BMCR 2005.06.29](https://bmcr.brynmawr.edu/2005/2005.06.29/)).
- **Key tablets:**
  - **Text 1 = AO 17649 (Louvre).** "Tebetu the 24th, in the last part of night of the 25th, year 13 of Darius, the child was born" = −409 Jan 12/13 (Rochberg 1998, Text 1, pp. ~51–53, per [epdf extract](https://epdf.pub/babylonian-horoscopes-transactions-of-the-american-philosophical-society.html); Hunger & Pingree 1999 call it "the earliest nativity omen or 'horoscope' that we have").
  - **AB 251 (Bodleian, Oxford).** Published by R. C. Thompson in 1927. It is dated 29 April −409 (often quoted as 410 BCE) and contains the "lacking in wealth" prediction ([search extracts citing Rochberg 1998 and smoe.org](http://www.smoe.org/arcana/diss1.html)).
  - **Text 10 = MLC 2190 (Yale), the "Horoscope of Aristokrates".** From Uruk, dated S.E. 77 = −234 June 2/3, first published by Sachs in JCS 6:60–61 (Rochberg 1998 catalogue via epdf extract; [ISAW exhibit](https://isaw.nyu.edu/exhibitions/time-cosmos/objects/late-babylonian-cuneiform)).

### 1.2 Structure (elements, in typical order)
1. **Date.** Regnal year (Achaemenid) or Seleucid Era (S.E.) year; Babylonian month and day; part of the night or day ("last part of the night", "middle of the night", "beginning of the night"). One text gives "in the 7th hour the child was born" (Rochberg 1998, via epdf extract).
2. **"The child was born"** (Uruk texts may name the client, e.g. Aristokrates).
3. **Positions** of the Moon, Sun, Jupiter, Venus, Mercury, Saturn and Mars, usually by sign only. The Uruk texts give degrees to within about half a degree. The Babylon texts give the Moon's distance in cubits from the nearest Normal Star but do not quantify planets within their signs (Robson, [BMCR](https://bmcr.brynmawr.edu/2005/2005.06.29/)). Positions are computed, not observed (Rochberg 1998 via epdf extract).
4. **Planetary visibility remarks**, e.g. Mercury "which had set, was (still) invisible"; in AO 17649, "Kislimu, around the 15th, Mercury's first visibility in the east behind (east of) Gemini" ([astrologicalsociety.us transcription](https://www.astrologicalsociety.us/babylonian-horoscopes/babylonian-horoscopes.html); epdf extract).
5. **"Lunar Three"**, which Sachs named, as defined in Hunger, *Diaries* VII ([extract](https://www.ciando.com/img/books/extract/3700177348_lp.pdf)):
   - the length of the previous month (29 or 30 days);
   - the date of the mid-month **na** (sunrise to moonset);
   - the date of **KUR** (last lunar visibility).
   These "appear to be essential for all the horoscopes from Babylon", but **no Uruk horoscope includes them** (search extract summarising Rochberg 1998 and the Durham Goal-Year thesis).
6. **Nearest solstice or equinox.** "Most horoscopes include the date of the solstice or equinox closest to the birth", never more than about 2 months away (Rochberg 1998 via [archive.org text](https://archive.org/stream/bub_gb_dSELAAAAIAAJ/bub_gb_dSELAAAAIAAJ_djvu.txt)). For example, AO 17649 has "Tebetu 9 solstice" (astrologicalsociety.us).
7. **Eclipses** (lunar or solar) near the birth, cited "presumably for what they contribute to the interpretation" (Rochberg 1998, search extract).
8. **bīt niṣirti / KI.** "Born in the *bīt niṣirti* (secret house) of planet X" appears in Babylon texts 3, 6, 8, 13, 15 and 18; the Uruk texts use **KI** ("place"). In Babylon the term follows directly after the solstice or equinox entry. Pilloni hypothesises that it corresponds to the Greek "Terms" (Pilloni 2024, [JANEH](https://www.degruyterbrill.com/document/doi/10.1515/janeh-2023-0014/html)).
9. **Predictions**, rarely. They are phrased as omen apodoses from the nativity omen tradition (Rochberg 1998; Robson BMCR).

**No ascendant.** Scholars agree that the horoscopos (ascendant) is not found in the cuneiform sources. In Text 9, a sign labelled KI has been read as the rising sign, but Pilloni shows that on Rochberg's date Aquarius was *setting*, not rising. He concludes KI is probably unrelated to the ascendant ([Pilloni 2024](https://www.degruyterbrill.com/document/doi/10.1515/janeh-2023-0014/html); [ResearchGate](https://www.researchgate.net/publication/380630014)).

### 1.3 Example texts

**(a) AO 17649 (Text 1), Babylon, −409 Jan 12/13** (Rochberg's translation, partial):
> "Tebetu the 24th, in the last part of night of the 25th, year 13 of Darius, the child was born. … Kislimu, around the 15th, Mercury's first visibility in the east behind Gemini … Tebetu 9 solstice …"

**(b) AB 251, −409 April 29** (Sachs's translation as transmitted; wording **[unverified]**):
> "…(son of) Šumu-uṣur … was born. At that time the Moon was below the 'horn' of the Scorpion, Jupiter in Pisces, Venus in Taurus, Saturn in Cancer, Mars in Gemini. Mercury, which had set, was (still) invisible. … He will be lacking (in) property … His food (?) will not [suffice] for his hunger (?). The property of his youth will not [last?]. The 36th year (or: 36 years) he will have property. (His) days will be long."

Sources: [smoe.org](http://www.smoe.org/arcana/diss1.html) and the Rochberg excerpt in search extracts; Rochberg notes that Text 32 has two birth dates 36 years apart.

**Recomputation check (mine).** With Swiss Ephemeris in Moshier mode, `SE_SIDM_BABYL_HUBER`, for −409 Apr 29 00h UT:
- Moon 25.7° Libra (just west of the Scorpion's head stars), Jupiter 27.9° Pisces, Venus 23.8° Taurus, Saturn 20.0° Cancer, Mars 25.7° Gemini;
- Mercury 19° Aries, 22° from the Sun, so plausibly invisible.

This matches the list exactly. For AO 17649's date (−409 Jan 13), the same list fails: Venus is in Capricorn and Mars in Aries. Some websites attach this planet list to the Tebetu text (astrologicalsociety.us); the recomputation shows it belongs to AB 251.

**(c) MLC 2190 (Text 10), "Aristokrates", Uruk, S.E. 77 Simanu (−234 June 2/3).** Wording partly **[unverified]**; the confirmed parts are the date, the Moon in Leo, the Sun at 12;30° Gemini, Jupiter at 18° Sagittarius, and the Jupiter prediction (Robson BMCR; astrologicalsociety.us):
> "Year 77, Simanu, (night of) the 5th, Aristokrates was born. That day: Moon in Leo. Sun 12;30° Gemini. The Moon set its face from the middle toward the top; (the relevant omen:) 'If from the middle toward the top it sets its face …' [apodosis disputed in extracts]. Jupiter 18° Sagittarius. The place of Jupiter: (his life will be) regular, well; he will become rich, he will grow old, (his) days will be long. Venus 4° Taurus. The place of Venus: wherever he goes it will be favourable; he will have sons and daughters. Mercury in Gemini, with the Sun. The place of Mercury: the brave one will be first in rank, he will be more important than his brothers. Saturn 6° Cancer. Mars 24° Cancer. …"

Robson renders the Jupiter line as "The place of Jupiter: prosperous, at peace, his wealth will be long lasting, long days" ([BMCR](https://bmcr.brynmawr.edu/2005/2005.06.29/)). Note that the apodoses attached to "the place of Jupiter/Venus/Mercury" reuse the TCL 6 14 "when planet X has come forth" apodoses (§2.1). A later study says the Venus and Mercury statements in another text "are paralleled in the horoscope MLC 2190" (epdf extract).

**Recomputation check (mine, Huber zodiac, −234 Jun 3 01h UT).** Text values in brackets:

| Body | Computed | Text |
|---|---|---|
| Sun | 13.5° Gemini | 12.5° Gemini |
| Moon | 5.8° Leo | Leo |
| Jupiter | 20.0° Sagittarius | 18° Sagittarius |
| Saturn | 0.6° Cancer | 6° Cancer |
| Mars | 25.5° Cancer | 24° Cancer |
| Venus | 27.8° Aries | 4° Taurus |
| Mercury | 22° Taurus | Gemini |

Ancient computed positions are off by up to about 6°. This matters for "fidelity": the modern engine will be *more* accurate than the scribes.

---

## 2. Nativity omens (reading text)

### 2.1 TCL 6 14 (Uruk; Sachs 1952 appendix; Rochberg 1998)
TCL 6 14 is an Uruk tablet that mixes "pseudo-horoscopic" omens (a planet "comes forth" at the birth) with zodiacal-sign omens. Lines 27–33 run through the luminaries and planets in order (Moon, Sun, Jupiter, Venus, Mercury, Saturn, Mars); see [Sophia Historica](https://www.sophiahistorica.com/article/babylone-invente-horoscope-tablettes-cuneiformes), [smoe.org](http://www.smoe.org/arcana/diss1.html), and Rochberg 1998 (TCL 6 14:27–38). The *Path of the Moon* extract cites Sachs JCS 6 p. 66 for the Jupiter line.

| # | Protasis "If a child is born when … has come forth" | Apodosis (Sachs's translation as transmitted) | Status |
|---|---|---|---|
| 27 | the Moon | "(his life will be) bright, excellent, regular and long" | confirmed in extract |
| 28 | the Sun | damaged in source | confirmed damaged |
| 29 | Jupiter | "(his life will be) regular, well; he will become rich, he will grow old, (his) days will be long" | confirmed in extract |
| 30 | Venus | "(his life will be) exceptionally (?) calm; wherever he goes it will be favourable; (his) days will be long" | confirmed in extract |
| 31 | Mercury | "he will be brave, (and) acknowledged (?), he will be superior to his brothers (?)" | **[unverified]**; extract confirms only that the line exists |
| 32 | Saturn | "(his life will be) dark, obscure, sick and constrained" | confirmed in extract |
| 33 | Mars | "……, hot (?) temper (?)" (badly broken) | confirmed in extract |

Zodiacal-sign line: "the place of Leo: he will grow old" (TCL 6 14 obv. 23, per the Rochberg 1998 excerpt). Rochberg says the sign formula is "born in the region of sign X" (Rochberg 2004, [LoC sample](https://catdir.loc.gov/catdir/samples/cam051/2004043566.pdf)).

### 2.2 LBAT 1593 (BM 35402; Kugler 1907; Reiner 2000)
The obverse gives physical features of a child born in a given sign (astro-physiognomy, preserved for Libra, Sagittarius and Aquarius). The reverse gives "born in the region of sign X" fates ([Monroe 2019](https://willismonroe.com/posts/2019/11/babylonian-horoscopes/); Reiner 2000 as cited there). Preserved lines per search extracts:

| Sign | Apodosis | Status |
|---|---|---|
| Gemini | "[…] will speak the truth; justice, collecting accounts" | restored, partial |
| Leo | "… will beat him down" | partial |
| Virgo | lacuna | missing |
| Libra | "true or untrue, Šamaš will treat him evilly" | extract |
| Scorpius | "… she will be sorceress, she will be joyous, …, a widow and will die by scorpion, a giant" | extract, broken |
| Sagittarius | "(he will be expert in) shooting the bow, riding horses, submerging himself in the river, collecting accounts" | extract |
| Aquarius, Pisces | partly preserved, wording not obtained | **[unverified]** |
| Aries, Taurus, Cancer, Capricorn | not obtained | **[unverified]** |

**Implementation note.** No source extract says which body "born in the region of X" refers to. Rochberg presents it as the sign "of birth"; whether that means the Moon's sign or the Sun's is not stated in anything I could reach. **[Unverified]**; do not hard-code a claim either way in the reading text.

### 2.3 Moon-condition omens
- The horoscopes quote lunar omens, e.g. "the Moon set its face from the middle toward the top" (MLC 2190).
- Lunar eclipses appear in the horoscopes as ominous context. The lunar-eclipse omens themselves are in *Enūma Anu Enlil* 15–22, edited by Rochberg-Halton 1988 ([IsisCB](https://data.isiscb.org/isis/citation/CBB000065089/)); their apodoses are about kings and lands, not individuals.
- I found **no attested nativity apodosis for "child born during a lunar eclipse"**. Rochberg 1998 notes only one lunar omen "that seems to concern an individual [and] may reflect a nativity omen not otherwise yet known".
- **Recommendation:** report eclipses as celestial facts ("in this month the Moon was eclipsed / an eclipse passed by"). Do not invent an apodosis.

---

## 3. The sidereal zodiac

### 3.1 Signs
Equal 30° signs, sidereal. The uniform zodiac was introduced between −408 and −397, "probably within a very few years of −400" (Britton 2010, *Archive for History of Exact Sciences* 64:617–663; summary via [Semantic Scholar](https://www.semanticscholar.org/paper/da3fa340c863bc253b0aad7bbed693d5f875676f), [PhilPapers](https://philpapers.org/rec/BRISIB)). The abbreviations below follow the [CDLI wiki](https://cdli.ox.ac.uk/wiki/doku.php?id=akkadian_astronomy). Full names and meanings follow [Wikipedia, Babylonian star catalogues](https://en.wikipedia.org/wiki/Babylonian_star_catalogues) and [astronoo](https://astronoo.com/en/mesopotamian-astronomy.html). Akkadian readings are **[unverified]** beyond the logograms.

| # | Sign | Full name | Late abbreviation | Meaning |
|---|---|---|---|---|
| 1 | Aries | (MUL.)LÚ.ḪUN.GÁ | ḪUN | Hired Man |
| 2 | Taurus | MUL.MUL | MÚL | The Stars (Pleiades) |
| 3 | Gemini | MAŠ.TAB.BA.GAL.GAL | MAŠ (MAŠ.MAŠ) | Great Twins |
| 4 | Cancer | AL.LUL | ALLA / KUŠU₂ | Crab |
| 5 | Leo | UR.GU.LA | A | Lion |
| 6 | Virgo | AB.SÍN | ABSIN | Furrow |
| 7 | Libra | ZI.BA.AN.NA | RÍN | Scales |
| 8 | Scorpius | GÍR.TAB | GÍR(.TAB) | Scorpion |
| 9 | Sagittarius | PA.BIL.SAG | PA | Pabilsag (a god) |
| 10 | Capricornus | SUḪUR.MÁŠ | MÁŠ | Goat-fish |
| 11 | Aquarius | GU.LA | GU | Great One (Gula) |
| 12 | Pisces | KUN.MEŠ (zibbātu) | zib | Tails |

### 3.2 System A and System B
In lunar System A the vernal equinox is placed at Aries 10°; in System B at Aries 8°. This is the standard result of Neugebauer (*ACT* 1955 / *HAMA* 1975). I could not confirm it in a search extract **[unverified]**, though Britton's Part II addresses System A versus System B lunar anomaly.

My computation with the Huber zodiac shows where the actual tropical 0° Aries fell in Babylonian sidereal longitude:

| Year | Sidereal position of tropical 0° Aries |
|---|---|
| −400 | 8.6° |
| −300 | 7.2° |
| −200 | 5.9° |
| −100 | 4.5° |
| 0 | 3.1° |

So the schematic 10° and 8° norms are fixed conventions, not the true equinox.

### 3.3 Swiss Ephemeris modes
Definitions are read from `modules/astrofait/sweph.h` (the `ayanamsa[]` table, comments included). Values were computed by me with the repo library (`swe_get_ayanamsa_ex_ut`, `SEFLG_SWIEPH`); for −400 and −100, read the displayed value as negative, i.e. value − 360°.

| Mode (id) | Definition in source | Ayan. −400 | Ayan. −100 | Ayan. 2000 | Ayan. 2026 |
|---|---|---|---|---|---|
| FAGAN_BRADLEY (0) | SVP 335°57′28.64″ at B1950 (Spica 29°06′05″ Virgo) | −8.61 | −4.46 | 24.736 | 25.105 |
| BABYL_KUGLER1 (9) | −5.66667° at JD 1684532.5 (−100) | −9.82 | −5.67 | 23.530 | — |
| BABYL_KUGLER2 (10) | −4.26667° at −100 | −8.42 | −4.27 | 24.930 | — |
| BABYL_KUGLER3 (11) | −3.41667° at −100 | −7.57 | −3.42 | 25.780 | — |
| BABYL_HUBER (12) | −4.46667° at −100; Huber, *Centaurus* 5 (1958) 192–208 | −8.62 | −4.47 | 24.730 | 25.098 |
| BABYL_ETPSC (13) | Mercier: η Psc culminates with the zero point; −5.079167° at JD 1673941 | −8.83 | −4.68 | 24.519 | 24.887 |
| ALDEBARAN_15TAU (14) | Aldebaran at 15°00′ Taurus in year −100 | −8.60 | −4.45 | 24.755 | 25.124 |
| BABYL_BRITTON (38) | −3.2° at JD 1721057.5 (year 0); Britton 2010 p. 630 | −8.74 | −4.59 | 24.612 | 24.981 |

Source comments note that modes 9–12 "have been wrong for many years" until they were fixed on 14 Sept 2018, and that all Babylonian modes carry `prec_offset = -1` (correction "unclear or has not been investigated").

**Scholarly basis.** Britton estimates the zodiac's constant at **3.20° ± 0.1°**, "scarcely different from Huber's 3.08°". Huber's relation is λ_Bab = λ_trop + 4°28′ − (T+100)/71.6, where T is the astronomical year ([Steele 2018, *MAA* 18(4):97–105](https://www.maajournal.com/index.php/maa/article/download/652/583); Britton 2010). The SE Huber mode reproduces exactly this: ayanamsha = −4°28′ at −100.

**Check.** At −300, with the Huber mode, Aldebaran is at 15.03° Taurus, Regulus at 5.25° Leo, Spica at 29.14° Virgo and Antares at 15.04° Scorpius. With Britton, all are 0.118° larger; with Fagan-Bradley, 0.007° smaller.

---

## 4. Planets and gods

| Body | God | Late Babylonian writing (Diaries) | Other names | Valence | Colour evidence |
|---|---|---|---|---|---|
| Moon | Sîn (Nanna) | 30 (ᵈ30) / sin | — | — | — |
| Sun | Šamaš | UTU | — | — | — |
| Jupiter | Marduk | MÚL.BABBAR ("White Star") | Sagmegar (reading and meaning uncertain) | benefic **[unverified]** | "white" (by name) |
| Venus | Ištar | Dele-bat (Dilbat; meaning unknown) | — | benefic **[unverified]** | — |
| Mercury | Nabû | GU₄.UD (Šiḫṭu, "jumping") | — | ambivalent **[unverified]** | — |
| Saturn | Ninurta (also "star of the Sun" in omens **[unverified]**) | GENNA | Kayyamānu ("steady") | malefic **[unverified]** | — |
| Mars | Nergal | AN (in Late Babylonian texts **[unverified]**) | Ṣalbatānu (meaning unclear); mul SA₅ "red star" | malefic; "False/Strange planet", ill-boding | red (MUL.APIN: red, bright) |

Sources:
- Names and meanings: D. Brown, *Mesopotamian Planetary Astronomy-Astrology* (Cuneiform Monographs 18, 2000), [PDF](https://sumerianastrology.com/wp-content/uploads/2024/08/Mesopotamian-Planetary-Astronomy-Astrology-Brown-Mesopotamian-Astrology.pdf). Brown also notes that in GSL l.168 "the white star" is Mars, and that *mulbabbar* was a name of both Jupiter and Mars before 612 BC.
- Further name evidence and colours: Kasak & Veede, *Folklore* 16, [PDF](https://www.folklore.ee/folklore/vol16/planets.pdf). They state "we cannot identify a clear, single tradition of colours for the planets."
- Valence: Rochberg-Halton, "Benefic and malefic planets in Babylonian astrology", in *A Scientific Humanist: Studies in Memory of Abraham Sachs* (1988), pp. 319–324 or 323–328; sources disagree ([IsisCB](https://data.isiscb.org/isis/citation/CBB000030613/)). I found only the citation, so the exact classification is **[unverified]**. It is, however, consistent with the TCL 6 14 apodoses above: Jupiter and Venus favourable, Saturn dark, Mars hot-tempered, Mercury "brave".

The fixed listing order Moon–Sun–Jupiter–Venus–Mercury–Saturn–Mars is used in both the horoscopes and TCL 6 14 (§1.3, §2.1). Use it for output order.

---

## 5. Normal Stars and the Three Paths

### 5.1 Normal Stars
Normal Stars are reference stars spread unevenly in a band around the zodiac and used to report Moon and planet positions ("x cubits in front of/behind/above/below star Y") ([Wikipedia, Babylonian star catalogues](https://en.wikipedia.org/wiki/Babylonian_star_catalogues)). The standard list is in Sachs–Hunger, *ADART* I, 17–19, and Hunger–Pingree 1999, 148–149. The All Skies Encyclopaedia says a complete list "has not been established" ([ASE, MUL₂.ŠID.MEŠ](https://ase.exopla.net/index.php/MUL2.%C5%A0ID.ME%C5%A0)).

The list below is the commonly cited 32-star set. The identifications marked ✔ were confirmed in a source extract; the rest are from the standard list as I recall it and are **[unverified]**. Longitude and latitude were computed by me from `sefstars.txt` in the Huber frame for −300. The "SE key" column is the name to pass to `swe_fixstar2_ut`. HIP numbers are from memory; check them against SIMBAD.

| Babylonian name (translation) | Star | HIP | SE key | λ (−300) | β |
|---|---|---|---|---|---|
| Bright star of the Ribbon of the Fishes ✔ | η Psc | 7097 | `,etPsc` | 2.1 | +5.3 |
| Front star of the head of the Hired Man | β Ari | 8903 | `,beAri` | 9.2 | +8.4 |
| Rear star of the head of the Hired Man | α Ari | 9884 | `,alAri` | 12.9 | +9.9 |
| The Stars (Pleiades) | η Tau | 17702 | `,etTau` | 35.3 | +3.8 |
| Jaw of the Bull (is lê) ✔ | α Tau | 21421 | `,alTau` | 45.0 | −5.6 |
| Northern horn of the Bull | β Tau | 25428 | `,beTau` | 57.8 | +5.2 |
| Southern horn of the Bull | ζ Tau | 26451 | `,zeTau` | 60.1 | −2.5 |
| Front star of the feet of the Twins | η Gem | 29655 | `,etGem` | 68.8 | −1.2 |
| Rear star of the feet of the Twins | μ Gem | 30343 | `,muGem` | 70.5 | −1.1 |
| Twin star near the Shepherd ✔ | γ Gem | 31681 | `,gaGem` | 74.4 | −7.0 |
| Front Twin | α Gem | 36850 | `,alGem` | 85.6 | +9.9 |
| Rear Twin | β Gem | 37826 | `,beGem` | 88.9 | +6.5 |
| Front star of the Crab, north | η Cnc | 41909? | `,etCnc` | 100.7 | +1.4 |
| Front star of the Crab, south | θ Cnc | 41822? | **not in sefstars.txt; must add** | — | — |
| Rear star of the Crab, north | γ Cnc | 42806 | `,gaCnc` | 102.9 | +3.0 |
| Rear star of the Crab, south | δ Cnc | 42911 | `,deCnc` | 104.0 | 0.0 |
| Head of the Lion ✔ | ε Leo | 47908 | `,epLeo` | 116.0 | +9.5 |
| The King ✔ | α Leo (Regulus) | 49669 | `,alLeo` | 125.2 | +0.4 |
| Small star 4 cubits behind the King | ρ Leo | 51624 | `,rhLeo` | 131.7 | 0.0 |
| Rump/thigh of the Lion (GIŠ.KUN) ✔ | θ Leo | 54879 | `,thLeo` | 138.7 | +9.7 |
| Rear foot of the Lion | β Vir | 57757 | `,beVir` | 151.9 | +0.6 |
| Single star in front of the Furrow | γ Vir | 61941 | `,gaVir` | 165.8 | +3.0 |
| Bright star of the Furrow | α Vir (Spica) | 65474 | `,alVir` | 179.1 | −1.9 |
| Southern part of the Scales | α² Lib | 72622 | `,al-2Lib` | 200.4 | +0.6 |
| Northern part of the Scales | β Lib | 74785 | `,beLib` | 204.7 | +8.8 |
| Middle star of the head of the Scorpion | δ Sco | 78401 | `,deSco` | 217.8 | −1.7 |
| Upper star of the head of the Scorpion | β¹ Sco | 78820 | `,be-1Sco` | 218.5 | +1.3 |
| The Reddish One (Antares) | α Sco | 80763 | `,alSco` | 225.0 | −4.3 |
| (star of Pabilsag; name uncertain) | θ Oph | 84970 | `,thOph` | 236.7 | −1.5 |
| Horn of the Goat-fish | β Cap | 100345 | `,beCap` | 279.3 | +4.8 |
| Front star of the Goat-fish | γ Cap | 106985 | `,gaCap` | 296.9 | −2.3 |
| Rear star of the Goat-fish | δ Cap | 107556 | `,deCap` | 298.7 | −2.2 |

Notes on the table:
- There are no Normal Stars between δ Cap (about 299°) and η Psc (about 2°). Ancient positions in that region were given by sign only.
- Sachs–Hunger also give ecliptic coordinates; for example, the Jaw of the Bull is at 33.65/−5.65 … 41.95/−5.61 across eras ([ASE "is lê"](https://ase.exopla.net/index.php/Is_le10)).
- Units: 1 cubit (KÙŠ) ≈ 2°, 1 finger (SI) = 1/24 cubit. "In front of" means west (lower λ), "behind" means east, "above" means north, "below" means south. These conventions are standard for ADART but **[unverified]** here.

### 5.2 The Three Paths of MUL.APIN
"Enlil stars to the north of about +17° declination, Anu stars between +17° and −17°, Ea stars south of about −17°" (Hunger & Steele, *The Babylonian Astronomical Compendium MUL.APIN*, 2018, as quoted in [Stellenbosch thesis](https://scholar.sun.ac.za/bitstreams/fcf934c7-44d2-4c77-bacc-2b3ad0912ba0/download); [Hunger & Steele PDF](https://peachv.org/images/MuslimGeo/BabyAstroMulApinHunger.pdf)).

Assignment was originally by **rising point on the eastern horizon**. Kolev derives boundary azimuths of about 70° (Enlil/Anu) and 109° (Anu/Ea) from the Sun's rising 45 days either side of the equinox, i.e. declination about ±16° ([Kolev 2011](http://www.babylonianastrology.com/downloads/The_three_celestial_Paths_Rumen_Kolev_2011_May.pdf)). One secondary source wrongly puts Ea in the north; ignore it.

**Armillary:** draw two declination small circles at ±17° (equatorial frame, fixed over time) and label the three bands. Optionally add the Babylon-horizon azimuths 70° and 109° at latitude 32.5° N.

---

## 6. What to compute per input level

**Calendar facts** (Parker & Dubberstein 1971; [van Gent converter](https://webspace.science.uu.nl/~gent0113/babylon/babycal_converter.htm); [P&D on GitHub](https://www.github.com/seanredmond/parker_and_dubberstein); [Britannica](https://www.britannica.com/science/calendar/Ancient-and-religious-calendar-systems)):
- The day starts at **sunset**.
- A month starts on the evening of the **first visible crescent**.
- P&D computed visibility at Babylon with Schoch's criterion and are sometimes off by a day.
- Western dates in converters are "post-midnight equivalents … only valid until sunset".
- Month names: Nisannu, Ayyāru, Simānu, Duʾūzu, Abu, Ulūlu, Tašrītu, Araḫsamna, Kislīmu, Ṭebētu, Šabāṭu, Addaru (plus Addaru II / Ulūlu II). Spellings follow standard usage **[unverified]**.
- Seleucid Era (Babylonian reckoning): S.E. 1 begins Nisannu 311 BCE **[unverified in extract; standard]**, so S.E. year = CE year + 311 from Nisannu onward.

### (a) Date only
- **Positions.** All 7 bodies by sign at **12:00 UT**, or at local noon if a timezone is known. Also compute at the Babylonian-day bounds when possible; with no place, use 00:00 and 24:00 UT.
- **Moon ambiguity.** The Moon moves 11.8–15.4° per day (measured 2026–2035). Its sidereal sign changes on **43.9% of civil days** (my computation). If the sign differs between the bounds, output "Moon in Leo, passing into Virgo" and use neither sign's lunar omen as definitive. Planets crossing a sign that day get the same treatment.
- **Phase.** Elongation of the Moon from the Sun, and day-in-month (Babylonian day number from the first crescent, computed at Babylon by default).
- **Planet status.** Visible, invisible ("which had set"), or within a few days of first or last appearance. Use arcus-visionis thresholds (§8). Mark this approximate.
- **Lunar Three for the birth month** (computed at Babylon): previous month 29 or 30 days, date of mid-month na, date of KUR.
- **Nearest solstice or equinox,** as a Babylonian date. Compute it astronomically; the ancients used schematic dates.
- **Eclipses** (lunar and solar) in the birth month and the adjacent months.
- **Normal Star reference** for the Moon (approximate, given the ambiguity).
- **Apodoses** per §2.1 in order Jupiter, Venus, Mercury, Saturn, Mars ("the place of X …", following MLC 2190), plus the Moon line.

### (b) Date and place
- Local sunset and sunrise via `swe_rise_trans`; Babylonian day boundaries at the birthplace.
- The month's first crescent and Lunar Six at that latitude.
- Eclipse visibility from the place (`swe_lun_eclipse_when_loc`, `swe_sol_eclipse_when_loc`, both in `swecl.cpp`). An invisible eclipse is reported as "passed by" (Diaries idiom **[unverified]**).
- Heliacal status for that latitude.

### (c) Date, time and place
- Exact positions; Moon to the degree and cubits from the nearest Normal Star.
- Part of night or day: Babylonian watch (first, middle or last), plus seasonal hour, since one text has "in the 7th hour".
- Whether each body is above the horizon.
- **Do not present an ascendant as Babylonian** (§1.2).

---

## 7. Lunar Six / Lunar Three

Definitions are from Brack-Bernsen ([Regensburg](https://epub.uni-regensburg.de/58011/1/21.UOS%20(Brack-Bernsen).pdf)), [Wolfram draft](https://christopherwolfram.com/babylonian-astronomy/computationalDiariesDraft.pdf) and [Geniet](http://www.archaeocosmology.org/eng/lunarsix.htm). The unit is the UŠ, a time-degree of 4 minutes (360 UŠ = 1 day).

| Term | Interval | When |
|---|---|---|
| NA (day 1) | sunset → moonset | evening of first crescent |
| ŠÚ | moonset → sunrise | last morning the Moon sets before sunrise (around full moon) |
| na | sunrise → moonset | first morning the Moon sets after sunrise |
| ME | moonrise → sunset | last evening the Moon rises before sunset |
| GE₆ | sunset → moonrise | first evening the Moon rises after sunset |
| KUR | moonrise → sunrise | morning of last crescent |

**Feasibility.** Yes. Use `swe_rise_trans` (SE_CALC_RISE / SE_CALC_SET) for Sun and Moon on the days around full and new moon, at Babylon (32.54° N, 44.42° E) or at the birthplace. Horoscopes from Babylon record the Lunar Three dates; Uruk ones do not (§1.2).

---

## 8. Recommendations

1. **Ayanamsha: `SE_SIDM_BABYL_BRITTON` (38) as default, `SE_SIDM_BABYL_HUBER` (12) as alternate.**
   - Britton 2010 is the most recent dedicated study. Its constant of 3.20° ± 0.1° and its introduction date of about 400 BCE suit the 410–69 BCE corpus.
   - Huber 1958 is the classic standard, at 3.08°.
   - The two differ by 0.118°. Fagan-Bradley and Aldebaran-15-Tau are within 0.03° of Huber.
   - Avoid Kugler 1 and Kugler 3 (about 1.2° off) and Lahiri (about 0.9° off).
   - Display "Babylonian sidereal (Britton 2010)" in output.
2. **Day convention.**
   - The Babylonian day begins at sunset.
   - A night birth belongs to the *next* numbered day: "Day 24, last part of the night of the 25th", as in AO 17649.
   - Months begin at first crescent, computed at Babylon by default with an option for the birthplace.
   - The visibility criterion is approximate. Use a modern criterion such as Yallop, or Schoch as in P&D; neither is implemented in the repo.
   - For modern years no attested intercalation exists. Choose and document a rule (for example, Nisannu = the first month starting on or after the vernal equinox) and label it a reconstruction.
3. **Heliacal events.** `swephexp.h` declares `swe_heliacal_ut`, `swe_heliacal_pheno_ut` and `swe_vis_limit_mag`, but **`swehel.c` is absent from `modules/astrofait/`**, so these would fail at link time. Options:
   - (i) add `swehel.c` from upstream (check the AGPL/commercial licence);
   - (ii) use arcus-visionis thresholds (Sun's depression when the planet is on the horizon). Ptolemy's values are Saturn 11°, Jupiter 10°, Mars 11.5°, Venus 5°, Mercury 10° (*Almagest* XIII.7 **[unverified]**).
4. **Ephemeris range.** The `.se1` files present cover modern dates; this is enough for modern subjects. Ancient checks need `SEFLG_MOSEPH`, which is what I used.
5. **Output order and form.**
   - Date line (Babylonian month/day, S.E. year), then Moon, Sun, Jupiter, Venus, Mercury, Saturn, Mars.
   - Then Lunar Three, nearest solstice or equinox, eclipses, and visibility notes.
   - Then the apodoses, verbatim from §2.1, with "(?)" and "…" retained.
   - Tag each datum as confidence High (positions), Medium (Lunar Six, eclipse visibility) or Low (crescent day, heliacal status, month numbering).
6. **Fidelity.**
   - Only the TCL 6 14 lines marked "confirmed in extract", the MLC 2190 Jupiter line and the LBAT 1593 lines quoted above have web-extract support.
   - Everything else needs collation with Sachs 1952 and Rochberg 1998 before release.
   - Do not invent apodoses for Sun, Mars or eclipse conditions where the text is broken.

---

## 9. Could not verify

- Exact wording of TCL 6 14 lines 28 (Sun), 31 (Mercury) and 33 (Mars), and of the reverse and zodiacal lines other than Leo.
- LBAT 1593 lines for Aries, Taurus, Cancer, Virgo, Capricorn, Aquarius and Pisces; and which body defines "region of sign".
- The full MLC 2190 translation beyond the date, Moon/Sun, Jupiter position and Jupiter prediction. This includes the Venus, Mercury, Saturn and Mars lines and the apodosis of "the Moon set its face" (extracts disagree; one suggests "destruction").
- The AB 251 personal names, and whether that text, Text 1 or Text 2 sits where in Rochberg's numbering. Extracts conflict; the planet list is checked only by my recomputation.
- System A = 10° / System B = 8° vernal point (Neugebauer). This is standard but was not confirmed in any extract.
- The full 32-star Normal Star list: only η Psc, α Tau, γ Gem, ε Leo, α Leo and θ Leo were confirmed. Also unverified: all HIP numbers, the name for θ Oph, and the β Vir / γ Vir naming.
- The cubit-to-degree conversion (≈2°) and the direction conventions.
- The benefic/malefic classification in Rochberg-Halton 1988, and Saturn as "star of the Sun".
- The Mars = AN writing, month-name spellings, and the S.E. epoch (Nisannu 311 BCE).
- Ptolemy's arcus visionis values.
- The swisseph.htm ayanamsha section on astro.com (blocked). I relied on the in-repo source comments instead.
- Whether any horoscope includes a lunar-eclipse nativity apodosis. None found.

---

### Key sources
Sachs, "Babylonian Horoscopes", *JCS* 6 (1952) 49–75 · Rochberg, *Babylonian Horoscopes*, TAPS 88/1 (1998) · Rochberg, *The Heavenly Writing* (CUP 2004) · Robson, [BMCR 2005.06.29](https://bmcr.brynmawr.edu/2005/2005.06.29/) · Pilloni, [JANEH 2024](https://www.degruyterbrill.com/document/doi/10.1515/janeh-2023-0014/html) · Britton, *AHES* 64 (2010) 617–663 · Huber, *Centaurus* 5 (1958) 192–208 · Steele, [*MAA* 18/4 (2018)](https://www.maajournal.com/index.php/maa/article/download/652/583) · Hunger & Steele, *MUL.APIN* (2018) · Brown, *CM* 18 (2000) · Reiner, LBAT 1593 ed. (2000) via [Monroe](https://willismonroe.com/posts/2019/11/babylonian-horoscopes/) · Segal / Sachs omen translations at [smoe.org](http://www.smoe.org/arcana/diss1.html) · [astrologicalsociety.us transcriptions](https://www.astrologicalsociety.us/babylonian-horoscopes/babylonian-horoscopes.html) (non-scholarly; used only for corroboration) · Swiss Ephemeris source `modules/astrofait/sweph.h`, `swephexp.h`, `sefstars.txt`.
