# Architecture council: Lurianic Kabbalah scholar

Position on the two questions put to the council on 2026-12-10. The other positions are
[`data-systems-architect.md`](data-systems-architect.md) and [`nlp-engineer.md`](nlp-engineer.md).
The reconciled ruling is [`resolution.md`](resolution.md).

Sources are read through the Sefaria API (`/api/v3/texts/<Ref>`). **Re-read here** means read in
this session; **confirmed** means confirmed by the 2026-12-10 council resolution
(`docs/audit/council/resolution.md` §1) and not re-read; **not re-read** means as cited earlier,
not checked now.

| Citation | Status |
|---|---|
| Etz Chaim 1:2 (Heichal Adam Kadmon, Gate 1, Branch 2), seg. 5: illumination "through that line alone"; the line "passes and descends and extends from circle to circle until the end of all of them, and through this line extends the light and the influence needed for each and every one of them" | re-read (English, Sefaria) |
| Pardes Rimonim 7:1: every sefirah that receives from its fellow must raise an arousal to the upper one (כל ספירה המקבלת מחברתה … צריך שיעלה התעוררות ממנה אל העליונה); "specific faces against specific faces" (פנים מיוחדים כנגד פנים מיוחדים); "as the faces multiply, the channels multiply" (וכאשר יתרבו הפנים נגד הפנים יתרבו הצנורות) | re-read (Hebrew, Sefaria) |
| Pardes Rimonim 7:3: the channels from Netzach and Hod to Malkhut "do not stand at all, for it is clear that Malkhut receives shefa only through Yesod" (כי ברור הוא שהמלכות לא תקבל שפע כ"א ע"י היסוד) | re-read (Hebrew, Sefaria) |
| Pardes 8:23 (Yesod the *shoshvin*; Malkhut's three aspects); Pardes 8:26 ("Yesod receives them all and bestows into Malkhut"); EC 4:3 (the vessel gives division, boundary and measure; the vessels are made with *or chozer*); EC 8:4 (one light stays in Yesod's vessel to give life to Malkhut); EC 9:1 (Da'at the first king; *mayin nukvin* rise through it); Sha'arei Orah 2:66; 5:2; Tikkunei Zohar 17a ("Malkhut peh"); Kircher, *Oed. Aeg.* II.i p. 300 | confirmed |
| Sha'arei Orah, Gates 3-4 (Hod and Netzach, *hoda'ah*) | not re-read |

---

## Question 1: the relay and the gather

### 1.1 Why the relay is its own step

The 2026-12-10 ruling gave Tiferet two occupants: the Borderline composite and the relay. The
relay must stay a distinct step even if, as software, it only forwards and labels.

