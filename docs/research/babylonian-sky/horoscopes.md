# Babylonian Sky Backup: Research Report for Implementation (rev. 2, source-verified)

Scope: what the cuneiform horoscopes and nativity omens contain, how to compute an equivalent reading with the repo's Swiss Ephemeris (`modules/astrofait/`), and what remains unverified.

**Method.** This revision checks every claim against the downloaded pages. They are saved under `/tmp/claude-0/s/367308345312/scratchpad/dl2/`; "→ file" below names the local copy.
- **Primary witness: Rochberg's own edition.** Rochberg, *Babylonian Horoscopes* (TAPS 88/1, 1998), OCR text from the Internet Archive scan ([archive.org djvu.txt](https://archive.org/stream/bub_gb_dSELAAAAIAAJ/bub_gb_dSELAAAAIAAJ_djvu.txt) → `archive_bh.txt2`). Page numbers below are the book's.
- **Earlier translations.** Sachs's 1952 translations as reproduced, with Sachs page citations, in the online dissertation *Astrology and Judaism in Late Antiquity* ([smoe.org/arcana/diss1.html](http://www.smoe.org/arcana/diss1.html) → `smoe.txt2`; notes 262–290 cite Sachs, JCS 6, pp. 54–75).
- **Other pages read:** M. W. Monroe's LBAT 1593 / TCL 6 14 post; the All Skies Encyclopaedia Normal-Star table; the Swiss Ephemeris manual §2.8.2; Wikipedia (Seleucid era, Babylonian calendar, MUL.APIN, Zodiac); Brack-Bernsen (Lunar Six); Kasak & Veede (planet names); the BMCR review by Robson; ISAW; Kolev.
- **Computations.** I compiled the repo's Swiss Ephemeris in the scratchpad (`/tmp/claude-0/s/367308345312/scratchpad/swe/`) for the ayanamsha values, star positions and horoscope recomputations.
- **Tags.** **[unverified]** remains only where no reachable page confirmed the claim; see §9.

---

## 1. The horoscope corpus

