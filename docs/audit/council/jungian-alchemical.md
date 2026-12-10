# Council opinion: jungian-alchemical

Member id: `jungian-alchemical`. This opinion places MatrixConformity's modules on Kircher's
*Systema Sephirothicum* (*Oedipus Aegyptiacus* II, 1653), with the seven double letters given
the planets of the Short / Long recension of Sefer Yetzirah. Both choices were ratified by the
owner. Each placement is argued from two things: what the module measures as a psychic
function, and what the sefirah stands for as a psychic function in Jung's alchemical psychology,
in the Christian-alchemical Kabbalah of Knorr von Rosenroth, Khunrath and Fludd, and in
Scholem's accounts.

## 0. Source base and access

Access marks follow the lexicon's convention: `full text` (read in this session), `quotation`,
`search result`, `recall` (stated from knowledge, not re-read here).

**What could be opened.** I read every repository document named in the brief in full text:

- `docs/audit/tree-of-life.md`, `docs/ARCHITECTURE.md` and `docs/OBJECTIVE.md`;
- the module documents for anima-animus, soi-r and borderline (§7-8);
- consistency (§1-3), intake (§1) and symbols;
- `docs/research/anima-animus-routing.md` §2.1;
- `modules/insights/engine.py` and `rules/anima_animus.json`, `rules/borderline.json`.

I read these lexicon entries through `python3 symbols.py show`: `luna`, `sol`, `coniunctio`,
`syzygy`, `anima_figure`, `animus_figure`, `rebis`, `hieros_gamos`, `self_mandala`, `sulphur`,
`green_lion`, `projection_alchemical`, `planet_venus`, `metal_copper`, `shadow` and
`individuation`. I also listed the bindings with `symbols.py bound soir` and `bound anima_animus`.

No external primary text could be opened:

- `www.sefaria.org` and `en.wikipedia.org` did not resolve (refused by the session's network
  policy). Following the session's instruction, I tried no further hosts.
- One web search returned snippets only: a Wikipedia summary of Kircher's tree, a tarot-history
  forum post, and some Golden Dawn PDFs that were not opened.
- No archive.org scan of Kircher, of *Kabbala Denudata* or of Khunrath was read.

Every traditional statement below is therefore `recall` unless it is marked otherwise.
Paragraph numbers in the Collected Works are given where I recall them. They are approximate,
and are marked "§ approx." where I am not sure.

**Sources used** (all `recall` unless marked):

