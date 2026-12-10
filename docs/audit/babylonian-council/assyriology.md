# Babylonian council: Assyriology position

Councilor: historian of Babylonian astral science (Assyriologist). Remit: fidelity to the
cuneiform sources and to the Late Babylonian horoscopic tradition. Written independently; the
measurement and design positions were not read.

Yardstick: the owner's launch instruction (a real, tradition-grounded Babylonian reading as the
Babylonian sky beside Jyotish; the Chaldeans' warning to Alexander as the model, Calanus beside
it) and ruling D7 (complement, never override; higher fidelity leads where only one can be shown;
`implementation_plan.md` §3 D7).

Access marks:
- **repo**: read in this repository, with path and line.
- **[V]**: fetched this session; URL in §5.
- **[S]**: search-result extract only; the page itself was not fetched.
- **recall**: from knowledge of the published work, not re-read here.

Confidence: **high**, **medium**, **low**.

## 0. Votes

| # | Item | Vote | Confidence |
|---|---|---|---|
| 1 | Sign colours | Keep them design-driven: no cuneiform source gives the signs colours. Use one scheme in both views: the armillary's two alternating muted tones (`#b8a782` / `#8e9bb3`) also in the skybox band, replacing the 12-hue wheel. The Sun's and the Moon's signs stay marked by opacity. | high (no source basis); medium (two-tone, hexes deferred to design) |
| 2a | HiredMan | **ram**: keep, on a better basis (Dumuzi the shepherd) | medium |
| 2b | Twins | **crow** (a raven pair, black and white) replaces lion | low |
| 2c | Furrow | **crow**: keep, on a better basis (the Raven beside the Furrow on the Uruk zodiac tablet) | medium |
| 2d | Scales | **scorpion**: keep ("Pincer"/"horn of the Scorpion") | high |
| 2e | Pabilsag | **horse**: keep; fantastic form centaur | medium |
| 2f | GreatOne | **fish** (Ea) replaces dog | medium |
| 2g | Tails | **fish**: keep, now attested; fantastic form the **swallow-fish** | medium |
| 3 | Date-only frame | **Babylon (32.54° N, 44.42° E) at sunset**: the Sun on Babylon's western horizon, the sunset that opens the Babylonian day the reading gives. Babylon's horizon is drawn; the frame stays `conventional`. Place frame: the same, at local sunset at the birthplace, turning from there. | Babylon: high; sunset: medium |
| 4 | Confidence by input level | **date 0.40, date+place 0.45, full 0.55** | medium |

## 1. Sign colours

**What the sources give.**
- No cuneiform text known to me assigns a colour to any of the twelve signs.
  - The repository already says so in three places (repo: `modules/visualizer/maps/skybox.json:1515`,
    `:2186`; `modules/visualizer/astrofait/armillary.html:53-57`;
    `docs/visualizer/astrofait-render.md` §5.1 "Colours").
  - Nothing I found this session contradicts it.
- Colours are attested for **planets**:
  - Mars is the "red star" and Jupiter "the White Star" (repo: `docs/research/babylonian-sky/horoscopes.md` §4);
  - Diodorus says the Chaldaeans read the planets "sometimes by their risings, sometimes by their
    settings, and again by their colour" (2.30.4; repo: `docs/research/babylonian-sky/alexander.md`, [V] there).
- Colours are attested for **single stars**:
  - "[The red star that stands between] the Old Man and Anu, is the Swallow" (Anu 6, Oelsner–Horowitz
    1997–98; ASE, Šinūnūtu, [V]);
  - the colour word in that line is restored.
- None of these is a colour of a sign.

**The one possible cuneiform route.** Late Babylonian astro-medical texts give each zodiacal sign
a **stone, a wood and a plant**:
- BM 56605: Heeßel, "Stein, Pflanze und Holz", *Orientalia* 74 (2005) 1–22 [S].
- The Uruk zodiac tablet VAT 7847 + AO 6448 lists "a certain city, a temple name and the
  designations for wood and stones … in tabular form for each constellation of the zodiac" (CDLI wiki, [V]).

