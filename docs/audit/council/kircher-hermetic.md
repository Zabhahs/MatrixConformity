# Council opinion: kircher-hermetic

Member `kircher-hermetic`. This is one of three opinions on where MatrixConformity's modules sit on
Kircher's *Systema Sephirothicum*. It argues only from the sources below and does not try to meet
the other opinions halfway. The audit it answers is [`../tree-of-life.md`](../tree-of-life.md).

## 1. Source base and access

Access marks follow the lexicon: `full text` (read in this session), `quotation` (read as quoted
elsewhere), `search result`, `recall` (from knowledge, not re-read).

| Work | Edition / copy | What was read | Access |
|---|---|---|---|
| Athanasius Kircher, *Oedipus Aegyptiacus*, tom. II pars I (Rome 1653), Classis IV "Cabala Hebraeorum" | archive.org `bub_gb_XjfzMnomDQoC` (Google scan, OCR text) | cap. III, the "Alphabetum mysticum" (pp. 214-219); cap. VIII, the ten sefirot with names, orders, intelligences, heavens, attributes and the faculties of the mind (pp. 289-296); cap. IX, the tree, the man, the 22 canals with their letters and seals, the mirror simile, the descent of souls, Cordovero's chain of reception (pp. 297-308) | `full text` (OCR; Hebrew is garbled in the OCR, so the Hebrew of names is read from the Latin transliteration beside it) |
| Kircher, *Oedipus Aegyptiacus*, tom. II pars II (1653) | archive.org `AthanasiiKircheriOedipusAegyptiacusVolII1653` | searched for the sefirotic material; Classis XII p. 494 only refers back to the tree ("arborem illam Cabalistarum celebrem, quam Sephiroth vocant") | `full text` (search of OCR) |
| Christian Knorr von Rosenroth, *Kabbala Denudata* I (Sulzbach 1677), Apparatus: *Loci communes cabbalistici* | archive.org `bub_gb_9uM5PKTVuUwC` | entries "Adam" / "Adam Kadmon" (with extracts from Vital's *Etz Chaim*, "Ozaroth Chajim, Tract. Adam Kadmon"), "Adamah", "Avir" (Da'at), "Ochel" (Yesod as the one who eats the influx), "Elohim Chayim" | `full text` (OCR) |
| S. L. MacGregor Mathers, *The Kabbalah Unveiled* (1887), Introduction and the *Idra Rabba* | archive.org `mathers-s.-l.-mac-gregor-the-kabbalah-unveiled-1887` | Introduction §§40-61 (divine names, orders, heavens, pillars, Adam Qadmon, the Edomite kings, the four worlds), Plate IV, *Idra Rabba* §675 | `full text` (OCR) |
| *Sefer Yetzirah* 4:4-12 | Sefaria, "Sefaria Community Translation" of the Warsaw 1884 edition | the seven doubles: planets, days and gates | `full text` |
| Golden Dawn correspondence tables; Aleister Crowley, *777* (1909) | none opened | archangels, Queen-scale colours, virtues and vices, body parts, the Lightning Flash, Da'at on the path of Gimel | `recall` |
| Cornelius Agrippa, *De occulta philosophia* III.10 | none opened | the ten names, orders, intelligences and heavens, the scheme Kircher and the Golden Dawn both follow | `recall` |
| Johannes Reuchlin, *De arte cabalistica* (1517); Pico, *Conclusiones* (1486); Guillaume Postel, Latin *Sefer Yetzirah* (1552) | Reuchlin found on archive.org (`b13135004_0001`, `_0002`) but not read | only general positions are used: the Christian reading of the sefirot, the 32 paths and the 50 gates of Binah | `recall` |
| Statement that the Golden Dawn took Kircher's path arrangement and letters but not his planet attribution; no tarot in Kircher | yeatsvision.com "Cabbala", mr-kaplan.com "Kircher's Tree of Life" | not opened | `search result` (confirmed for the letters by Kircher's canal list, which was read) |

**Network.** `archive.org` metadata, search and `/stream/` text were reachable with `curl`. The
archive.org download hosts (`*.ca.archive.org`) were refused, so no scan image was seen; every
Kircher and Knorr citation is to the OCR text. `www.sefaria.org` was reachable with `curl`.
WebFetch could not resolve `archive.org`, `www.sefaria.org` or `en.wikipedia.org`.
`sacred-texts.com` was not tried. Page numbers are those printed in the OCR running heads.

## 2. The attributions this opinion argues from

**Kircher's own attributions** (`full text`, *Oed.* II.i, Cl. IV, cap. VIII §II, pp. 292-295;
faculty column from p. 295; Latin gloss from the table on p. 290). The names of Chesed and Gevurah
are uncertain in the OCR. Cap. III (pp. 215-217) gives El to Chesed, Elohim to Gevurah, Eloah to
Tiferet, Shaddai to Yesod and Adonai Melekh to Malkhut, which is Agrippa's list.

