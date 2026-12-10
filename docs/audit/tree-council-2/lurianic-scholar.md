# Position of the classical Lurianic scholar

Council of 2026-12-10 on the three Tree of Life decisions the owner delegated
([`resolution.md`](resolution.md)). Sources marked **read** were read in this session on Sefaria
(`/api/v3/texts/<Ref>`). Anything else is marked `recall`.

## 1. The Ari station table: ratify

The table in [`../council/resolution.md`](../council/resolution.md) §2.1 stands as written. I
checked it against the texts that decide the contested places.

- **Yesod: Anima / Animus and the gather.** Pardes 8:23 (**read**): Yesod is the *shoshvin* that
  binds groom and bride, "and not only the *shoshvin* but truly the *ammah*". The station that
  scores the inner partner image and the station that unites every line before Malkhut are one
  station.
- **Malkhut: the outputs.** Pardes 7:3 (confirmed by the first council): Malkhut receives only
  through Yesod. The outputs have no inlet of their own.
- **Netzach: SOI-R.** Netzach is the right thigh (Pardes 8:23, **read**: "the thighs, which are
  Netzach and Hod"). SOI-R measures appetite and behaviour apart from union; union is Yesod's.
  Moving SOI-R to Yesod would put the measure of desire where desire is joined, which is the
  composite's job, not the scale's.
- **Da'at: consistency and fidelity, uncounted.** Da'at is the first king and the screen (EC 9:1,
  8:2, confirmed by the first council). It stays uncounted, which keeps "ten and not eleven".

No amendment.

## 2. The path letters: keep the derived letters

I looked for a traditional letter-on-line list for the Ari tree in what I could read.

| Text | What it says about letters on the channels | Access |
|---|---|---|
| Pardes Rimonim 7:1-7:5 (the gate of channels) | Names the channels and what flows on each. No letter is assigned to any single channel. | **read** (Hebrew; searched every occurrence of אות) |
| Pardes 7:2 seg. 7 | The Chokhmah-Binah channel is the one "through which the 32 paths are drawn from Chokhmah to Binah, and they are the 22 letters and the 10 sayings hidden in Chokhmah, and Binah brings them from potential to actuality". | **read** |
| Pardes 7:4 | Discusses the letters Ayin and Tzadi as figures of Yesod's two channels (quoting an anonymous commentary on the letters). This concerns letter shapes, not a letter per line. | **read** |
| Etz Chaim 1:2 | Circles and line, ten in every world. No letters on lines. | **read** (Hebrew and English) |
| Kaplan, *Sefer Yetzirah* (1990), the Ari diagram | Not on Sefaria; not read. | unavailable |

For Cordovero, then, the 22 letters are not spread one per channel. They pass together through
one channel, Chokhmah to Binah, and Binah gives them form. Nothing I read in Cordovero or in Etz
Chaim gives a letter for each of the 22 lines. I cannot supply a traditional source.

The derived letters are the honest choice. They follow the classes of Sefer Yetzirah, and the
three results the first council noted (Tav on Yesod-Malkhut, Alef between Chesed and Gevurah, Bet
on the line where Da'at sits) agree with the tradition without having been built in. Keep them,
and keep `letter_derived: true`.

## 3. The four worlds: ratify, with one amendment

**The reading holds.** Etz Chaim 1:2 seg. 5 (**read**, English): "every world has in it ten
specific sefirot, and every specific sefirah in every world is comprised of a hundred". A world is
therefore not a group of sefirot. It is a whole tree at one level of the descent. Reading the
pipeline stages as worlds, each holding all ten stations, is the Ari's reading.

**What each world is.**

| World | Lurianic sense | In MatrixConformity |
|---|---|---|
| Atzilut | emanation: the light and its vessels still one, nothing yet separate | the `subject.*` record as given: birth data, Wechsler scores, answer sheets, exports. Nothing is scored yet. |
| Beriah | creation: the first separate existence, the throne | scoring: each station fills its own vessel (namespace) alone |
| Yetzirah | formation: Ze'ir Anpin, the six joined, the letters | composition: Da'at's screen, the symbol bindings (the letters), the Tiferet relay, the Yesod gather |
| Assiah | action: the world that is seen | the resolver maps, the render, the write-up, the insights |

**Amendment.** The YHVH scheme (the per-station `world` field: Chokhmah Atzilut, Binah Beriah,
the six Yetzirah, Malkhut Assiah) is not wrong. In the Ari's system the four worlds as a whole
also stand toward the four letters of the Name (`recall`: Etz Chaim, the gate of the worlds,
not read in this session). Keep that field as a correspondence of the station, and make the
stage reading the meaning of "world" in the pipeline. The two do not compete: one says where a
station's sefirah rules in the whole; the other says at which level of the descent a computation
runs.

## 4. Netzach and Hod in the face and feet zones (the owner's decision)

Pardes 8:23 (**read**) gives Malkhut three aspects in the union, the third "toward the arms,
which are Gedulah and Gevurah, and toward the thighs, which are Netzach and Hod". Netzach and Hod
as the legs is the plain basis for their share in the feet. The basis holds for the shares as
fidelity weights delivered through the gather. Nothing in it requires moving them to Yesod.