- Gikatilla (Sha'arei Orah 5:2, confirmed): YHVH, Tiferet, is the pillar that "unifies from
  below and bestows from above". The middle line has one place where the upper six are held
  together before they pass down. Kircher (p. 300, confirmed) says the same in his idiom: "into
  Tiferet alone … then by the mediation of Yesod".
- Holding together is not merging. EC 9:8 (confirmed): the kings died because "they were not
  clothed one within another … but each was divided by itself". The opposite error, a merged
  average, loses the faces. So the relay holds each namespace intact beside `borderline.*`,
  as ruled.

A relay folded invisibly into the gather would erase Resh from the record. The route on every
key (`17 9 10`, Lamed Resh Tav) is how the image names its source, which is Malkhut's aspect
toward all six (Pardes 8:23). Keep the step and record the letter.

### 1.2 What the gather must do, and why

| Gather duty | Source |
|---|---|
| Be the only inlet to Malkhut | Pardes 7:3 (re-read), 8:26 |
| Apply the as-of date | EC 1:2 seg. 5: the line spreads slowly and gives "according to their need only". A snapshot is a measure of the line at one moment. |
| Apply the gates once | EC 8:2 (confirmed): the masach and parsa limit the light so the level below can receive it. Da'at sets the screen; the gather is where it takes effect for Malkhut. |
| Record each key's route | Pardes 8:23: Malkhut faces Yesod, Tiferet and the four side sefirot; she knows whence each light came. |
| Carry the measure of each vessel with its light | EC 4:3: "the vessel gives division, boundary and measure to the lights". A value without its scale (sum or average, polarity range) has lost its vessel. The measure therefore travels *with* the value, not as provenance. |
| Refuse Malkhut's own record as a source | EC 8:4: Malkhut "has nothing of her own". What she writes (insights, scenes) returns only as *or chozer*, through the subject. |

### 1.3 Text evidence and Da'at

The intake analysis is Hod's work (unanimous in the earlier council). Its findings bear on
other stations' measures. They may reach them in two ways only:

1. **Rising as *mayin nukvin* to Da'at** (EC 9:1). Da'at weighs agreement between what the
   subject wrote or said and what the instruments measured. Text evidence there changes
   *fidelity and consistency*, the measure of the vessels (EC 4:3, *or chozer* makes the
   vessels). It never changes an instrument's value.
2. **As a declared feed on a channel that joins Hod to the station**, where that station
   defines how it uses it: Ayin (Hod-Tiferet) into the Borderline composite; Peh (Gevurah-Hod)
   for language; Mem (Netzach-Hod) for behaviour; Qof (Hod-Yesod) for partner speech. Pardes 7:1
   (re-read) requires the arousal from below for any channel to flow: here the arousal is the
   subject's own writing.

Text evidence descends to Malkhut like every other Hod value: Qof, then Tav.

---

## Question 1b: inputs below Keter

**Recommendation: record them on Bet.**

On the Ari tree, Keter has three channels: to Chokhmah, to Binah and to Tiferet (Pardes 7:1,
editor's figure, confirmed). QCAE (Chesed), RAADS-R (Gevurah), SOI-R (Netzach), intake (Hod) and
Anima / Animus (Yesod) have no channel from Keter.

Etz Chaim 1:2 seg. 5 (re-read) settles how the subject's light reaches them. The line "passes
and descends and extends from circle to circle until the end of all of them, and through this
line extends the light … needed for each and every one of them." It does not jump to a lower
circle. The middle descent from Keter is Bet (Keter-Tiferet); from Tiferet the light reaches
Chesed by Lamed, Gevurah by Nun, Netzach by Samekh, Hod by Ayin and Yesod by Resh. So:

| Input | Route |
|---|---|
| QCAE answers | Bet 4, Lamed 17 |
| RAADS-R answers | Bet 4, Nun 18 |
| SOI-R answers | Bet 4, Samekh 19 |
| chat and journal exports | Bet 4, Ayin 20 |
| Anima / Animus routing fields and items | Bet 4, Resh 9 |

This does **not** mean the answers pass through the Borderline composite. Tiferet holds two
things; the line passing through Tiferet's circle is not the composite reading the answers. The
architect's demand that the label not become a hop is right and costs the reading nothing.

The alternative, the side pillars (He then Gimel to Chesed; Vav then Dalet to Gevurah), would
carry the answers through Jyotish and PAS. That is worse: those stations are occupied by
computations that do not see the answers. I reject it.

## Question 1c: the twelve empty channels

A channel flows when "specific faces turn toward specific faces" (Pardes 7:1, re-read); "as the
faces multiply, the channels multiply". A channel without a relation is not a fault in the tree:
the Ari tree has 22 lines whether the system uses them or not. Filling a channel with an invented
dependency would be a face turned toward nothing.

So I accept a proposed feed only where one station actually turns toward the other in the
system's work:

- **Adopt:** Peh, Ayin, Qof and Mem, once the intake analysis exists (each is Hod turning toward
  a station with evidence of that station's own construct).
- **Reject:** Shin, Gimel and Zayin as "timing tags". A date is not a light passed from Chokhmah;
  it is the moment of the measurement, which every vessel already records.
- **Defer:** Dalet, Kaf, Tet, the screeners on Bet, and the eros routing on Tzadi, until a module
  defines what it does with the value.

---

## Question 2: on the intake consumer

Two points only; the engineering is the NLP engineer's.

1. **Hod is acknowledgement and articulation.** The analyser should count and describe what the
   text says, with its evidence lines, and leave scoring of constructs to the stations that own
   them. Its outputs are evidence keys, not substitute scores.
2. **The subject's words and another's words are different lights.** Quoted material (`> `
   lines, reblogs) and the other speakers' messages are not the subject's articulation. The
   intake already separates them (per-speaker logs, `journal.quoted_words`); the analyser must
   keep them apart in every key.