| # | Kircher's gloss | Name | Angelic order | Intelligence | Heaven | Kircher's attributes (selection) | Mind joined to it by (p. 295) |
|---|---|---|---|---|---|---|---|
| 1 | Corona, Pater | Eheieh | Seraphim (Hayyot) | Metatron, *Sar ha-Panim* | primum mobile | "ens entium", gives essence to all; from it all numerations proceed, it from none | intellect |
| 2 | Sapientia, Filius | Iah | Cherubim (Ophanim) | Ratziel | firmament, "stellarum fixarum globus" | shows "the ineffable splendours of the ideal world"; the 32 paths go out from it (p. 308) | reason (*ratio*) |
| 3 | Intelligentia, Spiritus | YHVH Elohim | Thrones (Aralim) | Sabtaiel | Saturn | the great Jubilee, the great Sabbath, the fifty gates, "fundamentum spirituum", the river going out of paradise | discursive thought (*discursus*) |
| 4 | Gedulah, Magnificentia, Clementia | Eloah / El (see above) | Dominations (Hashmalim) | Tzadkiel | Jupiter | grace, mercy, right arm, white fire, east, upper waters; "whence is born love, which quickens all things, kindles them, and joins each in friendship in a lasting covenant of peace" | superior concupiscible faculty |
| 5 | Geburah, Pachad, Fortitudo, Severitas | (Y)Elohim (see above) | Powers | Camael | Mars | "rigour and gravity", "the negative precepts of the law", left arm, west, night, north; whence come the elements, "which oppose each other in endless war" | superior irascible faculty |
| 6 | Tiphereth, Pulchritudo | YHVH | Virtues (Malakhim) | Raphael | Sun | middle line, tree of life, "illuminating speculation", the written law, the high priest, "homo supremus sive Adam Coelestis"; "the cause of all harmony and beauty in the universe" | free will |
| 7 | Netzach, Victoria, Aeternitas | YHVH Tzevaot | Principalities (Elohim) | Haniel ("gratia conciliatrix", p. 217) | Venus | leg, foot, right column, the great wheel, the vision of the prophets; origin of plants | appetite and volition toward higher things |
| 8 | Hod, Laus, Honor, Decus | Elohim Tzevaot | Archangels (Bene Elohim) | Michael | Mercury | the left foot, "hinc trahitur serpens antiquus", "disciplina Domini"; origin of animals | appetite toward lower things, through action |
| 9 | Iesod, Fundamentum | El Chai | Angels (Cherubim) | Gabriel | Moon | the just one, the covenant of the Lord, the rainbow, the tree of knowledge of good and evil, "saeculum animarum"; "cause and origin of the particular genii assigned to each person" | contemplation, "the ascent and descent of the mind" |
| 10 | Malchuth, Regnum | Adonai | Ishim ("viri fortes") | Metatron, "into the whole elemental world under the Moon" | the elements | "speculatio non illuminans", "posteriora Dei", the end of all, the Bride, the Queen, the oral law, the Temple, the Gate of God; the treasury into which all the King's goods flow and from which they go to every creature; through it prophecy descends into men's minds | "the vehicle by which it [the mind] stands, the ethereal one" |

**Golden Dawn and *777*** (`recall`).

| # | Archangel | Queen-scale colour | Virtue / vice | Body |
|---|---|---|---|---|
| 1 | Metatron | white brilliance | attainment / none | cranium |
| 2 | Ratziel | grey | devotion | left side of face |
| 3 | Tzaphkiel | black | silence / avarice | right side of face |
| 4 | Tzadkiel | blue | obedience / bigotry, tyranny | left arm |
| 5 | Khamael | scarlet | energy, courage / cruelty | right arm |
| 6 | Raphael (some lists give Michael) | yellow | devotion to the Great Work / pride | breast |
| 7 | Haniel | emerald | unselfishness / unchastity, lust | loins, hips, legs |
| 8 | Michael (some lists give Raphael) | orange | truthfulness / falsehood | loins, legs |
| 9 | Gabriel | violet | independence / idleness | reproductive organs |
| 10 | Sandalphon | citrine, olive, russet, black | discrimination / avarice, inertia | feet, anus |

In the Golden Dawn, Yesod is also the "treasure house of images" (`recall`). The left and right in
*777*'s body column are those of a figure seen from behind; Kircher gives Chesed the right arm.

**Mathers** (`full text`, Introduction §§43-53) gives the same names and heavens, with two
differences in the angelic orders: Ashim at Yesod and Kerubim at Malkhut, where the Golden Dawn
has them the other way round. §55: "In their totality and unity the ten Sephiroth represent the
archetypal man, ADM QDMVN, Adam Qadmon, the Protogonos."

## 3. Placement table