### 1.1 Size, date range, provenance
- **Corpus size.** Rochberg 1998 edits **Texts 1–28 (horoscopes) and 29–32 (birth notes)**, 32 texts in all. Her catalogue is on pp. 25–27.
- **Date range.** The earliest are Text 1 = **AO 17649** (Louvre; Darius II yr 13, X.24 = −409 Jan 12/13; listed as from **Nippur**) and Text 2 = **AB 251** (Bodleian, Oxford; −409 Apr 29; "Babylon(?)"). The latest is Text 27 (BM 38104, −68). Sources: Rochberg 1998, pp. 26–27, 51–57; BMCR: "The first known horoscopes, from the cities of Babylon and Nippur, date to 410 BC (BH 1, 2), but the remainder come from the period 298-69 BC" ([BMCR 2005.06.29](https://bmcr.brynmawr.edu/2005/2005.06.29/)).
- **Babylon versus Uruk.** There are 23 horoscopes from Babylon and 5 from Uruk. The Uruk texts name the client, give degrees, and attach a prediction to each datum. The Babylon texts give the Moon in cubits from a Normal Star, the Lunar Three and the solstice date, and make no forecasts (Robson, BMCR, same page).
- **MLC 2190.** This is **Text 10**, the "Horoscope of Aristokrates": Uruk, S.E. 77 III.4 = −234 June 2/3, edited by Sachs in JCS 6:60–61 (Rochberg 1998, p. 83; [ISAW](https://isaw.nyu.edu/exhibitions/time-cosmos/objects/late-babylonian-cuneiform): "Context: Uruk … Inventory Number: MLC 2190").
- **Correction to rev. 1.** The "lacking in wealth … 36th year" prediction belongs to **Text 5 = MLC 1870** (S.E. 48, −262 Apr 4), **not** to AB 251.

### 1.2 Elements of a horoscope (Rochberg 1998, ch. 3, pp. 28–50)
1. **Date** (pp. 33–39).
   - **Years.** Regnal years (Darius II in Text 1); the Seleucid Era thereafter, sometimes naming the king; once double-dated S.E./Arsacid Era (Text 20).
   - **Month and day.** Month name plus "30" or "1" after the name: "30" = the previous month was hollow (29 d), "1" = full (30 d).
   - **Time divisions:**
     - three night watches: evening (USAN), middle (MURUB₄), morning/dawn;
     - "beginning of night" (SAG GE₆);
     - four-part day: after sunset, before sunrise, after sunrise, before sunset;
     - "in the last part of the night" (*ina* ZALAG, Texts 1, 18, 20);
     - **seasonal hours** (*ina* n *simān*, "in the n-th hour"; 1/12 of daylight or night), e.g. Text 21: "the child was born on the 22nd day in the 11th hour (in the daytime)";
     - **UŠ** time-degree = 4 min; **bēru** (DANNA) = 30 UŠ = 2 h.
2. **"The child was born"** (Uruk texts may give a name: Aristokrates, Anu-bēlšunu).
3. **Moon, Sun, Jupiter, Venus, Mercury, Saturn, Mars.**
   - Babylon texts give the Moon then the Sun; Uruk texts give the Sun then the Moon (p. 43).
   - Planets are usually by sign only. Degrees appear in Texts 9, 10, 16, 21, 23, 27 (p. 45).
   - "Beginning of / end of" a sign (*ina* SAG / *ina* TIL) is also used.
   - The Moon is sometimes given relative to a Normal Star, quoted from a Diary, "when it is above the horizon at (or near) the time of the birth" (p. 31). Its zodiacal sign is always given as well (p. 39).
4. **Synodic phenomena.** Mentioned "only on the occasion of a planet's occupying the same zodiacal sign as the sun", as "X is with the sun" or "X, which had set, was not visible" (p. 46). Horoscopes care about first and last visibility; only Text 1 has stations and "opposition".
5. **Lunar Three** (p. 39): "The length of the previous month is indicated by 30 or 1, the date of mid-month NA, the time between sunrise and moonset, and the date of KUR, or day of last lunar crescent are given." These are "essential data for all the horoscopes from Babylon … None of the Uruk horoscopes include the lunar three" (p. 40).
6. **Eclipses** (pp. 40–45).
   - They are always written as *computed* (AN.KU₁₀ *sin*), with the zodiacal sign of totality, e.g. "Araḫsamna the 13th, a lunar eclipse occurred, totality (occurred) in Taurus" (Text 4).
   - They often lie months from the birth: "most … within five months".
   - Lunar and solar eclipses are often both given, half a month apart.
   - Solar eclipses are usually "when watched for it was not observed".
   - One eclipse "passed by" (Text 20, Table 3.1).
7. **Nearest solstice or equinox** (p. 43): "Most horoscopes will include the date of the solstice or equinox closest to the birthdate … no solstice or equinox date is more than 2 months before or after." The dates come from the schematic **Uruk Scheme**, not observation.
8. ***bīt niṣirti*** ("secret house") of a planet. This appears in Texts 3, 6, 8, 13, 15 and 18 (p. 46). It corresponds by sign to the later Greek exaltations: Jupiter → Cancer, Venus → Pisces, Mercury → Virgo (pp. 47–49). It is "a positive statement, conveying something of good fortune". Its meaning in horoscopes is "utterly obscure".
9. **Predictions** (p. 50). "Of the five horoscopes containing predictions (Texts 10 and 11 are duplicates), three stem from Uruk."

**Ascendant.** Rochberg: the Greek *hōroskopos* "refers not to the consideration of the time of day, but of the point of the ecliptic (the ascendant) rising at the moment of birth … The differences between Babylonian and Greek horoscopes begin here" (p. 2). Also: "Greek horoscopy begins with the determination of the ascendant point" (p. 50). No Babylonian text names an ascendant. Pilloni argues that the KI-sign in Text 9 is not the rising sign ([JANEH 2024](https://www.degruyterbrill.com/document/doi/10.1515/janeh-2023-0014/html); page not downloadable, per search extract).

### 1.3 Example texts (verbatim translations)

**(a) Text 1, AO 17649** (Rochberg 1998, p. 53). The anomalous earliest text: it records synodic phenomena in the months around the birth, not positions at the birth.
> obv. 1 Tebētu the 24th, in the last part of night of the 25th, year 13 of 2 Darius, the child was born. 3 Kislīmu, around the 15th, Mercury's first visibility in the east behind (east of) Gemini. 4 Tebētu: (Winter) solstice was on the 9th of Tebētu; <last lunar visibility (of the month)> was on the 26th. 5 Šabāṭu: Šabāṭu, dense clouds, around the 2nd, Mercury's last visibility in the east in Capricorn. 6 The 14th of Šabāṭu, Venus's last visibility in the east in front (west) of Aquarius. (The year had) an intercalary Addaru. rev. 1 Tašrītu the 22nd, Jupiter's (2nd) stationary point in Aquarius. 2 Around the 2nd of Addaru, (Jupiter's) last visibility in Pisces. 3 Du'ūzu the 30th, Saturn's first visibility in Cancer, (it was) high and faint; 4 around the 26th, (the ideal) first visibility. The 7th of Kislīmu, first stationary point; Tebētu the 17th, "opposition." 5 (The year had) an intercalary month Addaru.

**(b) Text 2, AB 251, Nisannu [14?], Darius II yr 14 = −409 Apr 29** (Rochberg 1998, p. 56; Sachs JCS 6:54–57):
> 1 Nisannu, night of the 14th(?), … 2 son of Šumu-uṣur, son of Šumu-iddina, descendant of Dēkê, was born. 3 At that time, the moon was below (lit.: the lower part of) the Pincer of the Scorpion, 4 Jupiter in Pisces, Venus 5 in Taurus, Saturn in Cancer, 6 Mars in Gemini. Mercury, which had set, was not vis[ible]. 7 Nisannu 1, (duration of visibility of the new crescent was) 28 (time degrees), [visibility of the moon after sunrise on] the 14th(?) was 4,40 (time degrees). 8 The last visibility of the lunar crescent was the 27th. rev. 1 (Things?) will be propitious for you. 2 Du'ūzu, year 12, 3 [yea]r(?) 8 … .

Sachs's older rendering of rev. 1 is "(Things?) will (?) be good for you" (smoe.org). The "Pincer of the Scorpion" = Libra, i.e. near α and β Lib (Rochberg p. 57).

**Recomputation.** Mine (Moshier, `SE_SIDM_BABYL_HUBER`, 00h UT) matches Rochberg's own table (p. 57) to 0.2°:

| Body | Mine | Rochberg p. 57 |
|---|---|---|
| Moon | 205.7° (Libra 25°) | 205.38° |
| Jupiter | Pisces 27.9° | Pisces 28° |
| Venus | Taurus 23.8° | Taurus 24° |
| Mercury | Aries 19° | Aries 19° |
| Saturn | Cancer 20.0° | Cancer 20° |
| Mars | Gemini 25.7° | Gemini 26° |

**(c) Text 5, MLC 1870, S.E. 48 XII.[23] = −262 Apr 4** (Rochberg 1998, pp. 66–67; Sachs JCS 6:57–58):
> 1 Year 48 (S.E.), Addaru, night of the [23(?)], 2 the child was born. 3 That day the sun was in 13;30 Aries, 4 the moon in 10° Aquarius, 5 Jupiter at the beginning of Leo, 6 Venus with the sun, 7 Mercury with the sun, 8 Saturn in Cancer, 9 Mars at the end of Cancer, 10 [Gem]ini(?), Aries, and Aquarius: the house(?) of his …. 11 [(month)], Abu, Araḫsamna, and Šabāṭu: the house(?) of his …. … rev. 2 He will be lacking property, …. 4 His food(?) will not [suffice(?)] for his hunger(?). 5 The property which he had acquired in his youth(?) will not [last(?)]. 6 The 36th year (or: 36 years) he will have property. 7 (His) days will be long. 8–9 His wife, whom people will seduce(?) in his presence, will …. 10 He will have …'s and women. He will see(?) profit. 11 Between travels concerning property ….

**(d) Text 10, MLC 2190, "Aristokrates", Uruk, S.E. 77 III.4 = −234 June 2/3** (Rochberg 1998, pp. 83–84):
> obv. 1 Year 77 (S.E.), Simānu the 4th, in the morning(?) of the 5th(?) 2 Aristocrates born. 3 That day, the moon was in Leo, sun was in 12;30 Gemini. 4 The moon goes with increasing positive latitude (literally: "sets its face from the middle (nodal zone) toward positive latitude": 5 "If (the moon) sets its face from the middle toward positive latitude, 6 prosperity (and) greatness." Jupiter in 18° Sagittarius. 7 The place of Jupiter: (the native's life[?] will be) prosperous, at peace(?); his wealth will be long-lasting, 8 long days (i.e., life). Venus was in 4° Taurus. 9 The place of Venus: he will find favor wherever he goes; 10 he will have sons and daughters. Mercury in Gemini, rev. 1 with the sun. The place of Mercury: the brave one 2 will be first in rank; 3 he will be more important than his brothers; he will take over his father's house. 4 Saturn in 6° Cancer. Mars in 24° Cancer 5 the 22nd and 23rd of each month ….

Variant readings in Sachs 1952 (smoe.org):
- obv. 6: "(there will ensue) destruction". Rochberg rejects Sachs's *saḫrabbūtu* and reads SIG₅ *rabbûtu* "prosperity and greatness" (p. 85).
- obv. 7–8: "regular, well; he will become rich, he will grow old, (his) days will be numerous (literally) long".
- obv. 9: "Wherever he may go, it will be favorable (for him)".

**My recomputation (Huber, −234 Jun 3 01h UT)** shows how far the scribes' computed positions drift:

| Body | Mine | Text |
|---|---|---|
| Sun | 13.5° Gemini | 12;30 Gemini |
| Moon | 5.8° Leo | Leo |
| Jupiter | 20.0° Sagittarius | 18° Sagittarius |
| Saturn | 0.6° Cancer | 6° Cancer |
| Mars | 25.5° Cancer | 24° Cancer |
| Venus | 27.8° Aries | 4° Taurus |
| Mercury | 22° Taurus | Gemini |

Errors reach about 6°.

**(e) Text 9, NCBT 1231, "Anu-bēlšunu", Uruk, S.E. 63 X.2 = −248 Dec 29** (Rochberg 1998, pp. 79–80). This text attaches an apodosis to the Moon's sign position:
> 1 Year 63 Tebētu evening of(?) day 2 2 Anu-bēlšunu was born. 3 That day, the sun was in 9;30° Capricorn, 4 moon was in 12° Aquarius: His days will be long. 5 [Jupiter] was in the beginning of Scorpius: someone will help the prince. 6 [The child(?)] was born [i]n(?) Aquarius with/or in the region of(?) Venus: He will have sons. 7 [Merc]ury was in Capricorn; Saturn in Capricorn; 8 [Mars] in Cancer.

**(f) Text 13 (BH 13), Babylon, S.E. 88 V.4 = −223 Jul 29.** This is a typical Babylon-style text (Robson's translation, [BMCR](https://bmcr.brynmawr.edu/2005/2005.06.29/)):
> Year 88, Seleucus was king. 30th of Abu, beginning of the night. The moon was below the bright star of the Furrow (α Virgo) by 1 5/6 cubits; the moon passed 1/2 cubit to the east. On the 4th day the child was born. In his hour, the moon was in Scales (Libra), the sun in Lion (Leo), Jupiter and Saturn in Scorpion (Scorpius), Venus in Twins (Gemini). Mercury and Mars, which had set, were not visible; [they were with the sun]. That month, moonset after [sunrise] was on the 15th; [the last lunar visibility occurred on the …]. That year, (summer) solstice was on the 30th of Simanu… . eclipse of the moon and sun … [In] the secret house of Jupiter [the child] was born.

Other predictions in the corpus (Rochberg 1998):
- Text 16: "… he will see good fortune (lit.: propitious days)" (p. 101).
- Text 27 (−68): "That child good fortune …. (?) good fortune will diminish" (Text 27, u.e.).

---

## 2. Nativity omens (reading text)

### 2.1 TCL 6 14 (= AO 6483, Uruk; Sachs 1952 Appendix II, pp. 65–75)
TCL 6 14 is Thureau-Dangin, *Tablettes d'Uruk* (TCL 6, 1922), no. 14. Sachs edits it in JCS 6, Appendix II, pp. 65–75 (Rochberg 1998, p. 14 n.). Segal cites the same tablet, at Sachs p. 65, as **AO 6483** and calls it "clearly a composite". Rochberg (p. 14) says it combines both "horoscopic" (zodiac) and "pseudo-horoscopic" omens.

**Obverse 27–33.** Sachs's translation as quoted with Sachs p. 68 ([smoe.org](http://www.smoe.org/arcana/diss1.html)). Note the order: Moon, Sun, Jupiter, Venus, Mercury, **Mars, Saturn**. Segal (citing Sachs pp. 73–74) says this order is "neither the one standard in Hellenistic texts, nor the one used in earlier times".

| Line | Protasis | Apodosis (verbatim) |
|---|---|---|
| 27 | If a child is born when the moon has come forth, | (his life? will be) bright, excellent, regular and long. |
| 28 | If a child is born when the sun has come forth, | (then) <……> [broken] |
| 29 | If a child is born when Jupiter has come forth, | (then his life? will be) regular, well; he will become rich, he will grow old, (his) day(s) will be long. |
| 30 | If a child is born when Venus has come forth, | (then his life? will be) exceptionally (?) calm; wherever he may go, it will be favorable; (his) days will be long. |
| 31 | If a child is born when Mercury has come forth, | (then his life? will be) brave, lordly ………… |
| 32 | If a child is born when Mars has come forth, | (then) ……, hot (?) temper (?). |
| 33 | If a child is born when Saturn has come forth, | (then his life? will be) dark, obscure, sick, and constrained. |

Correction to rev. 1: the Mercury line reads "**brave, lordly …**". The phrase "superior to his brothers" belongs to MLC 2190's "place of Mercury", not to TCL 6 14.

**Reverse 7–9** (Sachs p. 69, via smoe.org). These are planet-pair omens, in Seleucid order:

| Line | Omen |
|---|---|
| 7 | If a child is born when Jupiter comes forth and Venus (had?) set, it will go exceptionally well with that man; his wife will leave and <……>. (Variant:) wife will reach (?). |
| 8 | If a child is born when Jupiter had come forth and Mercury (had?) set, it will go excellently with that man; his oldest son will die. |
| 9 | If a child is born when Jupiter has come forth and Saturn (had?) set, it will go excellently with that man; his personal enemy will die. |

**Reverse 29–31** are *ziqpu*-star omens, e.g. "When η Boötis comes forth, he will not [have?] a son"; "When β Herculis comes forth … death (caused) by a crane (?)"; "When μ Herculis comes forth, he will be poor" (Sachs p. 70, via smoe.org).

**Obverse 22–25, zodiacal "place" omens.** Translation by [M. W. Monroe 2019](https://willismonroe.com/posts/2019/11/babylonian-horoscopes/), after Sachs. Rochberg p. 16 confirms "the place of Leo: he will grow old (TCL 6 14 obv. 23)".

| Sign | Apodosis (verbatim) |
|---|---|
| Aries | death of his family |
| Taurus | death in battle |
| Gemini | death in prison |
| Cancer | death in the ocean; longevity |
| Leo | he will grow old, he will be wealthy; secondly, capture of his personal enemy |
| Virgo | he will be wealthy; anger |
| Libra | good days; he will die at 40 years |
| Scorpius | death by rage, his death by fate |
| Sagittarius | death in the ocean |
| Capricorn | he will be poor, he will be hysterical, he will grow sick and die |
| Aquarius | at 30 he will have sons; death by water |
| Pisces | at 40 he will die; distant days |

### 2.2 LBAT 1593 (BM 35402; Kugler 1907; Reiner 2000)
Reverse 3′–11′, "born in the region of [sign]" ([Monroe 2019](https://willismonroe.com/posts/2019/11/babylonian-horoscopes/), after Reiner 2000, "Early Zodiologia and Related Matters", pp. 421–27):

| Sign | Apodosis (verbatim, with Monroe's brackets) |
|---|---|
| Gemini | [Born in the region of Gemini …] will speak the truth; justice, collecting accounts |
| Cancer | [Born in the region of Cancer …] mercy; will die a death of sin. |
| Leo | … will beat him down, […] domestics, will … he will arrange the cultivated land. |
| Virgo | … […] (lost) |
| Libra | true or untrue, Šamaš will treat him evilly. |
| Scorpius | … she will be sorceress, she will be joyous, …, …, a widow and will die by scorpion, a giant. |
| Sagittarius | (they will be an expert in) shooting the bow, riding horses, submerging himself in the river, collecting accounts. |
| Capricorn | the bennu, lillaenna, headache will seize him. |
| Aquarius | … death of (their) destiny, |
| Pisces | (Region of Pisces:) … fear of heart. |
| Aries, Taurus | lost in the break |

**Which body defines the sign?** Monroe treats these sign texts as "the location of the sun within the zodiac at the time of their birth". That is his framing; no ancient text states it. Rochberg speaks only of "the zodiacal sign in which the person was born" (p. 14). **Treat it as interpretive; label it in the UI.**

### 2.3 Other attested nativity omens (Rochberg 1998, pp. 14–15)
- **Taurus.** "(If) a child is born in Taurus, the Bull of Heaven (is) Great Anu of heaven: That man will be distinguished, his sons and daughters will return and he will see gain" (BM 32224 ii 13′–15′).
- **Middle of Aries.** "If (the native) is born in the middle of Aries, … he will see gain, (but) two of his sons will die" (BM 32583 obv. i 16–17, unpublished).
- **Solar eclipse in infancy.** "(If) a child is born and during his infancy a solar eclipse occurs: He will die in a foreign city (lit.: in a city not his own) and the house of his father will be scattered" (BM 32488 obv. 10′). **This is the one attested eclipse nativity omen.**
- **Lunar latitude (MLC 2190).** "If (the moon) sets its face from the middle toward positive latitude: prosperity and greatness". This is computable as the Moon moving from the node toward north latitude (Rochberg p. 42: "may reflect a nativity omen not otherwise yet known").
- No attested apodosis for "born during a **lunar** eclipse" was found. **Do not invent one.**

---

## 3. The sidereal zodiac

### 3.1 Signs as written in the horoscopes (Rochberg 1998, p. 29)

| # | Sign | Horoscope writing | Translation | Late / ACT abbreviation (CDLI) |
|---|---|---|---|---|
| 1 | Aries | ḪUN, LÚ (for LÚ.ḪUN.GÁ) | "The Hireling" | ḪUN |
| 2 | Taurus | GU₄.AN "Bull of Heaven", MUL.MUL "The Stars" | — | MÚL |
| 3 | Gemini | MAŠ.MAŠ | "The Great Twins" | MAŠ |
| 4 | Cancer | ALLA | "The Crab" | ALLA / KUŠU₂ |
| 5 | Leo | A, UR.A | "The Lion" | A |
| 6 | Virgo | ABSIN | "The Furrow" | ABSIN |
| 7 | Libra | RÍN | "The Scales" | RÍN |
| 8 | Scorpius | GÍR.TAB | "The Scorpion" | GÍR |
| 9 | Sagittarius | PA | (Pabilsag) | PA |
| 10 | Capricorn | MÁŠ | "The Goat-fish" | MÁŠ |
| 11 | Aquarius | GU | "The Great One" | GU |
| 12 | Pisces | KUN, KUN.MEŠ, ZIB.ME | "The Tails" | ZIB |

Full constellation names (LÚ.ḪUN.GÁ, MAŠ.TAB.BA.GAL.GAL, AL.LUL, UR.GU.LA, AB.SÍN, ZI.BA.AN.NA, PA.BIL.SAG, SUḪUR.MÁŠ, GU.LA) are as in MUL.APIN ([Wikipedia, Babylonian star catalogues](https://en.wikipedia.org/wiki/Babylonian_star_catalogues); [CDLI wiki](https://cdli.ox.ac.uk/wiki/doku.php?id=akkadian_astronomy)).

**Origin and anchoring.**
- The zodiac was introduced "between 409 and 398 BC … probably within a very few years of 401 BC" ([Wikipedia, Zodiac](https://en.wikipedia.org/wiki/Zodiac), citing Britton 2010). Rochberg (p. 30) places the earliest zodiacal positions in 5th-century Diaries and in Texts 1–2.
- Anchoring: Babylonian astronomers placed "the beginning of Cancer at the 'Rear Twin Star' (β Geminorum) and the beginning of Aquarius at the 'Rear Star of the Goat-Fish' (δ Capricorni)" (Wikipedia, Zodiac).
- Check: in the Huber frame for −300, β Gem is at 88.9° and δ Cap at 298.7°, so each sits about 1° before its sign boundary. Consistent.
- Geminus (1st c. BC) contrasts the Greek convention with "the older Chaldean (Babylonian) system, which placed these [solstice and equinox] points within the zodiac signs" (Wikipedia, Zodiac).

### 3.2 System A and System B
The normative placement of the vernal point at Aries 10° (System A) and Aries 8° (System B) is **[unverified]**. No reachable page stated it; it is standard in Neugebauer, ACT (1955) and HAMA (1975).

My computation (Huber frame) of where the actual tropical 0° Aries fell:

| Year | Sidereal position of tropical 0° Aries |
|---|---|
| −400 | 8.6° |
| −300 | 7.2° |
| −200 | 5.9° |
| −100 | 4.5° |
| 0 | 3.1° |

Rochberg uses a "systematic difference of 8.73° … between modern (tropical) and Babylonian (sidereal) longitudes" for 410 BC (p. 52), and +6.7° for −262 (p. 67). Both are consistent with Huber/Britton.

### 3.3 Swiss Ephemeris sidereal modes
**Manual §2.8.2, "The Babylonian tradition and the Fagan/Bradley ayanamsha"** ([astro.com/swisseph/swisseph.htm](https://www.astro.com/swisseph/swisseph.htm) → `swisseph.txt2`, lines 799–825), verbatim excerpts:
- Kugler (around 1900) "found that the Babylonian star positions fell into three groups": **9)** −5°40′, **10)** −4°16′ (Spica at 29 vi 26), **11)** −3°25′, all at t0 = −100.
- **12) Huber (1958):** "ayanamsha = −4°28′ +/− 20′, t0 = −100, Spica at 29 vi 07′59″. The standard deviation was 1°08′." (corrected in SE 2.05 from a wrong −4°34′ taken from Mercier)
- **13) Eta Piscium (Mercier 1977):** zero point "culminated simultaneously with the star eta Piscium": −5°04′46″, t0 = −129.
- **0) Fagan/Bradley:** 24°02′31.36″ for 1 Jan 1950, Spica 29 vi 06′05″. "The difference between P. Huber's zodiac and the Fagan/Bradley ayanamsha is smaller than 1′."
- **14) Aldebaran-Antares:** "Aldebaran at 15 ta 00′00″ and Antares at 15 sc 00′17″ around the year −100 … The difference between this ayanamsha and the Fagan/Bradley one is 1′06″."
- **38) Britton (2010):** "corrected Huber's by 7 arc minutes … ayanamsha = −3.2° ± 0.09° (= 5′24″); t0 = 1 Jan. 0, Spica at 29 vi 14′58″."
- Conclusions §2.8.10: the Babylonian zodiac "with Spica at 29 Virgo or Aldebaran at 15 Taurus" is "historically the oldest one, but we are not sure about its precise astronomical definition".

**Repo source** (`modules/astrofait/sweph.h`) values match the manual: Huber {JD 1684532.5, −4.46667}; Britton {1721057.5, −3.2}; ETPSC {1673941, −5.079167}; Kugler 1–3 {−5.66667, −4.26667, −3.41667}. All Babylonian modes carry `prec_offset = -1`. The comment on modes 9–12 says they "have been wrong for many years" until they were fixed on 14 Sept 2018.

**Computed with the repo library (`swe_get_ayanamsa_ex_ut`, `SEFLG_SWIEPH`):**

| Mode (id) | −400 | −100 | 2000 | 2026 |
|---|---|---|---|---|
| FAGAN_BRADLEY (0) | −8.61 | −4.46 | 24.736 | 25.105 |
| BABYL_KUGLER1 (9) | −9.82 | −5.67 | 23.530 | — |
| BABYL_KUGLER2 (10) | −8.42 | −4.27 | 24.930 | — |
| BABYL_KUGLER3 (11) | −7.57 | −3.42 | 25.780 | — |
| BABYL_HUBER (12) | −8.62 | −4.47 | 24.730 | 25.098 |
| BABYL_ETPSC (13) | −8.83 | −4.68 | 24.519 | 24.887 |
| ALDEBARAN_15TAU (14) | −8.60 | −4.45 | 24.755 | 25.124 |
| BABYL_BRITTON (38) | −8.74 | −4.59 | 24.612 | 24.981 |
| (LAHIRI (1), reference) | — | — | 23.853 | 24.222 |

Britton's constant is 3.20° ± 0.1° against Huber's 3.08° (Britton 2010, abstract via search extract; Semantic Scholar and PhilPapers pages were not downloadable).

---

## 4. Planets and gods

| Body | God | Horoscope writing (Rochberg p. 28) | Omen / MUL.APIN writing | Akkadian | Valence (Rochberg pp. 9–10) | Colour |
|---|---|---|---|---|---|---|
| Moon | Sîn (Nanna) | 30 (read *sin*) | ᵈ30, ᵈEN.ZU | Sîn | — | — |
| Sun | Šamaš (Utu) | 20, ᵈUTU (read *šamaš*) | ᵈ20, ᵈUTU | Šamaš | — | — |
| Jupiter | Marduk | MUL.BABBAR ("The White Star") | SAG.ME.GAR (reading uncertain), BABBAR | — | **benefic** | "white" (name) |
| Venus | Ištar | Dele-bat | ᵈDele-bat | Delebat (Dilbat) | **benefic** | — |
| Mercury | Nabû | GU₄.UD | UDU.IDIM.GU₄.UD | Šiḫṭu ("jump") | "sometimes benefic, sometimes ambiguous" | — |
| Saturn | Ninurta; also "star of the Sun" | GENNA | UDU.IDIM.SAG.UŠ | Kayyamānu ("steady") | **malefic** | — |
| Mars | Nergal (also Gibil) | AN | ᵈṢal-bat-a-nu | Ṣalbatānu (meaning unknown) | **malefic**, "the quintessentially 'evil planet'" | **red**: MUL ŠI.PA / Makrû "red star" |

Sources:
- Writings: Rochberg 1998, p. 28 table "Akkadian / Horoscopes / Omens and MUL.APIN / ACT".
- Valence: Rochberg 1998, pp. 9–10: "the benefic pair Jupiter and Venus followed by Mercury which is sometimes benefic, sometimes ambiguous, and lastly the malefic pair Saturn and Mars … assured on the basis of nativity omen texts". She cites her "Benefics and Malefics in Babylonian Astrology", *A Scientific Humanist: Studies in Memory of Abraham Sachs* (1988), **pp. 323–328**, which resolves the page-range conflict. Mars epithets there: MUL.LUL.LA "Liar (star)", MUL.LÚ.KÚR.RA "Enemy (star)".
- Gods, meanings and colours: Kasak & Veede, "Understanding Planets in Ancient Mesopotamia", *Folklore* 16 ([PDF](https://www.folklore.ee/folklore/vol16/planets.pdf)):
  - Jupiter "the star of Marduk";
  - "Mercury is primarily the star of the god Nabû";
  - Saturn "often connected to Ninurta", "Saturn is star of the Sun, Sun is star of the king" (quoting Nissinen);
  - Mars as Nergal; "MUL Makrû and MUL ŠI.PA 'red star' refer to the red color of the planet";
  - Venus/Ištar;
  - Šiḫṭu "jump"; Kayyamānu "normal, regular, steady"; Ṣalbatānu "its meaning has remained unknown".
- Correction to rev. 1: the sentence "we cannot identify a clear, single tradition of colours for the planets" is **not** in Kasak & Veede; it came from an unidentified search extract. Dropped.
- **Order.** Seleucid texts list Jupiter, Venus, Mercury, Saturn, Mars ("the standard sequence … in almanacs and goal year texts", Rochberg p. 9). The older Neo-Babylonian order is Jupiter, Venus, Saturn, Mercury, Mars (p. 53). TCL 6 14 obverse has Moon, Sun, Jupiter, Venus, Mercury, Mars, Saturn. **Use the Seleucid order for output.**

---

## 5. Normal Stars and the Three Paths

### 5.1 Normal Stars
- **Name and purpose.** "kakkabū minâti (MUL.ŠID.MEŠ) 'counting stars' … known in modern terminology as normal stars after Epping's term Normalsterne. These stars lie close to the ecliptic … about 34 normal stars are presently known. A useful list of the 32 most commonly occurring may be found in Sachs-Hunger, Diaries, pp. 17-19" (Rochberg 1998, p. 31).
- **Units.** "distance … was noted in cubits (KÙŠ, *ammatu*) and fingers (ŠU.SI, *ubānu*) where 24 fingers equal 1 cubit, and 12 fingers equal 1 degree"; glossary "KÙŠ (*ammatu*) 'cubit: 2°'" (Rochberg pp. 31, glossary). So **1 cubit = 2°** (Segal notes some scholars use 2.5°).
- **Directions.** IGI "in front of" = **west** (e.g. "moon west of the Southern … of the Chariot", Rochberg p. 32); *ár* "behind" = **east**. "above" and "below" "are more difficult to interpret" (p. 31).
- **Use in horoscopes.** Only for the Moon, and only 9 stars are attested there (Texts 2, 4, 6, 7, 8, 13, 14, 15, 17).

**Table.** Names, translations and identifications are verbatim from the All Skies Encyclopaedia, which follows Sachs–Hunger *Diaries* I 17–19 and Hunger–Pingree 1999 148–149 "and differs from it only in nos. 28, 31-32, 36-38" ([ASE, MUL₂.ŠID.MEŠ](https://ase.exopla.net/index.php/MUL2.%C5%A0ID.ME%C5%A0)). Longitudes are mine (Huber frame, −300, from `sefstars.txt`). HIP numbers are from memory **[unverified]**.

| ASE # | Cuneiform | Translation (ASE) | Star | HIP | SE key | λ(−300) | β |
|---|---|---|---|---|---|---|---|
| 1 | MUL₂ KUR ša₂ DUR nu-nu | The shiny star of the Pisces ribbon | η Psc | 7097 | `,etPsc` | 2.1 | +5.3 |
| 2 | MUL₂ IGI ša₂ SAG ḪUN | The front star of the Hired Man's head | β Ari | 8903 | `,beAri` | 9.2 | +8.4 |
| 3 | MUL₂ ar₂ ša₂ SAG ḪUN | Rear star of the Hired Man's head | α Ari | 9884 | `,alAri` | 12.9 | +9.9 |
| 4 | MUL₂.MUL₂ | Star Cluster | η Tau | 17702 | `,etTau` | 35.3 | +3.8 |
| 5 | is le₁₀ | Jaw of the Bull | α Tau | 21421 | `,alTau` | 45.0 | −5.6 |
| 6 | ŠUR GIGIR ša₂ SI | The northern reins of the Chariot | β Tau | 25428 | `,beTau` | 57.8 | +5.2 |
| 7 | ŠUR GIGIR ša₂ ULU₃ | Southern reins of the Chariot | ζ Tau | 26451 | `,zeTau` | 60.1 | −2.5 |
| 8 | MUL₂ IGI ša₂ še-pit MAŠ.MAŠ | The front star of the feet of the Gemini | η Gem | 29655 | `,etGem` | 68.8 | −1.2 |
| 9 | MUL₂ ar₂ ša₂ še-pit MAŠ.MAŠ | Rear star of the feet of Gemini | μ Gem | 30343 | `,muGem` | 70.5 | −1.1 |
| 10 | MAŠ.MAŠ ša₂ SIPA | (The) star of the Gemini near the Shepherd | γ Gem | 31681 | `,gaGem` | 74.4 | −7.0 |
| 11 | MAŠ.MAŠ IGI | (The) foremost star of the Twins | α Gem | 36850 | `,alGem` | 85.6 | +9.9 |
| 12 | MAŠ.MAŠ ar₂ | Rear star of the Twins | β Gem | 37826 | `,beGem` | 88.9 | +6.5 |
| 13 | MUL₂ IGI ša₂ ALLA ša₂ SI | The front star of the Crab to the north | η Cnc | 41909? | `,etCnc` | 100.7 | +1.4 |
| 14 | MUL₂ IGI ša₂ ALLA ša₂ ULU₃ | Crab's front star to the south | θ Cnc | 41822? | **absent from sefstars.txt** | — | — |
| 15 | MUL₂ ar₂ ša₂ ALLA ša₂ SI | Crab's back star to the north | γ Cnc | 42806 | `,gaCnc` | 102.9 | +3.0 |
| 16 | MUL₂ ar₂ ša₂ ALLA ša₂ ULU₃ | Crab's back star to the south | δ Cnc | 42911 | `,deCnc` | 104.0 | 0.0 |
| 17 | SAG A | Head of the Lion | ε Leo | 47908 | `,epLeo` | 116.0 | +9.5 |
| 18 | LUGAL | King | α Leo | 49669 | `,alLeo` | 125.2 | +0.4 |
| 19 | MUL₂ TUR ša₂ 4 KUŠ₃ ar₂ LUGAL | A small star 4 cubits behind the King | ρ Leo | 51624 | `,rhLeo` | 131.7 | 0.0 |
| 20 | GIŠ.KUN A | The thigh of the Lion | θ Leo | 54879 | `,thLeo` | 138.7 | +9.7 |
| 21 | GIR₃ ar₂ ša₂ A | Lion's hind paw | β Vir | 57757 | `,beVir` | 151.9 | +0.6 |
| 22 | DELE ša₂ IGI ABSIN | Separate (star) in front of the Furrow | γ Vir | 61941 | `,gaVir` | 165.8 | +3.0 |
| 23 | SA₄ ša₂ ABSIN | Brilliant (star) of the Furrow | α Vir | 65474 | `,alVir` | 179.1 | −1.9 |
| 24 | ERIN₂ ša₂ ULU₃ | Southern part of Libra | α Lib | 72622 | `,al-2Lib` | 200.4 | +0.6 |
| 25 | ERIN₂ ša₂ SI | Northern part of Libra | β Lib | 74785 | `,beLib` | 204.7 | +8.8 |
| 26 | MUL₂ MURUB₄ ša₂ SAG GIR₂.TAB | The middle star of the head of Scorpius | δ Sco | 78401 | `,deSco` | 217.8 | −1.7 |
| 27 | MUL₂ e ša₂ SAG GIR₂.TAB | Upper star of the head of Scorpius | β Sco | 78820 | `,be-1Sco` | 218.5 | +1.3 |
| 28* | MUL₂ SIG ša₂ SAG GIR₂.TAB | Lower star of Scorpius's head | π Sco | 78265 | `,piSco` | 218.2 | −5.2 |
| 29 | SI₄ | "Lisi" | α Sco | 80763 | `,alSco` | 225.0 | −4.3 |
| 30 | MUL₂ KUR ša₂ KIR₄ šil PA | Brilliant star at the end of the arrow of Pabilsag | θ Oph | 84970 | `,thOph` | 236.7 | −1.5 |
| 31* | 4-AM₃ IGI.meš ša₂ PA | 4 front stars of Pabilsag | μ, 13, 14, 15, 16 Sgr | — | `,muSgr` | 248.5 | +2.7 |
| 32* | 4-AM₃ ar₂.meš ša₂ PA | 4 hind stars of Pabilsag | ν¹, ν², ξ¹, ξ² Sgr | — | `,nu-1Sgr` | 257.7 | +0.4 |
| 33 | SI MAŠ₂ | Horn of the Goat-Fish | β Cap | 100345 | `,beCap` | 279.3 | +4.8 |
| 34 | MUL₂ IGI ša₂ SUḪUR.MAŠ₂ | The front star of the Goat-Fish | γ Cap | 106985 | `,gaCap` | 296.9 | −2.3 |
| 35 | MUL₂ ar₂ ša₂ SUḪUR.MAŠ₂ | Hind star of the Goat-Fish | δ Cap | 107556 | `,deCap` | 298.7 | −2.2 |
| 36* | qup-pu IGI ša₂ GU | The front receptacle of the Giant | prob. ψ¹⁻³ Aqr | — | `,ps-1Aqr` | 321.3 | −3.8 |
| 37* | qup-pu ar₂ ša₂ GU | Rear receptacle of the Giant | not established | — | — | — | — |
| 38* | DUR SIM.MAḪ | Swallow's Ribbon | prob. ε Psc (group) | — | `,epPsc` | 352.8 | +1.0 |

Notes on the table:
- \* marks entries outside or differing from the Sachs–Hunger 32. The ASE identifications for nos. 31–32 and 34–38 follow Roughton–Canzoneri 1992 and Roughton–Steele–Walker 2004 (*AHES* 58:537–572).
- Correction to rev. 1: nos. 6 and 7 are the "reins of the Chariot", **not** "horns of the Bull". Rochberg p. 32 renders them as "the Northern/Southern … of the Chariot".
- For an armillary or Normal-Star reference, use nos. 1–35 without the starred entries for the classic set. Add θ Cnc (mag ≈5.3) to `sefstars.txt` if it is needed.

### 5.2 The Three Paths of MUL.APIN
- **What they are.** MUL.APIN I i 1 – I ii 35 gives "Three lists of stars in the paths of Enlil, Anu, and Ea. These three paths divide the sky into northern, middle and southerly ranges of declination" (Hunger & Steele, *The Babylonian Astronomical Compendium MUL.APIN*, 2018, intro; [PDF](https://peachv.org/images/MuslimGeo/BabyAstroMulApinHunger.pdf)).
- **Declination bounds.** "Ea (south), Anu (±17° around the equator) and Enlil (northern cap, all declinations >17°)"; "The path of Anu is considered as a belt around the celestial equator with a width of roughly ±17°" ([Wikipedia, MUL.APIN](https://en.wikipedia.org/wiki/MUL.APIN), citing Kugler–Schaumberger 1935 and van der Waerden). The direct Hunger & Steele wording "+17° … −17°" came from a thesis extract that was not downloadable.
- **Azimuth bounds.** The competing azimuthal (rising-point) theory of Pingree–Reiner puts the boundaries at the rising Sun ±45 days from the equinox: "azimuth 70° for Enlil-Anu and 109° for Anu-Ea" (Kolev). Koch-Westenholz 1995 gives 70°/110°. For Babylon in 669 BC, 70.7° corresponds to declination 15.8°; heliacally rising Jupiter at the border was at 71.4° (dec. 16.7°) ([Kolev 2011 PDF](http://www.babylonianastrology.com/downloads/The_three_celestial_Paths_Rumen_Kolev_2011_May.pdf)).
- **Armillary.** Draw declination circles at ±17° (or ±16°). Optionally mark horizon azimuths 70° and 109° at φ = 32.5° N.

---

## 6. What to compute per input level

**Calendar facts:**
- The day begins at sunset. A month begins on the evening the new crescent is first seen. The calendar never fixed month lengths. From about 380 BCE intercalation followed the 19-year cycle: "the month Addaru 2 was intercalated, except in the year that was number 17 in the cycle, when the month Ulūlu 2 was inserted instead" ([Wikipedia, Babylonian calendar](https://en.wikipedia.org/wiki/Babylonian_calendar), citing Britton 2007).
- Horoscopes use only intercalary Addaru; "Ulūlu arku … is not used, or at least is not attested, in the horoscopes" (Rochberg p. 35).
- **Month names** (Rochberg p. 35, logogram and approximate months):

| Logogram | Month | Approx. |
|---|---|---|
| BARA₂ | Nisannu | Mar/Apr |
| GU₄ | Ajjāru | Apr/May |
| SIG | Simānu | May/Jun |
| ŠU | Du'ūzu | Jun/Jul |
| NE | Abu | Jul/Aug |
| KIN | Ulūlu | Aug/Sep |
| DU₆ | Tašrītu | Sep/Oct |
| APIN | Araḫsamna | Oct/Nov |
| GAN | Kislīmu | Nov/Dec |
| AB | Ṭebētu | Dec/Jan |
| ZIZ | Šabāṭu | Jan/Feb |
| ŠE | Addaru | Feb/Mar |
| ŠE.DIRI | Addaru II | (intercalary) |

- **Seleucid Era (Babylonian reckoning).** "the new year falls on 1 Nisanu (3 April in 311 BC), so in this system year 1 of the Seleucid era corresponds roughly to April 311 BC to March 310 BC" ([Wikipedia, Seleucid era](https://en.wikipedia.org/wiki/Seleucid_era)). So **S.E. = CE year + 311** from Nisannu onward, and CE + 310 before it.
- Parker & Dubberstein 1971 cover 626 BCE – 75 CE; van Gent's converter is [here](https://webspace.science.uu.nl/~gent0113/babylon/babycal_converter.htm).

### (a) Date only
- **Positions.** All seven bodies by sign, at 12:00 UT, or local noon if a timezone is known. Also compute them at the day bounds (00:00 and 24:00).
- **Moon ambiguity.** The Moon moves 11.8–15.4° per day; its sidereal sign changes on **43.9% of civil days** (measured 2026–2035). Output e.g. "Moon in Leo, passing into Virgo", and do not pick a single Moon-sign apodosis.
- **Planet status.** "with the sun" or "which had set, was not visible" when a planet is within its invisibility arc (see §8).
- **Lunar Three** for the birth month, computed at Babylon (32.54° N, 44.42° E):
  - previous month 29 or 30 days;
  - date of mid-month NA (first moonset after sunrise);
  - date of KUR (last crescent).
- **Nearest solstice or equinox,** as a Babylonian date.
- **Eclipses** within about ±5 months, with sign of totality. Mark ones not visible from Babylon as "passed by" or "watched for, not seen".
- **Lunar latitude direction** (MLC 2190 omen).
- **Apodoses:**
  - §2.1 obverse lines for the bodies "with/not with the sun". "Has come forth" equals heliacal visibility; treat this as an interpretive link.
  - The §2.1 zodiacal "place" lines.
  - LBAT 1593 lines.
  - Per-planet "place of X" lines as in MLC 2190: Jupiter, Venus, Mercury only, since no Saturn or Mars "place" apodosis is attested.

### (b) Date and place
- Local sunset and sunrise (`swe_rise_trans`) give the Babylonian day boundary, so a night birth gets the right day number.
- Lunar Six at the place.
- Eclipse visibility (`swe_lun_eclipse_when_loc`, `swe_sol_eclipse_when_loc`).
- Heliacal status at that latitude.

### (c) Date, time and place
- Exact positions, with degrees as in the Uruk texts.
- The Moon in cubits from the nearest Normal Star (1 cubit = 2°), but only if the Moon is above the horizon, which mirrors Rochberg p. 31.
- Watch, four-part division, and seasonal hour of birth.
- **No ascendant.**

---

## 7. Lunar Six and Lunar Three

Definitions from Brack-Bernsen, "Predictions of Lunar Phenomena in Babylonian Astronomy" ([PDF](https://epub.uni-regensburg.de/58011/1/21.UOS%20(Brack-Bernsen).pdf), pp. 19–20), verbatim:

| Term | Definition |
|---|---|
| ŠÚ | time from moonset to sunrise, measured at last moonset before sunrise |
| NA | time from sunrise to moonset, measured at first moonset after sunrise |
| ME | time from moonrise to sunset, measured at last moonrise before sunset |
| GE₆ | time from sunset to moonrise, measured at first moonrise after sunset |
| NAN (day 1) | the time between sunset and the setting of the moon, when it has become visible for the first time after conjunction |
| KUR | the time from moonrise to sunrise, when the rising moon is visible for the last time before conjunction |

Units are UŠ: 1 UŠ = 4 min (Rochberg p. 38).

- **Horoscope usage.** The "Lunar Three" used in horoscopes is Rochberg's definition in §1.2 (month length, mid-month NA date, KUR date).
- **Durations do appear.** Text 2:7 records them: new crescent visible 28 UŠ, and NA on the 14th = 4,40 UŠ. Text 7 rev. 5 has "The 13th day, 11 (UŠ was the duration of) lunar visibility after sunrise" (Rochberg pp. 38–39).
- **Feasibility.** Fully computable with `swe_rise_trans` for Sun and Moon around full and new moon.

---

## 8. Recommendations

1. **Ayanamsha: `SE_SIDM_BABYL_BRITTON` (38)** as default, with **`SE_SIDM_BABYL_HUBER` (12)** as an alternative.
   - Britton is the latest dedicated study. Its uncertainty is ±0.09° (manual §2.8.2), against Huber's ±20′ with a 1°08′ standard deviation.
   - The two differ by about 7′.
   - Fagan/Bradley is within 1′ of Huber, and Aldebaran-15-Tau within about 1′ of Fagan/Bradley.
   - Avoid Kugler 1 and 3, and Lahiri (≈0.9° off).
   - Label output "Babylonian sidereal (Britton 2010)".
2. **Day convention.**
   - The day runs sunset to sunset. A night birth before dawn carries the *next* day's number, with the formula "Day N, in the last part of the night of N+1" (Text 1).
   - Months start at first crescent, computed at Babylon by default.
   - For modern years apply the 19-year cycle rule (Addaru II; Ulūlu II in cycle year 17) and **label it a reconstruction**.
3. **Heliacal events.**
   - `swe_heliacal_ut`, `swe_heliacal_pheno_ut` and `swe_vis_limit_mag` are declared in `swephexp.h`, but **`swehel.c` is absent from `modules/astrofait/`**, so they will not link.
   - Either add upstream `swehel.c` (licence check needed; the manual says heliacal events have been included "From Swiss Ephemeris version 1.76 on"), or use a simple elongation/arcus-visionis threshold.
   - For the "with the sun" test, the horoscope convention ("in the same zodiacal sign as the sun", Rochberg p. 46) is itself an attested, easy rule.
4. **Output order.**
   - Date line (Babylonian month/day, S.E. year, watch or hour).
   - Moon, then Sun (Babylon style), then Jupiter, Venus, Mercury, Saturn, Mars.
   - Then "with the sun" or "had set" remarks, Lunar Three, solstice or equinox, eclipses, *bīt niṣirti* if desired (Jupiter → Cancer, Venus → Pisces, Mercury → Virgo).
   - Then the apodoses, verbatim, with their "(?)", "…" and "[…]" retained and each cited by tablet and line.
5. **Confidence labels.**
   - High: positions.
   - Medium: Lunar Six, eclipses, month numbering.
   - Low: crescent day, heliacal status, and mappings of "has come forth" or "region of sign" to computed conditions.

---

## 9. Still unverified (after rev. 2)

- **System A = 10° / System B = 8° vernal point.** No reachable page stated it; it is standard in Neugebauer, ACT and HAMA.
- **Ptolemy's arcus visionis values** (Saturn 11°, Jupiter 10°, Mars 11.5°, Venus 5°, Mercury 10°, *Almagest* XIII.7). No reachable source. The Wikipedia page "Arcus visionis" does not exist.
- **HIP numbers** in §5.1 (from memory). θ Cnc is absent from `sefstars.txt`.
- **Britton's 3.20° vs Huber's 3.08°** (abstract wording). The Semantic Scholar and PhilPapers pages were not retrievable; the SE manual confirms Britton −3.2° ± 0.09° and the 7′ difference.
- **Exact Hunger & Steele 2018 wording "+17°/−17°"** (their intro, as downloaded, says only "northern, middle and southerly ranges of declination"). The ±17° is from Wikipedia, citing Kugler–Schaumberger.
- **Pilloni's argument on Text 9 KI** (the de Gruyter page returned empty); Rochberg's own statement on the ascendant is verified.
- **Akkadian spellings of the full MUL.APIN constellation names** (taken from Wikipedia and CDLI, not collated).
- **Monroe's TCL 6 14 zodiac lines and LBAT 1593 lines** are his translations. They are verified as quoted, but not checked against Sachs or Reiner directly.
- **"Has come forth" (TCL 6 14) = heliacal rising,** and "region of sign" = Sun's sign: these are interpretations, not attested definitions.