Colours could in principle be derived from the stones (lapis blue, carnelian red, and so on). I could
not reach the sign-by-sign list: OAPEN and the FU Berlin pages are blocked in this session, and
Heeßel's article is not open. Even with the list, three problems remain:
- many Akkadian stone names are of uncertain identification;
- a stone's colour is a modern inference, not a colour the scribes gave to the sign;
- the result would be a `proposed` derivation, not a sourced scheme.

**"Sternreligion"-type schemes.** Seven-colour planetary schemes come from pan-Babylonist and
19th-century readings: the coloured stages of the Borsippa ziggurat, and Herodotus 1.98 on the walls
of Ecbatana (recall). They do not come from cuneiform texts. I would not use them.

**Considered and rejected: colouring the signs by the Paths of Enlil, Anu and Ea.** MUL.APIN puts
the zodiacal constellations in the three Paths (Wikipedia, MUL.APIN, [V]). The Paths are declination
zones of the older constellations, however, and the horoscopes' zodiac is twelve equal 30° signs.
Path colours would mix two different systems.

**Vote.**
- Keep the colours design-driven, labelled `proposed`, with no claim of a Babylonian scheme.
- The 12-hue wheel in the skybox (`skybox.json:2184-2296`) reads as a colour scheme. The Jyotish mode
  beside it does carry a sourced scheme (BPHS sign colours, `skybox.json:1093-1097`), so viewers may
  take the wheel for a tradition.
- The armillary's two alternating muted tones (`armillary.html:68`) show the boundaries "without
  claiming a scheme".
- I vote to use the two-tone alternation in both views.
- The hexes are a design matter, and I defer on them.

## 2. Familiar creatures for the seven signs without an obvious creature

The current rows are at repo `modules/visualizer/maps/familiar.json:5723-5945`. Only species
already in `tables.creatures` are proposed, except where a fantastic form is named.