| Station | Module(s) | Reason (from the attributions) | Sources |
|---|---|---|---|
| **Keter** | **the inputs**: the `subject.*` record (birth data, Wechsler scores, answer sheets, chat exports, journal and blog texts, routing answers) | Eheieh, "I am": the subject given before any reading. "From it all numerations proceed, it from none" is exactly the input node, which has no in-edge and feeds every module. Metatron, "prince of faces", stands at both ends (Keter and Malkhut, pp. 292, 295), as the inputs return in the write-up as the subject's own words and answers. | Kircher pp. 292, 295 `full text`; Mathers §42 `full text` |
| **Chokhmah** | **Jyotish** | Kircher's heaven for Chokhmah is "the globe of the fixed stars", and his intelligence is Ratziel, to whom cap. III also gives the zodiac ("Orbis signorum", p. 217). Mathers' heaven is Masloth, the zodiac (§53). Jyotish is sidereal: it measures the planets against the fixed stars (Lahiri ayanamsa) and reads the 27 nakshatras, which are fixed-star asterisms. Chokhmah is also the Father, the seed: the chart is fixed at birth. | Kircher pp. 217, 292 `full text`; Mathers §§43, 53 `full text` |
| **Binah** | **PAS** (with the PASF knowledgebase as its reference corpus) | Kircher glosses Binah as *Intelligentia*, and PAS is read from the subtests of an intelligence scale. The mind joins Binah "per discursum", the step-by-step reasoning the Wechsler subtests sample. Binah is Saturn and Sabtaiel (time and limit), the Mother who gives the seed form, and the fifty gates and great Sabbath (cycles of time). PAS lays an inborn Primitive pattern down into Basic and Contact layers over time. | Kircher pp. 290, 292, 295 `full text`; Mathers §44 `full text` |
| ***Da'at*** (uncounted) | **the cross-exam consistency check**, with the **fidelity metric** it feeds | Kircher's ten (p. 290) have no Da'at, so under the ratified tree it is not a station. Knorr supplies it: Chokhmah and Binah "cannot be joined except by means of Da'at, which unites them". Tiferet is the hidden man "concealed in the mystery of Da'at". The consistency check is knowledge of whether the readings agree, not a reading. It sits on Kircher's canal 3 (Gimel, Keter to Tiferet), the Golden Dawn's position for Da'at. | Knorr, *Loci communes* s.v. Avir and Adam `full text`; Kircher p. 290 `full text`; GD `recall` |
| **Chesed** | **QCAE** | Kircher: through Tzadkiel into Jupiter, "whence is born love, which quickens all, kindles, and joins each in friendship in a lasting covenant of peace". The mind joins Chesed by the superior concupiscible faculty, the movement toward the other. Empathy, affective and cognitive, is that outflow. In *777* the virtue is obedience and the vice bigotry, which are failures of perspective. | Kircher pp. 294-295 `full text`; *777* `recall` |
| **Gevurah** | **RAADS-R** | Kircher: "rigour and gravity", "the negative precepts of the law", Pachad (fear), the irascible faculty, the elements "in endless war". RAADS-R is the one instrument in the system that draws fixed lines with diagnostic cut-points, and its subscales read restriction (circumscribed interests) and over-reaction (sensory-motor). The Mem canal from Gevurah to Hod "carries the negative precepts" (p. 308), and RAADS-R's language subscale is the reading closest to Hod. | Kircher pp. 294, 308 `full text` |
| **Tiferet** | **the Borderline composite** | Kircher: the middle line, "the cause of all harmony", the heart of the world. It receives from Keter, Chokhmah and Binah "like a son from three parents" (p. 308) and is the trunk of the tree with the four branches around it (p. 300). The mind joins it by free will, and the borderline construct is about a self that does or does not hold together. Raphael, the healer, fits the composite's clinical counsel. Most to the point, Kircher calls Tiferet "homo supremus sive Adam Coelestis" (p. 294), so the self-image is the man at the centre. | Kircher pp. 294, 300, 308 `full text`; Knorr s.v. Adam §§4-6 `full text` |
| **Netzach** | **SOI-R** | Venus and Haniel; Kircher's faculty is "appetite and volition", and *777*'s vice is "unchastity, lust". SOI-R measures appetite for sex without commitment, in desire, attitude and behaviour. Yesod's attributes are the covenant and the just one: commitment kept. SOI-R measures the distance from that, so it is a Netzach reading looking at Yesod, not Yesod itself. | Kircher pp. 217, 294-295 `full text`; *777* `recall` |
| **Hod** | **chat intake, the journal / blog intake, and the text analysis** (with an `intake.*` / `journal.*` namespace) | Mercury and Michael; the Peh canal that enters Hod is sealed "Deus eloquiorum", God of utterances (p. 306), and Peh is the mouth (SY 4:11 puts the mouth on Tav and Peh on the right nostril, but the letter's name is "mouth"). From Hod "the ancient serpent is drawn" (p. 294): speech that can deceive. *777* gives Hod truthfulness against falsehood. That is the intake module's own preface, "auditing fictitious narratives against benchmark". The mind joins Hod "through action", and the subject's own writing and messages are things done. | Kircher pp. 294-295, 306 `full text`; `docs/modules/intake.md:1-3`; *777* `recall` |
| **Yesod** | **Anima / Animus**, and the visualizer's map layer (profile to scene parameters, `symbol.active`) | Kircher: Yesod is the "cause and origin of the particular genii assigned to each person" (p. 294). The personal genius is the figure Jung calls the soul-image. Gabriel, the Moon, the covenant (union of male and female), "saeculum animarum" (the age of souls), and in the Golden Dawn the treasure house of images. Knorr: Yesod "eats all the supernal influx, to send it down again into Malkhut" (s.v. Ochel), which is what the map layer does with the profile. | Kircher p. 294 `full text`; Knorr s.v. Ochel, Elohim Chayim `full text`; GD `recall` |
| **Malkhut** | **the rendered soul-image, the write-up, and the insights output** | Kircher: "speculatio non illuminans", a mirror with no light of its own; "posteriora Dei", what can be seen; the treasury the King's goods flow into and go out from; the gate; prophecy descends through it into men's minds. The mind joins Malkhut by "the ethereal vehicle", and the render's brief is an "angelic hologram" (`docs/visualizer/style.md`), a subtle body. The insights output gives counsel and "do" steps (`modules/insights/engine.py`, groups now / pattern / relationship / timing / next step). That is Assiah, the world of action, and Malkhut as the oral law: what is said to the person. | Kircher p. 295 `full text`; Mathers §60 `full text` |
| ***vessels*** | **the Universal Profile** | Not a station. Kircher's simile (pp. 303-304): one light through ten glasses of different colour, crystal, yellow, gold, red, green, purple, blue, scarlet, dark and black, comes out in ten colours although "the archetypal light is entirely the same in all numerations". The glasses are the vessels. Each profile namespace is one glass, and "never merged" is the rule that keeps the colours distinct. Kircher's "ten garments of God" (*decem vestimenta*, p. 292) are the same idea. | Kircher pp. 292, 303-304 `full text`; Mathers §57 `full text` |
| ***the letters / canals*** | **the Symbol lexicon** | Not a station. Kircher's 22 canals each carry a letter joined to the divine name YH, and "the 22 letters set before it make the names of things, the degrees of the beings of nature, signed by which they acquire from God the force to carry out their operations" (p. 307). His "mystical alphabet" (cap. III) indexes angels, heavens, elements and minerals by letter. That is a correspondence lexicon whose entries give things the force to act. The lexicon's symbols are stores of value that drive the channels and the write-up. *777* is the Golden Dawn's version of the same thing: a table of correspondences across traditions, keyed on the 32 paths. | Kircher pp. 215-219, 305-307 `full text`; *777* `recall` |

**Changes from the audit's proposal** (`tree-of-life.md` §7.1): the insights output is placed at
Malkhut; the Universal Profile is read as the vessels on Kircher's own simile; the consistency
check is put on canal 3. The rest confirms §7.1.

## 4. The contested placements

**SOI-R: Netzach.** Kircher gives the mind's joining to Netzach as "appetite and volition", to Hod
as appetite "through action", and to Yesod as "contemplation, the ascent and descent of the mind".
SOI-R is appetite (Desire), its endorsement (Attitude) and its acting out (Behavior); none of it is
contemplation. Venus and Haniel, and *777*'s "lust", are the planetary and moral sign of what is
measured. Yesod's own attributes (the just one, the covenant of the Lord, the rainbow of the
covenant) name commitment, which is the pole SOI-R scores against. The genitals belong to Yesod in
the body scheme, but the body scheme places the organ, not the appetite for variety. Placing
SOI-R at Yesod would also put two modules on one station that both read sexuality and partner
choice, while the Netzach-Yesod canal (Tzadi) is the natural line between them (SOI-R desire into
the eros routing step). **Confidence: 0.75.**