| Work | What it gives this opinion |
|---|---|
| Jung, *Mysterium Coniunctionis* (CW 14), ch. I "The Components of the Coniunctio" (§§ 1-35 approx.) | Tifereth and Malchuth as king and queen, Sol and Luna, whose union is the hierosgamos. Jung takes this from Knorr von Rosenroth. |
| CW 14, ch. III "The Personification of the Opposites" (Sol, Luna, Sulphur) | Sol is consciousness; Luna is the unconscious and the anima; sulphur is the motive factor, desire and compulsion. These are the lexicon's own sources (`sol`, `luna`, `sulphur`, all `full text` as lexicon entries, `recall` as Jung). |
| CW 14, ch. V "Adam and Eve" (§§ 544-? approx.), the sections on Adam as the Original Man and on Adam Kadmon | Adam Kadmon as the Anthropos and an image of the self. The sefirot are his body, after *Kabbala Denudata*. Jung cites Knorr's *Adumbratio Kabbalae Christianae* and the Lurianic material in *Kabbala Denudata*. |
| Jung, *Aion* (CW 9ii), ch. III "The Syzygy: Anima and Animus" | The anima / animus is the projection-making factor and the bridge or function of relation to the unconscious. It is not the self. Quoted at second hand in `docs/research/anima-animus-routing.md` §2.1 (`quotation`). |
| *Aion*, ch. IV "The Self" and ch. XIV "The Structure and Dynamics of the Self" | The self as totality and centre. The quaternios of the Anthropos (the higher Adam) and of the lower Adam. The syzygy is subordinate to the self. |
| Jung, *Psychological Types* (CW 6), Definitions, "Soul" / "Soul-image" | The anima / animus is the "soul-image". Quoted in the routing research (`quotation`). |
| Jung, "The Transcendent Function" (CW 8) and "On the Nature of the Psyche" (CW 8, §§ 388ff approx., the *scintillae* and the starry sky of the unconscious) | Knowledge that arises from holding opposites. The natal sky as a projection of the archetypal pattern. |
| Jung, *Psychology and Alchemy* (CW 12) | The order of the opus. Projection into matter (lexicon `projection_alchemical`). |
| Knorr von Rosenroth (ed.), *Kabbala Denudata* (Sulzbach 1677; Frankfurt 1684) | The Lexicon "Loci communes cabbalistici", the Zoharic Idrot and Luria's *Liber de revolutionibus animarum*. Through these Jung met Adam Kadmon. |
| *Aesch Mezareph* ("Purifying Fire"), printed in *Kabbala Denudata*; Westcott's translation (1894) | An alchemical tree of metals on the sefirot. As I recall it: Keter is the metallic root; Binah lead; Chesed silver; Gevurah gold; Tiferet iron; Netzach and Hod the brass (copper, the two columns, hermaphroditic); Yesod quicksilver (argent vive); Malkhut the "metallic woman", the moon of the wise, the field into which the seed of the metals falls. I do not recall Chokhmah's metal reliably. Confidence medium-low. |
| Khunrath, *Amphitheatrum Sapientiae Aeternae* (1595 / 1609), the "Rosa" plate | The ten sefirot as concentric rings of light around a central Christ / Anthropos figure. The centre of the sefirotic figure is the Son and the Self (Jung's reading). |
| Fludd, *Utriusque Cosmi Historia* (1617-21) and *Mosaicall Philosophy* (1659) | The sefirot set against the planetary spheres: Keter primum mobile, Chokhmah the zodiac, Binah Saturn, Chesed Jupiter, Gevurah Mars, Tiferet Sun, Netzach Venus, Hod Mercury, Yesod Moon, Malkhut the elements. The divine light descends from the Tetragrammaton to the Sun, its tabernacle, and from the Sun to the sublunary world. |
| Scholem, *Major Trends in Jewish Mysticism* (1941), Lecture 6 (the Zohar) and Lecture 7 (Isaac Luria) | Lecture 6: the sefirot as the mystical body; Yesod as the channel of all upper powers into the Shekhinah; the Shekhinah as moon and bride. Lecture 7: tsimtsum, the kav, Adam Kadmon, the lights from his head, the vessels, their breaking, the partsufim, tikkun, the raising of the sparks. |
| Scholem, *On the Mystical Shape of the Godhead* (German 1962; English 1991): ch. 1 "Shi'ur Komah: The Mystical Figure of the Godhead"; ch. 4 "Shekhinah: The Feminine Element in Divinity"; ch. 3 "Tsaddik: The Righteous One" | Ch. 1: the measure of the divine body, and the sefirot as Adam Kadmon's limbs. Ch. 4: Malkhut as the feminine, the moon with no light of its own. Ch. 3: Yesod as the tsaddik, the phallic sefirah, the "all" (*kol*) that gathers the upper powers and pours them into the Shekhinah. Joseph is its exemplar because he kept the covenant against Potiphar's wife. |
| *Tikkunei Zohar*, second introduction ("Patach Eliyahu") | The body members of the sefirot (Malkhut the mouth), as in audit §1.1. |
| Sefer Yetzirah 1:7 ("their end is wedged in their beginning") and ch. 4 (the doubles, the gates of the head) | As in the audit, Gra-Ari numbering after Kaplan. |
| Wikipedia, "Tree of life (Kabbalah)" | Kircher's tree (1652-54) added the 22 letters to the paths, with divine names and astrological symbols. `search result` (snippet only). |

## 1. Placement table

The principle. For a Jungian reading, a sefirah is a psychic function within the body of the
Anthropos, and a module is a measurement of a psychic function. A module sits at the station
whose function is the one the module's numbers actually register, not the one its subject
matter mentions. Two tests decide the contested cases:

- **the planet test:** the sefirah's planet in Fludd and Kircher, its metal in *Aesch
  Mezareph*, and the lexicon's own planet / metal entries;
- **the operation test:** which alchemical operation the measurement belongs to.

| Station | Module(s) | Reason | Sources |
|---|---|---|---|
| **Keter** | **Inputs** (`subject.*`: birth data, Wechsler scores, answer sheets, raw chat exports and journal / blog texts, consent) | Keter is will before differentiation; in *Aesch Mezareph* it is the "metallic root", hidden in all the metals. The raw record of a life is undifferentiated in the same way: every station draws on it, and nothing in it is yet a reading. The raw input is also the alchemists' *prima materia*. Kabbalistically Keter and Malkhut are joined ("their end is wedged in their beginning"), so the crown and the matter are one stuff seen from the two ends. | *Aesch Mezareph* (recall); SY 1:7 (recall); CW 12, prima materia (recall); audit §7.1 (full text) |
| **Chokhmah** | **Jyotish** | Chokhmah is the first point, Abba, the seed. Fludd and the Golden Dawn give it the zodiac. Jung reads the starry sky as the projected image of the archetypal ground, the *scintillae* of the *lumen naturae*. A natal chart is the given archetypal seed-pattern before it takes form in a life. | Fludd (recall); CW 8 "On the Nature of the Psyche" (recall); `docs/modules/jyotish.md` (via audit, full text) |
| **Binah** | **PAS**, with the PASF knowledgebase as its reference corpus | Binah is Imma, the womb that gives the seed form in time. Its planet is Saturn and its metal lead (*Aesch Mezareph*): the nigredo, time and limit. PAS reads an inborn Primitive pattern laid over with Compensation (childhood, parental reward and punishment, guilt) and Modification (adult). Its "profound regression" is the return to the Primitive layer, a return into the mother. On Kircher's tree, under the ratified Short recension, the path into Binah from Keter is Bet, which is Saturn: the input reaches PAS on Binah's own planet. | Fludd; *Aesch Mezareph*; SY 4 Short (all recall); `OBJECTIVE.md` §2.1 (full text) |
| **Chesed** | **QCAE** | Chesed is outflow toward the other; its metal is silver (*Aesch Mezareph*), the receptive and reflecting metal. QCAE measures how far the subject's feeling flows out to and takes in the other's state (contagion, responsivity, perspective-taking). | *Aesch Mezareph* (recall); `OBJECTIVE.md` §2.7 (full text) |
| **Gevurah** | **RAADS-R** | Gevurah is *din*: boundary, restraint, the separating fire. Its metal is gold in *Aesch Mezareph*, red and fiery, and its planet is Mars in Fludd. RAADS-R registers circumscription: narrowed interests, sensory boundary, and social relatedness held at a distance. It also carries the system's only fixed cut-points, which are judgements. In alchemical terms this is *separatio*. | *Aesch Mezareph*, Fludd (recall); audit §3.1 (full text) |
| **Tiferet** | **Borderline composite** | Tiferet is the centre of the Anthropos, the Sun in Fludd, the heart and the place of the Self. Khunrath puts the Son at the centre of the sefirotic rose. The composite measures one thing only: whether the centre holds. Its items are identity disturbance, the vertiginous self, fullness against emptiness, and splitting between idealisation and devaluation. It takes no input of its own and balances Chesed (QCAE) against Gevurah (RAADS-R) as Tiferet does. It measures the Self by its failures of cohesion: a negative image of the centre, but of the centre. | Khunrath (recall); Fludd (recall); *Aion* ch. IV (recall); `borderline.md` §7-8 (full text) |
| **Netzach** | **SOI-R** | See §3.2. Venus, appetite and endurance; the brass / copper of *Aesch Mezareph*; desire that is not yet bound into covenant. | see §3.2 |
| **Hod** | **Chat intake, journal / blog intake of the subject's own writing, the text analysis (the "analysis tool")**, under an `intake.*` / `journal.*` namespace | Hod is Mercury, splendour, articulated form. *Hoda'ah* means acknowledgement, and also confession and thanks. The subject's own writing is the psyche acknowledging itself in words, and chat is the psyche in exchange with others. Mercurius is the messenger and the god of speech. Netzach and Hod are paired as the "thighs" and the source of prophecy, which is the inspired word. | Fludd (recall); Zohar on Netzach and Hod as the source of prophecy (via Scholem, *Major Trends* Lecture 6, recall); `docs/modules/intake.md` (full text) |
| **Yesod** | **Anima / Animus**, together with the visualizer's map layer (profile values to scene parameters, `symbol.active` evaluation) | See §3.1. The Moon, the tsaddik, the channel of union, the *kol* that gathers every upper light and pours it into the Shekhinah, the quicksilver (argent vive) of *Aesch Mezareph*: Mercurius duplex, the hermaphroditic mediator. The anima is "the projection-making factor" and the image-maker. The map layer is where measured values become images, which is the anima's work. | see §3.1 |
| **Malkhut** | **Rendered soul-image** (all channels, sky, metal, motion, form), **the write-up**, **the insights output** | Malkhut is the Shekhinah, Luna as bride, the moon with no light of its own, the "metallic woman" who receives the seed (*Aesch Mezareph*), and the mouth, the Oral Torah (Patach Eliyahu). The rendered image is the "soul-image" made visible, which is Jung's own name for the anima's product, so the anima's work lands here. Insights are the spoken, practical word ("says", "do"): the Oral Torah of the profile. | Scholem, *Mystical Shape* ch. 4 (recall); *Aesch Mezareph* (recall); CW 6, "Soul-image" (quotation); `modules/insights/engine.py` (full text) |
| *Da'at* (uncounted) | **Cross-exam consistency check**, with the **fidelity metric** it feeds | See §3.5. Da'at is the knowledge that comes from union ("Adam knew Eve"). The consistency module sets two answers to the same question against each other and asks the subject to account for the gap: the transcendent function in miniature. Fidelity is the resulting clarity. | CW 8 "The Transcendent Function" (recall); `consistency.md` §1 (full text) |
| *the vessels (kelim)* | **Universal Profile** | See §3.3. One vessel per station; the whole is the measured body (*shi'ur komah*) of the subject's Adam Kadmon, not a station. | see §3.3 |
| *the letters / paths* | **Symbol lexicon** | See §3.6. Symbols are the transformers of psychic energy, and letters are what the light passes through between stations. | see §3.6 |

## 2. The paths under Kircher's tree

**What I know of Kircher's arrangement.**

- Kircher's *Systema Sephirothicum* gives 22 channels (*canales*), each lettered, joining the
  ten sefirot. The letters run in alphabetical order over the same ten-station layout the
  Golden Dawn later used. (recall, medium confidence; that Kircher introduced the letters on the
  paths is a `search result`.)
- I know of **no difference in which letter joins which pair of sefirot** between Kircher and
  the Golden Dawn path table in audit §1.1. The Golden Dawn took the pairings over from Kircher
  through Mathers and Westcott. (recall, medium.)
- **Numbering.** Kircher numbers the channels 1-22. The Golden Dawn numbers them 11-32, after
  SY's 32 paths, counting the ten sefirot as paths 1-10. (recall, medium.)
- **Attributions.** The Golden Dawn's planet and sign attributions and its tarot trumps are its
  own; they are not Kircher's. Under the owner's ratification, Kircher's letters take the Short /
  Long planets, not the Golden Dawn's.
- **What I cannot settle.** Whether Kircher's plate prints planets or signs on the channels
  themselves, rather than only on or around the sefirot. The snippet says the plate carries
  "astrological symbols". A reading of the archive.org scan of *Oedipus Aegyptiacus* II.i is
  needed.
- **A tree that differs.** The d'Aquin tree (1625), which is often named as Kircher's model, is
  reported to lack the three paths among Netzach, Hod and Yesod (`search result`, forum post,
  not a scholarly source).

**The double letters under the Short recension fall where my placements put the planets.**

| Letter | Planet | Joins | Station's own planet | Reading |
|---|---|---|---|---|
| Bet | Saturn | Keter to Binah | Binah, Saturn | The input enters PAS on its own planet. |
| Peh | Venus | Netzach to Hod | Netzach, Venus | Leaves the Venus station. |
| Resh | Mercury | Hod to Yesod | Hod, Mercury | Leaves the Mercury station. |
| Tav | Moon | Yesod to Malkhut | Yesod, Moon | The image reaches the rendered soul by the lunar path. |

This pattern is not present under the Golden Dawn attribution. It is independent evidence for
SOI-R at Netzach (Venus) and Anima / Animus at Yesod (Moon).

**Path table under Kircher.** The pairings are as in the audit. Feeds follow my placements, and
"(existing)" marks feeds already declared in tracked documents (audit §4, full text).

| GD n | Kircher canal | Letter | Short / Long | Joins | Feed under this opinion |
|---|---|---|---|---|---|
| 11 | 1 | Alef | air (mother) | Keter to Chokhmah | input to Jyotish (existing) |
| 12 | 2 | Bet | Saturn | Keter to Binah | input to PAS (existing) |
| 13 | 3 | Gimel | Jupiter | Keter to Tiferet | `subject.*` to Borderline: the supplementary screeners |
| 14 | 4 | Dalet | Mars | Chokhmah to Binah | Jyotish timing (dasha, Sade Sati) to PAS observations: the seed timed into form |
| 15 | 5 | He | Aries | Chokhmah to Tiferet | `jyotish.dasha`, `.sade_sati` to Borderline (existing) |
| 16 | 6 | Vav | Taurus | Chokhmah to Chesed | Jyotish timing to QCAE retakes |
| 17 | 7 | Zayin | Gemini | Binah to Tiferet | `pas.contact`, `.compensation`, `.digit_symbol`, `.regression` to Borderline (existing) |
| 18 | 8 | Chet | Cancer | Binah to Gevurah | `pas.rf.primitive` to RAADS-R (rigidity against circumscription) |
| 19 | 9 | Tet | Leo | Chesed to Gevurah | QCAE to RAADS-R cross-check (existing) |
| 20 | 10 | Yod | Virgo | Chesed to Tiferet | `qcae.contagion_vs_perspective` to Borderline (existing) |
| 21 | 11 | Kaf | Sun | Chesed to Netzach | QCAE affective / cognitive to SOI-R: whether appetite meets the other as a person |
| 22 | 12 | Lamed | Libra | Gevurah to Tiferet | `raadsr.social_relatedness`, `.sensory_motor` to Borderline (existing) |
| 23 | 13 | Mem | water (mother) | Gevurah to Hod | `intake.text.language` to `raadsr.language` |
| 24 | 14 | Nun | Scorpio | Tiferet to Netzach | `soir.behavior`, `soir.desire_behavior_gap` to Borderline (existing) |
| 25 | 15 | Samekh | Sagittarius | Tiferet to Yesod | `anima_animus.projection`, `.stage` to Borderline (existing). Downward, in the Option A relay: the composite's centre to the image layer. |
| 26 | 16 | Ayin | Capricorn | Tiferet to Hod | intake / journal text to `borderline.bollas.widening_gyre`, `.merger_through_affliction`, `dsm.8` |
| 27 | 17 | Peh | Venus | Netzach to Hod | chat timeline to `soir.behavior` (Peh, the mouth: what was said against what was done) |
| 28 | 18 | Tzadi | Aquarius | Netzach to Yesod | `soir.desire` to the Anima / Animus eros routing. Appetite enters the image, but does not become it. |
| 29 | 19 | Qof | Pisces | Netzach to Malkhut | SOI-R to rhythm, the SOI-R write, SOI-R to motion (existing) |
| 30 | 20 | Resh | Mercury | Hod to Yesod | partner language in the subject's own texts to `anima_animus.polarity.observer` and `.face`. The word describes the image. |
| 31 | 21 | Shin | fire (mother) | Hod to Malkhut | `intake.*` / `journal.*` to the write-up and insights |
| 32 | 22 | Tav | Moon | Yesod to Malkhut | Anima / Animus to sound and to the write-up (existing). Under §4, every channel arrives here. |

## 3. The contested placements

### 3.1 Anima / Animus: Yesod, not Tiferet

What the module measures:

- **Stage:** how far the contrasexual figure has developed from instinct (Eve, physical power)
  to wisdom and meaning (Sophia, man of meaning).
- **Face:** positive or negative.
- **Polarity:** where the subject sits between masculine and feminine. The self-observer gap is
  stored as a projection signal.
- **Type:** the inferior function that carries the figure.
- **Routing:** decided first by the presentation the subject desires in a partner.

The module documents speak of projection, desire for a partner, and the image the subject
carries of the other sex. Psychically that is a **mediating and image-making function**, not a
centre.

Why Yesod:

1. **Jung distinguishes the syzygy from the self.** In *Aion* the anima / animus is the bridge
   to the unconscious and the projection-making factor (ch. III). The self is the totality that
   the syzygy points toward (ch. IV; the quaternios of ch. XIV). In the alchemical images the
   rebis and the *filius* are born *of* the conjunction of king and queen; they are not the
   queen. The lexicon holds the same order: `syzygy` precedes the `coniunctio`, which precedes
   the `rebis`, which precedes the stone, and `self_mandala` is bound only where *both* spreads
   reach the higher stages (full text, lexicon). Putting the anima at Tiferet would identify the
   figure with the Self. Jung names that identification as inflation, or possession by the
   anima.
2. **Yesod is the station of union, not of the united.** In Scholem's account the tsaddik is
   the channel through which Tiferet unites with the Shekhinah (*Mystical Shape* ch. 3;
   *Major Trends* Lecture 6). The routing's first rule is the partner the subject desires, and
   the borderline feed it supplies is projection onto partners. Both are the covenant function:
   the place where the self meets its other.
3. **The Moon, twice.** Fludd's Yesod is the Moon, and under the ratified Short recension the
   path out of Yesod, Tav, is the Moon. In CW 14 Jung reads Luna as the unconscious and the
   anima (lexicon `luna`, full text). The Moon reflects light it does not own, which is the
   exact psychology of projection.
4. **Mercurius duplex.** *Aesch Mezareph* gives Yesod quicksilver. For Jung, Mercurius is the
   hermaphroditic, two-faced mediator, the anima mundi in matter. Yesod is male as the tsaddik
   and lunar by planet. That makes it itself a syzygy, the right station for a module that scores
   *both* figures for every subject. The figure's sex there is decided by routing, not by the
   station.
5. **The treasury of images.** Yesod gathers (*kol*) all the upper lights and forms them for
   Malkhut. Jung calls the anima the "soul-image" (CW 6) and the archetype of the image-making
   psyche. The station that turns measurements into images (the visualizer map layer) belongs
   with it, and the rendered "soul-image" it produces is Malkhut.

The case for Tiferet, and why it fails. In CW 14 Jung pairs Tifereth and Malchuth as king and
queen (recall), and reads the animus in Sol. One could argue that the anima, being Luna, belongs
with Malkhut, and the animus, being Sol, with Tiferet. But that splits one module across two
stations. It also confuses the *figures' alchemical persons* (king and queen) with the
*function that relates them*. The module measures the relation: development, projection,
polarity balance. The relation is Yesod. In the king-queen image Tiferet is the conscious
dominant, Sol as consciousness (lexicon `sol`, full text). That is the centre the borderline
composite registers, not the contrasexual figure.

**Verdict: Yesod. Confidence 0.8.**

### 3.2 SOI-R: Netzach, not Yesod

SOI-R measures sociosexuality: behaviour, attitude and desire toward sex *without* commitment
(`soi-r.md`, Construct, full text). Its facets are appetite (desire), what was done (behaviour)
and what is permitted (attitude).

1. **Yesod is the covenant, not appetite.** The sign of Yesod is the *brit*, the covenant
   sealed on the body. Its exemplar is Joseph, who is called tsaddik because he *held* the
   covenant against appetite (Scholem, *Mystical Shape* ch. 3, recall). What SOI-R scores high
   is exactly what Yesod binds: sex released from union. To put it at Yesod would read the
   unbound as the binding.
2. **Netzach is Venus and appetite.** In Fludd and in the Golden Dawn, Netzach is Venus.
   *Aesch Mezareph* gives Netzach (with Hod) brass, which is copper, Venus' metal. The lexicon's
   own bindings fit:
   - `soir.desire` high binds to `sulphur`, which Jung reads as "desire, and also compulsion";
   - `soir.behavior` high binds to `green_lion`, raw nature and desire, whose green is the
     verdigris of copper and Venus (`metal_copper`).

   (lexicon, full text.)
3. **Netzach is endurance.** *Netzach* is victory and lastingness, the urge that persists.
   That suits a disposition the author insists is dimensional and stable (`soi-r.md`,
   Interpretation, full text). It also suits the Behaviour facet's counts over twelve months.
4. **The path does the binding.** On Kircher's tree, Netzach reaches Yesod by Tzadi. The
   proposed feed `soir.desire` to the Anima / Animus eros routing is the alchemically correct
   relation: desire (sulphur) is *brought to* the image and into union. It is not the union. The
   borderline feed `soir.desire_behavior_gap` (behaviour running ahead of desire) is a reading of
   Netzach's excess against the centre (Nun, to Tiferet).
5. **Kircher's own geometry.** Netzach's existing direct path to Malkhut (Qof) already carries
   SOI-R's rhythm channel. Appetite shows in the body's pulse without passing through the image.
   That is apt, and it is also the one direct reach of a side station into Malkhut that the tree
   allows.

**Verdict: Netzach. Confidence 0.8.**

### 3.3 The Universal Profile: the vessels, not a station

Lurianic doctrine (Scholem, *Major Trends* Lecture 7, recall) gives each sefirah its light and
its vessel (*keli*). The catastrophe of creation is the breaking of the vessels that could not
hold their light. The repair (*tikkun*) restores each light to a vessel organised in the
partsufim.

The profile's founding rule is that "every instrument keeps its own dimension (axis) and is
never merged into one flat score" (`OBJECTIVE.md` §1, full text). That is the doctrine of the
vessels: merging the namespaces would be the *shevirah*. The profile computes nothing (audit
§3.1, full text). It holds each station's light in its own vessel, as Malkhut does not. Malkhut
is the bride who *receives from Yesod* and manifests. The profile receives from every station
directly, and the rendered output only reads it.

Alchemically the profile is the *vas hermeticum*. The alchemists say "one is the vessel" (CW 12,
recall). Read with Luria, it is one vessel holding many: the measured stature, the *shi'ur
komah* (Scholem, *Mystical Shape* ch. 1, recall), of the subject's Adam Kadmon. It is the
whole body, so it cannot be one limb. Placing it at Yesod would make the gatherer of the six
into the holder of all ten, Keter's input and Jyotish included. Placing it at Malkhut would make
the receiver the container of what it receives, and Malkhut "has no light of its own".

**Verdict: the vessels of every station. Confidence 0.7.**

### 3.4 Chat intake and journal / blog intake: Hod

Hod is Mercury, articulated form, *hoda'ah*. Both intakes bring in the word:

- the journal is the subject's own word about themselves, the acknowledgement;
- chat is the word in exchange, Mercurius as messenger between persons.

The text analysis that reads them, the "analysis tool", is the same station's work.

Jungian support: the spoken and written word is where unconscious contents show without being
asked for. Free association and active imagination are both written practices. The "widening
gyre" (talk circling without centre) is detectable only here (proposed path Ayin, to Tiferet).
The alternative, Keter, holds the *raw* texts as input. The *reading* of words as words is
Hod's. Hod is the left-pillar station of form, opposite the appetite of Netzach: SOI-R reports
what was done, intake records what was said (Peh, the mouth, between them).

**Verdict: Hod. Confidence 0.75.**

### 3.5 The cross-exam consistency check: Da'at

Da'at is the knowledge born of union: "Adam knew Eve". It is the uncounted point where
Chokhmah and Binah conjoin, and in Lurianic teaching it extends down as the root of the six
lower sefirot (Scholem, *Major Trends* Lecture 7, on the partsufim, recall).

The consistency module does three things (`consistency.md` §1, full text):

- it sets two answers to the same question side by side (`ask_both`);
- it measures the divergence;
- where the divergence is high, it shows the subject both questions and both answers and asks
  for an explanation.

That is Jung's transcendent function in miniature (CW 8): two opposed positions held together
until a third, conscious understanding arises. The module stores that understanding. Its 0-1
scores feed the fidelity metric, and fidelity drives clarity: knowledge is what makes the image
sharp. It is hidden and uncounted in the right sense: it measures no psychic function of its
own, only the agreement of the others. It belongs off the count, as Da'at does.

**Verdict: Da'at, with the fidelity metric. Confidence 0.65.** The doubt: Da'at is supernal, and
the overlaps it reads are mostly among the lower questionnaires. The Lurianic extension of Da'at
into the lower six answers this, but that is a later doctrine than Kircher's tree.

### 3.6 Insights: Malkhut

The insights engine evaluates rules over a profile snapshot and emits, for each rule that fires,
"says" and "do" text grouped as now, pattern, relationship, timing and next step
(`modules/insights/engine.py`, `rules/*.json`, full text). It is output, not measurement: it
gives the profile speech and practical counsel.

- Malkhut is the mouth and the Oral Torah (Patach Eliyahu). The Oral Torah is the law applied
  to life, which is exactly "do".
- Malkhut is where Shekhinah dwells among the lower, in action (Assiah).
- Its rules cite the lexicon and the module documents, as the Oral Torah cites the Written.

**Verdict: Malkhut, beside the write-up. Confidence 0.7.**

### 3.7 The symbol lexicon: the letters on the paths

For Jung the living symbol is the transformer of psychic energy. It is the analogue through
which libido passes from one form to another (CW 8 "On Psychic Energy"; CW 5, recall). In
Sefer Yetzirah the letters are what the creative breath is formed into, and on Kircher's tree
they are what the light travels *through* between stations. The lexicon does exactly that: a
binding takes a dimension's value, under a condition, into a symbol, and the symbol's stored
colour, texture, rhythm and sound go on to the channels (`symbols.md` §1, §5, full text).

The lexicon is not a station. It has no psychic function of its own, it measures nothing, and
it is fed by six modules. It is the medium of passage. The fit is not perfect:

- its bindings currently run from stations straight to Malkhut, not along a particular path;
- its 252 entries do not number 22.

Read with Jung, the letters are classes of transformation, and the symbols are their instances.

**Verdict: the letters. Confidence 0.65.**

### 3.8 The uncontested placements, re-examined

| Placement | Verdict | Confidence | Note |
|---|---|---|---|
| Jyotish at Chokhmah | confirmed | 0.8 | The zodiac as the given pattern of the seed. |
| PAS at Binah | confirmed | 0.85 | Saturn and lead; form laid down in time; Bet-Saturn enters it. The strongest single fit. |
| QCAE at Chesed | confirmed | 0.7 | Silver, outflow and reflection. |
| RAADS-R at Gevurah | confirmed | 0.75 | Din and separatio. |
| Borderline at Tiferet | confirmed | 0.75 | The centre measured by its cohesion. The Jungian reading of Tiferet as the Self, the Son at Khunrath's centre and Fludd's Sun, fits a measure of whether the self holds together better than it fits any other module. |
| Inputs at Keter | confirmed | 0.7 | Keter as the metallic root; prima materia and crown as one. |
| Rendered soul and write-up at Malkhut | confirmed | 0.9 | The Shekhinah, the soul-image made visible. |

## 4. Question 3: how the light becomes Adam

**The descent as the sources give it** (Scholem, *Major Trends* Lecture 7; *Mystical Shape*
ch. 1; *Kabbala Denudata*; all recall):

1. **Ein Sof** is the infinite, without attribute.
2. **Tsimtsum.** Ein Sof withdraws into itself and leaves an empty space (*tehiru*, the
   primordial space). Only a residue of its light (*reshimu*) remains there.
3. **The kav.** A single line of light enters the space from the surrounding infinite.
4. **Adam Kadmon.** The first configuration of that light is Adam Kadmon, the primordial man,
   above the four worlds. The light streams out of the openings of his head: ears, nose and
   mouth, then the eyes.
5. **The vessels and their breaking.** The lights of the eyes were to be caught in the vessels
   of the ten sefirot. The vessels of the upper three held. The six from Chesed to Yesod
   shattered, and Malkhut's cracked. Sparks fell and were caught in the husks (*kelipot*).
6. **Tikkun through the partsufim.** The repair re-forms the lights into faces:
   - Arikh Anpin (Keter);
   - Abba and Imma (Chokhmah and Binah);
   - Ze'ir Anpin (the six, centred on Tiferet);
   - Nukba (Malkhut).

   Ze'ir Anpin and Nukba are reunited face to face through Yesod.
7. **The worlds and the earthly Adam.** Through Atzilut, Beriah, Yetzirah and Assiah the same
   figure is repeated at each level down to the earthly Adam (Adam ha-Rishon). His body was to
   complete the tikkun. His fall scattered the soul-sparks again, and their raising is the human
   task.
8. **The shi'ur komah.** The divine stature has a measure, and the sefirot are its limbs (the
   *shi'ur komah* tradition, and Patach Eliyahu).

Jung reads all of this as the projection of individuation:

- **Adam Kadmon is the Anthropos, the Self** (CW 14 ch. V; *Aion* ch. XIV).
- **Adam ha-Rishon is the empirical man.** Jung's two Adams are the higher and the lower, joined
  in the quaternio of *Aion*.
- **The scattered sparks** are the dispersed archetypal luminosities of the unconscious (the
  *scintillae*, CW 8).
- **Gathering the light** is the integration of unconscious contents into the whole.

Khunrath's rose and Fludd's descent of light through the Sun to the elements are the
Christian-alchemical form of the same figure: the light reaches the lower world *through the
centre*.

**May a module's light reach Malkhut directly?** On these sources, no. The inner light (*or
pnimi*) reaches the earthly Adam only by passing down through the vessels:

- the upper stations into Ze'ir Anpin (Tiferet);
- Ze'ir Anpin through Yesod, which gathers all (*kol*) into Malkhut;
- on Kircher's tree, also through Netzach and Hod, which touch Malkhut by Qof and Shin.

Psychologically this is not formalism. A content that reaches manifestation without passing
through the centre (the Self, the borderline station) and through the image-making function (the
anima, Yesod) is, in Jung's terms, an unintegrated autonomous complex: it acts on the image
without having been related to the whole. The alchemists likewise hold that the opus cannot skip
its stages.

What *may* touch every level at once is the surrounding light (*or makif*): the vessels' own
identity. In the system that is the profile namespaces, which hold each station's light
unmerged, and the "explain this colour / sound" back-link to them. This favours the audit's
**Option A** for everything that *shapes* the image: values descend Tiferet to Yesod to Malkhut,
with Tiferet relaying each upper namespace intact. Reading a vessel for provenance stays direct.

**What in the system corresponds to each stage:**

| Stage | In MatrixConformity |
|---|---|
| Ein Sof | the person, beyond any data |
| Tsimtsum | consent and the empty Universal Profile schema: the space cleared for measurement |
| Reshimu | the subject's prior observations kept in the append-only store |
| Kav | the `subject.*` input record entering through Keter's three paths |
| Adam Kadmon / shi'ur komah | the profile as the whole measured stature, one vessel per station (§3.3) |
| Lights from the head | the instruments themselves. SY 4's gates of the head (eyes, ears, nostrils, mouth) are the senses by which the light goes out. |
| Shevirat ha-kelim | fragmentation. It is what the Borderline station measures in the subject (identity diffusion, splitting). In the data it is what the consistency check finds as divergence, and what any merging of namespaces would cause. |
| Partsufim and tikkun | Ze'ir Anpin is the composite gathering the six around Tiferet. Nukba is the rendered image. Their face-to-face union through Yesod is the anima / map layer. |
| Adam ha-Rishon | the rendered soul-image and the write-up: the earthly likeness of the measured stature |
| Raising the sparks | retakes and growing fidelity, as the image sharpens over time |
| Or chozer (returning light) | the subject's own replies: consistency explanations and journal writing. These are the only upward movement. Today nothing written downstream is read back upstream (audit §2, no cycles). On these sources that is the missing half of the tikkun. |

## 5. Confidence in each contested placement

| Placement | Verdict | Confidence |
|---|---|---|
| SOI-R | Netzach | 0.8 |
| Anima / Animus | Yesod (with the visualizer map layer) | 0.8 |
| Universal Profile | the vessels (kelim) of every station; not a station | 0.7 |
| Chat intake and journal / blog intake | Hod (with the text analysis) | 0.75 |
| Cross-exam consistency check | Da'at (with the fidelity metric) | 0.65 |
| Insights output | Malkhut | 0.7 |
| Symbol lexicon | the letters on the paths | 0.65 |
| Light into Malkhut | only by descent through Tiferet and Yesod (Option A); direct reads only for vessel provenance | 0.7 |
| Kircher's letter-path pairings identical to the Golden Dawn's | yes, differing in numbering (1-22 against 11-32) and attributions | 0.55 (recall; check against the archive.org scan) |