| Sign | Current | Vote | Basis | Access | Conf. |
|---|---|---|---|---|---|
| HiredMan (LÚ.ḪUN.GÁ) | ram | **ram** (keep) | MUL.APIN annotates the Hired Man as Dumuzi, "imagined as a shepherd" (Wikipedia, MUL.APIN, [V]). A ram figure stands distinct on several kudurrus, and by MUL.APIN's time the stars were "identified with both Dumuzi's ram and a hired labourer" (Wikipedia, Aries, [V]; the kudurru identification is an interpretation). The current basis ("the later Greek figure") undersells this: the ram belongs to the Babylonian figure's own shepherd god. | [V] secondary | medium |
| Twins (MAŠ.TAB.BA.GAL.GAL) | lion | **crow** (a pair: one black, one white) | The constellation is Lugal-irra and Meslamta-ea: "two human figures, with beards", one with a whip or arrow, one with a sickle-axe (VAT 9428, Beaulieu et al. 2018; ASE, [V]). A Uruk list of zodiacal symbols gives Orion-and-Gemini as *amēlu* "people" (SpTU II 43; Foxvog 1993; ASE, [V]). So no animal is astral. The only animal attested for the pair is a hymn that calls them ravens, "respectively black and white" (Lambert, RlA 7 (1987) 144, via Wikipedia, [V]). The lion comes only through their equation with Nergal; it attaches to Nergal, not to them, and it repeats the Lion sign. | [V] secondary | low |
| Furrow (AB.SÍN) | crow | **crow** (keep) | The Furrow is Šala's ear of barley. A Seleucid tablet draws it as a woman holding an ear of grain (Wikipedia, Shala, [V]). The Uruk zodiac tablet VAT 7847 + AO 6448 shows "Leo, Hydra, Corvus and Virgo" (FU Berlin ZODIAC project, [S]): the Raven (UGA.MUŠEN, star of Adad, Šala's consort; MUL.APIN, recall) is drawn with the Furrow in the Uruk tradition itself. Birds are also linked to Šala (Wikipedia, Shala, [V]). This basis should replace "stands beside the Furrow in MUL.APIN" (recall only). | [V]/[S] | medium |
| Scales (ZI.BA.AN.NA) | scorpion | **scorpion** (keep) | MUL.APIN: "Libra, horn of Scorpius" (I ii 11; ASE, ZI.BA.AN.NA, [V]). The horoscope corpus itself writes the Moon "below the Pincer of the Scorpion" (AB 251 obv. 3, Rochberg 1998 p. 57; repo `horoscopes.md:60-62`). The Scales' symbol is the balance (*erin₂*, SpTU II 43; ASE, [V]), an object, so the scorpion is the right creature. Status can move to sourced. | repo, [V] | high |
| Pabilsag (PA.BIL.SAG) | horse | **horse** (keep); fantastic form centaur | Pabilsag is the archer (bow-armed warrior god). In his astral aspect he is plausibly the kudurru centaur-archer "with a horse's body and a scorpion's tail" (Wikipedia, Pabilsag, [V], which calls the identification an inference from the kudurru figure and Dendera). The horse is the figure's animal half. | [V] secondary | medium |
| GreatOne (GU.LA) | dog | **fish** | MUL.APIN I ii 20: *mul* GU.LA *ᵈ*É-*a* "Giant, Ea". An astrolabe has "The Giant // 140 // Lord of the Source, Ea" (BM 82923). ASE heads the entry "Not to be confused with *ᵈ*Gula" (ASE, GU.LA, [V]); Wikipedia, MUL.APIN agrees ("a common by-name of the god Ea/Enki", [V]). Gula's own constellation is the She-goat (Lyra) (Wikipedia, Pabilsag, [V]). The dog therefore rests on a minority reading: the one support is a Middle Babylonian Emar lexical forerunner glossing [GU.]LA as Ninkarrak (ASE, [V]), not a Late Babylonian text. Ea, god of the Apsû, is drawn with "streams of water and fish flowing from his shoulders" (Adda Seal, BM 89115; ASE caption, [V]). His emblem beast, the goat-fish, is already the GoatFish sign's, so the fish is his creature here. | [V] | medium |
| Tails (KUN.MEŠ / ZIB.ME) | fish | **fish** (keep); fantastic form **swallow-fish** | The Tails are those of the Swallow (SIM.MAḪ) and Anunītu. MLC 1866 calls the Swallow "a bird, a star with wings, flying". Late Babylonian practice turned it into the "Swallow-Fish": Seleucid seals from Uruk draw the sign as a fish (Anunītu) and a bird (the Swallow) with tails joined by a ribbon (Wallenfels 1994), and the scholiast on Aratus says the Chaldeans "called it the Swallow Fish" (ASE, Šinūnūtu, [V]). The fish is in the sign's Normal Star too: *DUR nu-nu*, the "ribbon of the fish" (repo `modules/babylonian/data/normal_stars.json:8`). So the fish is attested in the horoscopes' own period and is not only the later Greek figure. The swallow-fish (not in `tables.creatures`) is the faithful fantastic form; until it is added, `fantastic_form.babylonian` stays null. | repo, [V] | medium |

**Notes.**
- **Repeated creatures.** With these votes the crow stands for two signs (Twins, Furrow) and the
  fish for two (GreatOne, Tails); the scorpion already stands for Scales and Scorpion. I accept
  this: each pairing follows a source, and swapping in an unattested animal for variety would lower
  fidelity. If design needs all twelve distinct, I would rather keep the Twins' lion (the weakest
  vote above) than change the others.
- **Rows I keep as they are.** Stars (cow; GU₄.AN.NA, BM 32224), Crab, Lion and GoatFish (goat,
  fantastic form sea-goat) stand.
- **Further fantastic forms** that are attested but not in `tables.creatures` (recall, Black & Green
  1992):
  - the scorpion-man (*girtablullû*), for Scorpion (already noted at `familiar.json`, Scorpion row);
  - the fish-garbed *apkallu* or *kulullû* (fish-man) of Ea, for GreatOne;
  - a pair of ravens, black and white, for Twins.

  None is required.