**Anima / Animus: Yesod.** Kircher's single most specific attribute settles it: Yesod is "the
cause and origin of the particular genii assigned to each person". The anima / animus is the
personal figure of the soul, and Jung's term for it is the soul-image. Gabriel, the Moon (Luna as
anima in the lexicon), the covenant of union and the "age of souls" all agree. Tiferet is the
Adam Coelestis, the self at the centre. The anima is not that self but the image through which it
reaches its bride. Knorr's entry on Adam puts it exactly: the name Adam comprehends Tiferet and
Malkhut, male and female, and Yesod is the link that passes the influx between them. Placing the
anima at Tiferet would merge the figure with the self it compensates. **Confidence: 0.8.**

**The Universal Profile: the vessels of every station.** Kircher's mirror simile is the
decisive text: one light, ten glasses, ten colours, and the light is unchanged in itself. The
profile computes nothing and holds one namespace per instrument, each an immutable record of how
the one subject came through that instrument. Putting it at Malkhut would confuse the store with
the manifestation: Malkhut "has no light of its own" but does show. Putting it at Yesod would
confuse it with the image-making that Yesod does. **Confidence: 0.7.** Second choice is Malkhut,
as the treasury "into which all the goods of the King flow" (p. 295).

**Chat intake and the journal / blog intake: Hod.** Covered in the table. The serpent drawn from
Hod and *777*'s truthfulness / falsehood pair match the intake's mandate to audit fictitious
narratives, and the canal into Hod is sealed "God of utterances". **Confidence: 0.8.**