## 3. The date-only frame

**Repository state.**
- Date frame: "ecliptic-up, the Sun's longitude at the east point (−z), no horizon"
  (`modules/visualizer/astrofait/sphere.py:23-25`, `:229-236`; `docs/visualizer/astrofait-render.md`
  §5.1; `skybox.json:1450-1462`).
- Place frame: "the horizon at conventional local noon" (`sphere.py:21-22`; `skybox.json:1438-1448`).
- Engine: the date-level reading moment is 12:00 UT, or local noon with a zone. The calendar is
  computed at Babylon and the day begins at sunset (`docs/modules/babylonian.md:31-32`).

**Assessment.** The Sun at the east point is the dawn and *hōroskopos* convention. Rochberg is
explicit that this is where Greek and Babylonian horoscopy part: the *hōroskopos* is "the point of
the ecliptic … rising at the moment of birth … The differences between Babylonian and Greek
horoscopes begin here" (p. 2; repo `horoscopes.md`, "Ascendant"). The Babylonian sky is horizon-based
and evening-first:
- the day begins at sunset (repo `babylonian.md`, Calendar);
- the month begins with the first crescent seen just after sunset at Babylon;
- TCL 6 14 obv. 27, "born when the moon has come forth", is applied on day 1, the evening of the
  first crescent (repo `babylonian.md`, Omens). Only a sunset frame shows this.
- The Lunar Three and Lunar Six are times measured from sunrise and sunset (repo `horoscopes.md` §7).
- The Babylon horoscopes quote the Moon's Normal-Star position from the Diary's night watch, "when it
  is above the horizon at (or near) the time of the birth" (Rochberg p. 31; repo `horoscopes.md` §1.2).
- MUL.APIN defines the Paths by rising points on the horizon (repo `astrofait-render.md` §5.1 Limits).

A horizonless frame is a modern abstraction. The armillary as an instrument is Greek anyway, but
within it the faithful conventional frame is the observer the tradition itself assumes: Babylon.

**Babylon as the observer** (high confidence). For a date-only reading Babylon is not an arbitrary
stand-in:
- the engine already computes the month, day, Lunar Three, eclipses (`visible_babylon`, Jupiter's
  presence) and the planets' visibility at Babylon when no place is given (repo `babylonian.md`,
  Calendar, Eclipses, Visibility);
- the scribes recorded their data at Babylon;
- the frame `babylonian_frame.date_lat` is already 32.54° (`skybox.json:2298-2301`).

Drawing Babylon's horizon makes the picture agree with the reading's own visibility statements.

**Sunset** (medium confidence). The Babylonian day begins at sunset, so the conventional moment is
the sunset that opens the Babylonian day the reading gives:
- with a noon reading of civil date D, that is the evening before D (the day labelled D runs from
  sunset of D−1);
- simplest form: the RAMC at which the Sun's reading longitude stands on Babylon's western horizon
  at 32.54° N (no clock needed). The bodies stay at the reading positions, and the Moon keeps its
  range arc.
- It remains `conventional: true`.
- Dimming below the horizon then matches the reading's Babylon visibility; the factor is a design
  matter.

Alternative, if design keeps the date frame horizonless: at least put the Sun at the **west** point
(setting), not the east.

**Place frame** (same reasoning, medium confidence). Start at the local sunset at the birthplace
that opens the Babylonian day, the day boundary the engine already uses there
(`computed_at: birthplace`), and turn from there. Local noon is the Western and Jyotish "noon chart"
convention.

The reading moment for positions (12:00 UT or local noon) can stay. The Uruk horoscopes give
positions for "that day" (Text 10, Text 5; repo `horoscopes.md` §1.3), and the window and range
already carry the uncertainty.

## 4. Confidence values by input level

What a genuine horoscope holds (Rochberg 1998 ch. 3, pp. 28–50; repo `horoscopes.md` §1.2), and how
much each input level recovers:

| Element of a Babylon-type horoscope | date | date + place | full |
|---|---|---|---|
| S.E. year, month | yes (modern dates: the reconstructed cycle) | same | same |
| Day number (day starts at sunset) | about 3/4 (a birth between sunset and midnight belongs to the next day; the hour is unknown) | same (the place gives the sunset, not the hour) | yes |
| Time (watch, seasonal hour, "beginning of night") | no | no | yes |
| Moon by sign (always given, Rochberg p. 39) | ~8% without a zone; ~56% with one | ~56% | yes |
| Moon in cubits from a Normal Star (Babylon texts) | no | no | yes |
| Sun, Jupiter, Venus, Mercury, Saturn, Mars by sign | yes (except ingress days) | yes | yes, with degrees as in Uruk |
| "With the sun" / "had set, not visible" | yes (at Babylon, as the scribes) | yes | yes |
| Lunar Three | yes (at Babylon, where the scribes measured it) | same | same |
| Nearest solstice or equinox | yes | yes | yes |
| Eclipses within about 5 months | yes (Babylon visibility, as recorded) | + visibility at the place (not a horoscope datum) | same |

Moon-sign row:
- **Without a zone**, the date-only window is 50 h (`modules/babylonian/cli.py:61-63`), so the Moon
  covers about 27–28° (the committed date sample spans 294.3°–322.4°, `astrofait-render.md` §5.1
  Checks). That arc crosses a sign boundary on roughly 90% of days.
- **With a zone (24 h)** the 43.9% of `horoscopes.md:377` applies.
- The "about 44%" quoted for date-only readings (`skybox.json:1504`; `babylonian.md:53`) therefore
  holds only when the zone is known.

Counting the ten rows equally:
- date only recovers about 7.4/10 without a zone (7.8/10 with one);
- date + place about 7.8/10;
- full about 10/10.

The place adds almost nothing the tradition recorded. No horoscope gives a birthplace, and every
datum it carries was computed or observed at Babylon. What the place does add is the zone (a narrower
Moon window) and the local sunset.

**Ceiling.** Even a full reading of a modern birth is not what a Babylonian scribe would have
written:
- **Calendar.** The month and year come from a 19-year cycle with no attested use after the 1st
  century CE; Nisannu now falls 16–38 days after the equinox (repo `babylonian.md`, Intercalation).
- **Positions.** The scribes' computed positions err by up to about 6° (MLC 2190 recomputation;
  repo `horoscopes.md` §1.3 (d)). Near a sign boundary a scribe could name a different sign; the
  engine gives the true sky.
- **Interpretation.** The omen layer is thin, partly broken, and linked to computed conditions by
  interpretation ("has come forth", "region of sign"; repo `horoscopes.md` §9). No living lineage
  carries it, as one does for Jyotish.