**The cross-exam consistency check: Da'at.** Knorr's Da'at is the knowledge that joins the two
supernal readings, and the consistency check is the knowledge that joins the instruments'
readings. It is hidden (it writes no image of its own) and uncounted (Kircher's ten omit it).
Under the ratified tree, its honest location is canal 3 (Gimel, Keter to Tiferet): it reads the
raw answers that Keter holds and sends a measure of coherence toward the centre. **Confidence:
0.65.** The weakness is that Da'at is not in Kircher; it enters from Knorr and the Golden Dawn.

**The insights output: Malkhut.** It is an output to the person, and Kircher's Malkhut is where
"prophecy descends into men's minds": counsel arrives at the receiving station. Its "do" lists
are Assiah, the world of action (Mathers §60). Hod was considered: it is words, and Mercury is
the messenger. Hod gathers and articulates the subject's own language, though; it does not speak
to the subject. **Confidence: 0.65.**

**The symbol lexicon: the letters on the canals.** As in the table: Kircher's letters "make the
names of things" by which they act, and *777* is a correspondence lexicon keyed on the paths.
One addition to the audit's framing: the 777 tables also give correspondences for the ten
sefirot, so the lexicon is the letter layer of all 32 paths of wisdom (SY 1:1), not only of the
22 canals. **Confidence: 0.75.**

**The uncontested placements, re-examined.**

| Placement | Verdict | Confidence | Note |
|---|---|---|---|
| Inputs at Keter | confirmed | 0.85 | "From it all proceed, it from none." |
| Jyotish at Chokhmah | confirmed, strengthened | 0.9 | Kircher's heaven for Chokhmah is the sphere of the fixed stars, and Jyotish is sidereal. |
| PAS at Binah | confirmed, strengthened | 0.85 | Kircher's gloss is *Intelligentia*. |
| QCAE at Chesed | confirmed | 0.8 | "Whence is born love, which joins each in friendship." |
| RAADS-R at Gevurah | confirmed | 0.7 | "Rigour", "the negative precepts", fixed cut-points. |
| Borderline at Tiferet | confirmed | 0.75 | It receives from all; Adam Coelestis; free will. Bollas's turbulence is Mars-like, but the station follows the composite's structural role and its subject, the self. |
| Rendered soul and write-up at Malkhut | confirmed | 0.9 | A mirror that shows a light it does not make. |

## 5. The paths under Kircher

**Kircher's canal list** (`full text`, *Oed.* II.i, Cl. IV, cap. IX, pp. 305-307): twenty-two
"canales seu rivi", each derived *ex* an upper station *in* a lower one. Each is sealed with its
letter plus YH and given a divine title. All titles are from the Latin; the Hebrew in the OCR is
garbled.

| Kircher no. | GD no. | Letter | Kircher: from → to | Seal / title | SY class; Short/Long attribution (SY 4:5-11, Warsaw text, `full text` for the doubles) | Feed under this opinion | Status |
|---|---|---|---|---|---|---|---|
| 1 | 11 | Alef | Keter → Chokhmah | AHY, "Deus infinitudinis" | mother; air | `subject.*` birth data → Jyotish | existing |
| 2 | 12 | Bet | Keter → Binah | BHY, "Deus sapientiae" | double; **Saturn**, Sunday, right eye | `subject.*` Wechsler scores → PAS | existing |
| 3 | 13 | Gimel | Keter → Tiferet | GHY, "Deus retributionis" | double; **Jupiter**, Monday, left eye | raw answers → consistency check (at Da'at, on this canal) → `consistency.*`; also the "optional supplementary screeners" → Borderline | proposed |
| 4 | 14 | Dalet | Chokhmah → Binah | DHY, "Deus portarum lucis" | double; **Mars**, Tuesday, right ear | `jyotish.dasha` / `sade_sati` → PAS timing tag | proposed |
| 5 | 15 | He | Chokhmah → Tiferet | HHY, "Deus de Deo" | simple; Aries | `jyotish.dasha`, `sade_sati` → Borderline | existing |
| 6 | 16 | Vav | Chokhmah → Chesed | VHY, "Deus conditor" | simple; Taurus | `jyotish.dasha` → QCAE retake timing | proposed |
| 7 | 17 | Zayin | Binah → Tiferet | ZHY, "Deus fulgoris" | simple; Gemini | `pas.contact`, `.compensation`, `.digit_symbol`, `.regression` → Borderline | existing |
| 8 | 18 | Chet | Binah → Gevurah | ChHY, "Deus misericordiae" | simple; Cancer | `pas.rf.primitive` → RAADS-R (rigidity against circumscribed interests) | proposed |
| 9 | 19 | Tet | Chesed → Gevurah | THY, "Deus bonitatis" | simple; Leo | QCAE → RAADS-R cross-check (`OBJECTIVE.md:229-230`) | existing |
| 10 | 20 | Yod | Chesed → Tiferet | YHY, "Deus principium" | simple; Virgo | `qcae.contagion_vs_perspective` → Borderline | existing |
| 11 | 21 | Kaf | Chesed → Netzach | KHY, "Deus immutabilitatis" | double; **Sun**, Wednesday, left ear | QCAE affective / cognitive → SOI-R context; route for QCAE → sound (with 19) | proposed |
| 12 | 22 | Lamed | Gevurah → Tiferet | LHY, "Deus [3x] semitarum sapientiae" (the number reads "30" in the OCR) | simple; Libra | `raadsr.social_relatedness`, `.sensory_motor` → Borderline | existing |
| 13 | 23 | Mem | Gevurah → Hod | MHY, "Deus arcanus" | mother; water | intake language ↔ `raadsr.language`; route for RAADS-R → texture (with 21) | proposed |
| 14 | 24 | Nun | Tiferet → Netzach | NHY, "Deus 50 portarum lucis" | simple; Scorpio | `soir.behavior`, `soir.desire_behavior_gap` → Borderline (runs **upward**, see below) | existing |
| 15 | 25 | Samekh | Tiferet → Yesod | SHY, "Deus fulciens" | simple; Sagittarius | down: Borderline (composite and relayed upper namespaces) → map layer; up: `anima_animus.projection`, `.stage` → Borderline | existing (up); proposed (down) |
| 16 | 26 | Ayin | Tiferet → Hod | ʿHY, "Deus auxiliator" | simple; Capricorn | `intake.text` → Bollas widening gyre, merger, DSM 8 (runs **upward**) | proposed |
| 17 | 27 | Peh | Netzach → Hod | PHY, "Deus eloquiorum" | double; **Venus**, Thursday, right nostril | chat timeline ↔ `soir.behavior` | proposed |
| 18 | 28 | Tzadi | Netzach → Yesod | TzHY, "Deus iustitiae" | simple; Aquarius | `soir.desire` → Anima / Animus eros routing step | proposed |
| 19 | 29 | Qof | Netzach → Malkhut | QHY, "Deus rectitudinis" | simple; Pisces | SOI-R → rhythm, motion; route for QCAE → sound | existing |
| 20 | 30 | Resh | Hod → Yesod | RHY, "Deus caput" | double; **Mercury**, Friday, left nostril | intake partner language → `anima_animus.polarity.observer`, face | proposed |
| 21 | 31 | Shin | Hod → Malkhut | ShHY, "Deus Salvator" | mother; fire | `intake.*`, `journal.*` → write-up and insights; route for RAADS-R → texture | proposed |
| 22 | 32 | Tav | Yesod → Malkhut | ThHY, "Deus finis omnium" | double; **Moon**, Saturday, mouth | map layer and Anima / Animus → every channel, the write-up and insights | existing (sound, write-up); proposed (all) |

**Where Kircher differs from the audit's Golden Dawn table** (`tree-of-life.md` §1.1, §4). How
each point is known is marked.

1. **Geometry and letter order: no difference.** Kircher's 22 canals join the same pairs with
   the same letters in the same alphabetical order as the Golden Dawn's paths 11-32. `full text`
   (pp. 305-307), agreeing with the `search result` that the Golden Dawn took them from him.
2. **Numbering.** Kircher numbers the canals 1-22, not 11-32. He treats the "32 paths of
   wisdom" separately, as luminous ways that go out from Chokhmah (p. 308), without numbering
   the sefirot as paths 1-10. `full text`.
3. **Direction.** Every canal is a derivation *from* the upper station *into* the lower one. The
   three horizontals run right to left: Chokhmah → Binah, Chesed → Gevurah, Netzach → Hod.
   `full text`. The audit's table has no direction. Under Kircher, the existing feeds on
   **Nun** (SOI-R → Borderline) and **Samekh** (Anima / Animus → Borderline) run against the
   canal, and so would the proposed feeds on **Ayin** (intake → Borderline), **Mem** (intake →
   RAADS-R) and **Peh** if it ran Hod → Netzach. Section 6 reads these as ascending
   (returning) movement, which Kircher allows to the mind but not to the influx. They are
   legitimate as reads by a higher station of what lies below it. They are not the light by which
   the lower station or the output is formed.
4. **What a canal carries.** Kircher puts a sealed divine title on each canal, not a planet, sign
   or element. Planets reach letters only in his separate 27-letter "mystical alphabet" (cap. III,
   pp. 215-218), which runs the planets down Kaf (primum mobile), final Kaf (zodiac), Lamed
   (Saturn), Mem (Jupiter), final Mem (Mars), Nun (Sun), final Nun (Venus), Samekh (Mercury) and
   Ayin (Moon). It does not use the SY doubles at all. `full text`. So the owner's Short/Long
   ratification conflicts with nothing Kircher put on the canals. The Golden Dawn planet column
   in the audit's table does not come from Kircher. `search result` for the Golden Dawn's
   source; `full text` for Kircher's absence of it.
5. **Short/Long on Kircher's tree.** With the ratified recension (`full text`, SY 4:5-11), four
   of the seven doubles carry the planet of the sefirah at one end of their canal: Bet-Saturn
   ends in Binah, Peh-Venus starts in Netzach, Resh-Mercury starts in Hod, Tav-Moon starts in
   Yesod. Gimel-Jupiter, Dalet-Mars and Kaf-Sun do not. This is an observation, not a claim of
   either source.
6. **Tiferet's three parents.** Kircher states that canals 1-3 found the three emanations "in
   Tiferet, which is the centre of all creation", and that Tiferet receives from Keter, Chokhmah
   and Binah "like a son from three parents" (p. 308). Canal 3 (Gimel) therefore matters more
   in Kircher than the audit's "unoccupied" suggests. `full text`.
7. **Precepts on the side canals.** Chesed–Netzach carries the affirmative precepts and
   Gevurah–Hod the negative ones (p. 308). `full text`. This supports QCAE (affirmative) feeding
   down Kaf and RAADS-R (negative) feeding down Mem.
8. **No Da'at, no tarot.** Kircher's tree has ten stations only, and no tarot trump on any canal.
   `full text` for both, from the canal list and the table on p. 290; `search result` agrees on
   the tarot.

**Feeds that lie on canals under this opinion.**
- Existing: 1, 2, 5, 7, 9, 10, 12, 14 (upward), 15 (upward), 19, 22. That is 11 of 22.
- Proposed: 3, 4, 6, 8, 11, 13, 16, 17, 18, 20, 21, and 15 downward. With these, all 22 are
  occupied.

**The off-path reads into Malkhut**, rerouted as section 6 requires:
- Jyotish → base colour, colour shift, sky, metal: 5 → 15 → 22.
- PAS → texture: 7 → 15 → 22.
- QCAE → sound, motion: 11 → 19, or 10 → 15 → 22.
- RAADS-R → texture, motion: 13 → 21, or 12 → 15 → 22.
- Borderline → rhythm, sound, write-up: 15 → 22.
- Fidelity / clarity from Da'at: 3 → 15 → 22, down the middle pillar.

## 6. Question 3: how the light becomes Adam

**What the sources say.**

1. **The hidden source.** Kircher's En Sof is "non ens", the inaccessible abyss into which the
   light withdraws (p. 290). It is above every station.
2. **Adam Kadmon, two senses.**
   - Knorr, quoting the Tikkunim: "There is no sefirah that is not called Adam, but the highest
     Adam of all is the Crown: his name is Adam Kadmon, the prior man, because he is before all
     Atziluth" (s.v. Adam §3, `full text`). From Vital's *Etz Chaim* (Knorr, s.v. Adam Kadmon,
     `full text`), "since the light of the Infinite was too great to be borne, it could not be
     received except by means of this Adam Kadmon". Even he cannot be received in his inner
     nature until "his lights went out again through certain openings, like windows, which are
     called in him ears, eyes, nose and mouth". And "the light from this Adam Kadmon is only one,
     but the further it goes from its source the grosser it becomes, by the degrees of its
     descent".
   - Mathers §55 and Kircher pp. 300-301 give the second sense: the ten together are the
     archetypal man.
3. **The windows are the seven gates.** SY 4:5-11 (`full text`) puts the seven doubles on two
   eyes, two ears, two nostrils and the mouth, the "seven gates in the person". These are the
   same openings by which Adam Kadmon's light becomes receivable.
4. **Unbalanced worlds first.** Mathers §§41, 56 (`full text`): before the balanced form, "certain
   primordial worlds were created, but these could not subsist, as the equilibrium of balance was
   not yet perfect". These are the kings of Edom, "the world of unbalanced force".
5. **Worlds and men.** Kircher (pp. 299-300) has the light go from God into the angelic world,
   from angels into the stars, from stars into the elements, from elements into bodies, "so that
   all things are in all things in their own mode". He adds three men, archetypal, celestial and
   terrestrial, each male and female (p. 300). Mathers §§57-60 gives four worlds, Atziluth,
   Briah, Yetzirah and Assiah, "each containing a repetition of the Sephiroth, but in a
   descending scale of brightness".
6. **The route of the descent.** This is explicit in Kircher (p. 300). The seminal reasons in the
   three supernal sefirot are sent into the angelic world, with the sidereal world answering it,
   "and most of all into Tiferet alone, the heart of the world, the marrow of the cosmic tree;
   whence, by the mediation of Yesod or the foundation, they are at last collected by Malkhut,
   the sublunar world, and produce the variety of things we admire".
   - He quotes Cordovero's chain (p. 305, from *Pardes*). "The power of Malkhut is in Yesod,
     because Malkhut must receive from Yesod as its superior", and so on up through Hod, Netzach,
     Tiferet, Gevurah, Chesed, Binah and Chokhmah to Keter. Each superior acts on the next "as an
     active principle", and each inferior is passive toward its superior.
   - Knorr's Yesod "eats all the supernal influx, so as to send it down again into Malkhut".
   - Mathers §51: each sefirah is "receptive with regard to the Sephira which immediately
     precedes it … and transmissive with regard to the Sephira which immediately follows it".
   - The Golden Dawn's Lightning Flash (`recall`) is the same order, 1 to 10, ending Yesod →
     Malkhut.
7. **Adam made.** Kircher calls Tiferet "Adam Coelestis" (p. 294). Knorr: the name Adam
   "comprehends Malkhut and Tiferet, male and female" (s.v. Adam §7), and Malkhut is the lower
   Adam and Adamah, the earth (§§2, Adamah). The manifest Adam is Tiferet joined to Malkhut
   through Yesod.
8. **The fall and the repair.** "When a branch is cut from this tree, the influx into the next
   lower is said to be denied." In Adam's sin the seven lower were cut off, and the canals
   "obstructed by sin" were reopened in the Christian reading by the Messiah through seven
   sacraments (p. 300). Kircher also gives the souls' own descent (p. 304): souls go "from the
   supreme Crown and Binah through the canals of the ten sefirot, and the habit of the one born is
   such as the nature of the sefirah through which it passed". This is the source of the
   diversity of complexions in men.

**Answer for the system: no direct reads into Malkhut.** A module's light does not reach the
rendered output directly. It reaches Malkhut only by descending through the stations between, by
the canals: ultimately through Yesod, or through Netzach (Qof) and Hod (Shin), which Kircher's tree
also has. All the sources agree: Kircher's route through Tiferet and Yesod, Cordovero's chain,
Knorr's Yesod that eats and passes on the influx, Mathers' receptive-transmissive rule, and the
Lightning Flash. Malkhut is "speculatio non illuminans": it shows only what has come down to it.
This is the audit's **Option A** (`tree-of-life.md` §7.3).
- The upper stations reach the output through Tiferet, which relays each upper namespace intact
  as well as computing its composite.
- From Tiferet the light passes to Yesod, where the map layer turns it into images, and then to
  Malkhut.
- The side canals Kaf → Qof and Mem → Shin are the lawful bypass of the middle pillar for
  Chesed and Gevurah.
- Reads that run upward (SOI-R and Anima / Animus into the composite, journal text into it) are
  the mind's ascent. They let a higher station judge what lies below. They never carry light down
  to the output.

**What corresponds to each stage of the descent.**

| Stage (sources) | In the system |
|---|---|
| En Sof, "non ens" (Kircher p. 290) | the person as such, never measured |
| Adam Kadmon as Keter, the only receivable form of the light (Knorr / Vital) | the `subject.*` record: the person as entered, before any reading |
| Adam Kadmon as the ten together (Mathers §55; Kircher's archetypal man) | the full ten-station schema: `tree.json` and the profile's namespaces, the form of the person before any value is in it |
| The lights through eyes, ears, nose and mouth; SY's seven gates | the instruments: each is a window by which the subject's light comes out in a form that can be held |
| The ten garments, the ten coloured glasses (Kircher pp. 292, 303-304) | the Universal Profile as vessels, one namespace per station, never merged |
| The Edomite kings, unbalanced force (Mathers §§41, 56) | single readings with no counterweight, and a soul-image driven by one module; the divergences the consistency check finds are where the vessels did not hold |
| Atziluth / the archetypal man | the inputs and the supernal readings given at birth: Jyotish, PAS |
| Briah / the celestial man | the measured instruments scored: QCAE, RAADS-R |
| Yetzirah / formation | composition at Tiferet (the Adam Coelestis), then image-making at Yesod: Anima / Animus, the personal genius, and the map layer |
| Assiah / the terrestrial man, Malkhut as the lower Adam and the ethereal vehicle | the rendered soul-image, the write-up, the insights |
| A cut branch denies influx to the next lower (Kircher p. 300) | a missing upstream module leaves its canal empty: the output shows the gap as lost clarity and is not filled from elsewhere |
| The repair, the canals reopened | retakes and completed instruments raise fidelity; clarity is the visible measure of how far the canals are open |
| The soul's habit follows the sefirah it passed through (Kircher p. 304) | the premise of the whole system: one person, read by the coloration each station gives the one light |

## 7. Confidence in the contested placements

| Question | Verdict | Confidence |
|---|---|---|
| SOI-R | Netzach | 0.75 |
| Anima / Animus | Yesod | 0.8 |
| Universal Profile | the vessels of every station (second choice Malkhut) | 0.7 |
| Chat and journal / blog intake | Hod | 0.8 |
| Cross-exam consistency check | Da'at, on canal 3 (Gimel) | 0.65 |
| Insights output | Malkhut | 0.65 |
| Symbol lexicon | the letters of the 22 canals (and the correspondences of all 32 paths) | 0.75 |
| Direct reads into Malkhut | not allowed; the descent goes through Tiferet and Yesod, or down the side canals to Netzach and Hod (Option A) | 0.85 |