I put the full-data ceiling near **0.55** and scale the lower levels by their recovered share:
- date: 0.74–0.78 × 0.55 ≈ 0.41–0.43, voted **0.40**;
- date + place: 0.78 × 0.55 ≈ 0.43, voted **0.45** (the plan's value, within rounding);
- full: **0.55**.

The step from date to date + place should be small. The step from date to full is the time (the
watch, the Moon's sign and its Normal Star), not the place.

**For the reconciliation** (my reading of the tradition; not a vote, since it lies in the
measurement remit):
- **Coverage already counts items.** Coverage is `items_answered / 3` (date, place, time;
  `modules/visualizer/resolver/fidelity.py:110-112`, `modules/profile/uprofile/ingest.py:49`), so a
  date-only reading is reduced by coverage (1/3) and again by confidence.
  - In the horoscopes the three items are not equal. By the table above the date carries about
    three quarters of the content, the time about a fifth, and the place almost nothing.
- **Time uncertainty.** The Babylonian reading needs the time only to the watch (about 4 h) for
  everything except the Moon's degree and its cubits. A birth-time uncertainty of an hour or two
  therefore barely lowers its fidelity.
  - The current design (confidence by level only, not by `uncertainty_min`) is faithful in this
    respect.
  - Jyotish's 0.925 encodes only time precision (`fidelity.py:315-318`). The two confidences differ
    in kind.

## 5. Sources

Repository (repo):
- `implementation_plan.md` §1, §3, §4
- `docs/modules/babylonian.md`
- `docs/research/babylonian-sky/{horoscopes,alexander,armillary}.md`
- `modules/visualizer/maps/{skybox,familiar,clarity}.json`
- `modules/visualizer/astrofait/{sphere.py,armillary.html}`
- `docs/visualizer/astrofait-render.md` §5.1
- `modules/babylonian/{cli.py,engine.py,data/signs.json,data/normal_stars.json}`
- `modules/profile/uprofile/ingest.py`
- `modules/visualizer/resolver/fidelity.py`
- Rochberg, *Babylonian Horoscopes* (TAPS 88/1, 1998), as quoted in `horoscopes.md` (verified there
  against the archive.org OCR).

Fetched this session [V]:
- All Skies Encyclopaedia (Kurtik et al.):
  - GU.LA / Rabû: https://ase.exopla.net/index.php/Rab%C3%BB (MUL.APIN I ii 20; BM 82923; Emar
    forerunner; Adda Seal caption)
  - Šinūnūtu: https://ase.exopla.net/index.php/%C5%A0in%C5%ABn%C5%ABtu (MLC 1866 D i 4–9; Wallenfels
    1994 seals; Aratus scholion; Anu 6)
  - MAŠ.TAB.BA.GAL.GAL: https://ase.exopla.net/index.php/MA%C5%A0.TAB.BA.GAL.GAL (VAT 9428 and MLC
    1866 descriptions; SpTU II 43)
  - ZI.BA.AN.NA: https://ase.exopla.net/index.php/ZI.BA.AN.NA (MUL.APIN I ii 11; SpTU II 43)
- Wikipedia:
  - MUL.APIN (constellation table with gods and Paths)
  - Babylonian star catalogues
  - Aries (constellation): Dumuzi, the kudurru ram
  - Aquarius (constellation)
  - Pisces (constellation)
  - Libra (constellation)
  - Virgo (constellation)
  - Lugal-irra and Meslamta-ea (the raven hymn, citing Lambert, RlA 7 (1987) 144)
  - Shala
  - Gula (goddess)
  - Pabilsag
- CDLI wiki, "Zodiac Compilation Tablet" (AO 6448 + VAT 7847; city, temple, wood and stone per
  constellation): https://cdli.ox.ac.uk/wiki/zodiac_compilation_tablet
- ISAW, VAT 7847 object page (Uruk, early 2nd c. BCE).

Search extracts only [S]:
- FU Berlin ZODIAC project (VAT 7847 + AO 6448 shows Leo, Hydra, Corvus and Virgo).
- Heeßel, "Stein, Pflanze und Holz", *Orientalia* 74 (2005) 1–22 (a stone, a wood and a plant for each
  sign; BM 56605).
- Jena lexicon on *mul* GU.LA *ᵈ*É-*a*.

Recall only:
- Black & Green, *Gods, Demons and Symbols of Ancient Mesopotamia* (1992): kudurru symbols, the
  *girtablullû*, the *apkallu*.
- Seidl, *Die babylonischen Kudurru-Reliefs* (1989).
- Herodotus 1.98.
- MUL.APIN's Raven as the star of Adad.

## 6. Not reached

The following hosts are refused by this session's network settings:
- library.oapen.org (the open-access Geller or OAPEN volume);
- repository.library.brown.edu (Monroe 2016, *Advice from the Stars: The Micro-zodiac in Seleucid
  Babylonia*, which edits VAT 7847 + AO 6448 as Text 7);
- blogs.fu-berlin.de (the ZODIAC blog on astro-medicine).

They hold the sign-by-sign stone and wood lists (item 1) and the Uruk tablet's iconography (item 2).
With them allowed, the stone list could be checked as a basis for colours, and the Furrow/Raven
reading of VAT 7847 confirmed from the edition.
