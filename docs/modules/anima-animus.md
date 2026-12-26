# Anima / Animus

**Sources of record:**

- Jung, C. G. *The Psychology of the Transference* (CW 16): the four stages of the anima.
- von Franz, M.-L. "The Process of Individuation", in Jung (ed.), *Man and His Symbols*
  (1964): the four stages of the anima and of the animus.
- Chow, P., & Jeffery, M. (2018). The Reliability and Validity of the Anima-Animus Continuum
  Scale. *Education*. https://eric.ed.gov/?id=EJ1171602
- Singer, J., & Loomis, M. *Singer-Loomis Type Deployment Inventory* (Moving Boundaries,
  1984–1997). Arnau, Rosen & Thompson (2000) on its reliability and validity.
- Beebe, J. The eight-function model, which places the anima/animus on the inferior function.

- Routing research: [../research/anima-animus-routing.md](../research/anima-animus-routing.md)
  (Jung CW 6, 9i, 9ii, 13; Emma Jung; Hillman; Young-Eisendrath; Colman; Walker; Hopcke;
  Kulkarni; McKenzie; Marsman; Gullì; Taxidis; Goss; Dietze, Schredl & Gisch 2024). Full texts
  read: Gullì 2014, McKenzie 2016, Taxidis 2024, Goss 2012 (commentary text).

In Jung's model the anima is the contrasexual figure in a man and the animus is the
contrasexual figure in a woman, and the figure exists to compensate the conscious attitude
(CW 9ii; CW 6, where the figure's sex follows the conscious attitude). Which figure a subject
is read on is decided by the routing below, from sex at birth, sex now, gender identity,
orientation, presentation and the presentation preferred in a partner. Both spreads are scored
for every subject.

## Inputs

| Input | Values |
|---|---|
| `sex_at_birth` | male, female, intersex, unknown |
| `sex_now` | male, female, intersex, unknown |
| `gender_identity` | man, woman, non-binary, unknown |
| `orientation` | heterosexual, homosexual, bisexual, asexual, other, unknown |
| `presentation` | How the subject presents now: 1 very masculine … 4 neither … 7 very feminine, or unknown |
| `partner_presentation` | Asked when `orientation` is homosexual or bisexual: the presentation the subject honestly prefers in a partner, on the same 1–7 scale (4 = no preference), or unknown |

## Routing

Each rule below gives a figure from one input. The module evaluates them in order and the
**operative figure** is the first one that gives an answer. The order runs from the most
specific evidence of the figure (what the subject seeks in a partner, and how the subject
carries gender now) to the least specific (sex at birth).

| Step | Rule | Gives | Basis |
|---|---|---|---|
| 1 | `partner_presentation` 1–3 → animus; 5–7 → anima; 4 or unknown → no answer | Eros by partner presentation | Walker's Double; Hopcke |
| 2 | `presentation` 1–3 → anima; 5–7 → animus; 4 or unknown → no answer | Compensatory by presentation | Jung CW 6, CW 9ii |
| 3 | `orientation` heterosexual or homosexual with `gender_identity` man or woman: desired partners are men → animus, women → anima; otherwise no answer | Eros by partner gender | Walker; Hopcke |
| 4 | `gender_identity` man → anima; woman → animus; otherwise no answer | Compensatory by identity | Young-Eisendrath; Colman |
| 5 | `sex_now` male → anima; female → animus; otherwise no answer | By present sex | — |
| 6 | `sex_at_birth` male → anima; female → animus; otherwise no answer | Classical | Jung; Emma Jung; von Franz; Goss; Gullì |
| 7 | No step answered | both | — |

Every step's answer is stored, not only the first. If any later step gives the other figure,
`divergent` is set and the figures that disagree are listed. Both stage spreads are scored for
every subject; the operative figure decides which spread is primary in the write-up.

| Case | Step that decides | Operative | Divergent from |
|---|---|---|---|
| Straight man, masculine | 2 | anima | — |
| Straight woman, feminine | 2 | animus | — |
| Straight man, feminine | 2 | animus | 3, 4, 6 (anima) |
| Gay man, masculine, prefers masculine partner | 1 | animus | 2, 4, 6 (anima) |
| Gay man, masculine, prefers feminine partner | 1 | anima | 3 (animus) |
| Gay man, feminine, prefers masculine partner | 1 | animus | 4, 6 (anima) |
| Lesbian, feminine, prefers masculine partner | 1 | animus | 3 (anima) |
| Lesbian, masculine, prefers feminine partner | 1 | anima | 4, 6 (animus) |
| Bisexual, no partner-presentation preference | 2 | by own presentation | — |
| Straight trans woman, feminine | 2 | animus | 5 if male, 6 (anima) |
| Lesbian trans woman, prefers feminine partner | 1 | anima | 2, 4 (animus) |
| Straight trans man, masculine | 2 | anima | 5 if female, 6 (animus) |
| Non-binary, presentation 4, no partner preference | 5 or 6 | by sex | — |
| Asexual | 2, else 4 | by presentation, else identity | — |
| All inputs unknown | 7 | both | — |

The full case table with sources, and the cases for each unknown input, are in the research
document.

## The module produces three reads

1. **Stage:** where the subject sits on the four-stage spread of each figure. The operative
   figure's spread is the primary one in the write-up.
2. **Polarity:** where they sit on the masculine ↔ feminine continuum.
3. **Jungian type:** their deployment of the eight type modes, which names the function that
   carries the anima/animus.

## 1. Stage spreads

### Anima

| Stage | Figure | Character |
|---|---|---|
| 1 | **Eve** | Purely instinctual and biological relatedness. |
| 2 | **Helen** (Faust's Helen, Helen of Troy) | The romantic and aesthetic level, still carrying sexual elements. |
| 3 | **Mary** (the Virgin Mary) | Love raised to spiritual devotion. |
| 4 | **Sophia** (Sapientia) | Wisdom that goes beyond even the most holy and pure. |

### Animus

The animus stages follow Emma Jung's sequence power, deed, word, meaning (*Animus and Anima*,
1957), which von Franz illustrates.

| Stage | Figure | Character | von Franz's examples |
|---|---|---|---|
| 1 | **Man of physical power** | The personification of mere physical power: the athletic champion or "muscle man". | Tarzan |
| 2 | **Man of action** (also the romantic man) | Initiative and the capacity for planned action. | Hemingway as the man of action; Shelley as the romantic man |
| 3 | **Man of the word** | The animus becomes the "word": the professor, the clergyman, the orator. | Lloyd George |
| 4 | **Man of meaning** | The incarnation of meaning. A mediator of spiritual experience through which life takes on new meaning. | Gandhi |

In both spreads the figure moves from the physical, through the active or romantic and the
spoken or devotional, to wisdom and meaning. The stage read is stored as a spread across all
four stages, so movement between stages is visible. Both spreads are stored for every
subject.

von Franz also describes a negative animus: brutality, recklessness, empty talk, and silent,
obstinate, evil ideas. The module records, for each figure, whether the positive or the
negative face is showing.

## 2. Polarity read

**Instrument:** the TMF, 6 items, 7-point, 1 very masculine … 7 very feminine (Kachel et al. 2016;
`docs/instruments/jungian.md`), self-rated, plus the drafted 6-item observer form. Not the AACS.
- The AACS (Chow & Jeffery 2018), 6 items on an 11-point scale (.964), is not adopted. Decisions
  council §3 (`docs/audit/decisions-council/`). The article is now in hand
  (`docs/research/aacs/paper.md`): it describes the six items (where the rater thinks P should be,
  where P would place themself, how P looks, feels, what P does, P's interests), the continuum's
  ends and centre and the loadings, but not the verbatim wordings or the numbers on the 11 points.
  `docs/instruments/jungian.md` 1.6 compares it with the TMF; whether to keep the TMF in the AACS
  slots with its CC BY attribution, add an AACS-form block, or both, is open (`TODO.md` §3).
- Normalised `(mean − 1) / 6`, feminine high (`polarity_range` [1, 7], `polarity_feminine_high`).
- The scale, its sign and the self-rating as the conscious position are settled (T30, by delegation under
  statement 21, 2026-12-20). The neutral band stays a working value, revisited after the owner's full test
  (statement 9). The AACS is not the polarity read: statements 11 to 13 adopted it as its own module.
- Neutral band (proposed): raw mean 3.5-4.5 (0.417-0.583 normalised), parameter
  `anima_animus.polarity.neutral_band_raw`; it affects the compliance read and the write-up only.

The polarity read is taken twice: once rated by the subject and once by an observer. The gap
between the two is worked out as its own value when the vessel is opened (since group 4, 2026-12-20). Routing uses the `presentation` input, not the
polarity read.

The TMF item stems are printed in the article; the observer form is drafted in the instruments document.

## 3. Jungian type read

**Instrument:** the Singer-Loomis Type Deployment Inventory (SL-TDI).

- It scores the eight type modes independently, with no forced choice between opposites:

| | Introverted | Extraverted |
|---|---|---|
| Sensation | IS | ES |
| Intuition | IN | EN |
| Thinking | IT | ET |
| Feeling | IF | EF |

- Each mode gets its own continuous score, so two modes that the MBTI treats as opposites can
  both be high.
- Arnau, Rosen & Thompson (2000) report strong support for the reliability and validity of
  its scores.

The type read gives the full ranking of the eight modes: the dominant, the auxiliary, and the
least-deployed. In Beebe's model the least-deployed (inferior) function is the one that
carries the anima/animus. Its mode names the carrier of the operative figure, and its score
shows how developed the carrier is.

The SL-TDI item set is not yet in hand.

## How the three reads combine

- **Stage** says how far the figure has developed.
- **Polarity** says how the subject balances the two poles, and the self-observer gap shows
  projection.
- **Type** says through which function the figure speaks.

The integration framework proposed under the name "Archetypal Integration & Individuation
Assessment" (projection → integration, read alongside attachment, emotional intelligence and
ego development) is used as the organizing frame for the stage read. No published instrument
was found under that name.

## Profile dimensions

- Inputs: `anima_animus.input.sex_at_birth`, `.sex_now`, `.gender_identity`, `.orientation`,
  `.presentation`, `.partner_presentation`
- `anima_animus.figure.step.1` … `.step.6` (anima, animus or null: each routing step's answer)
- `anima_animus.figure.operative` (anima, animus, both) and `anima_animus.figure.basis` (the
  step that decided)
- `anima_animus.figure.divergent` (true if any step gave the other figure) and
  `anima_animus.figure.divergent_steps`
- `anima_animus.anima.stage.1` … `.stage.4` and `anima_animus.anima.face` (positive or
  negative)
- `anima_animus.animus.stage.1` … `.stage.4` and `anima_animus.animus.face`
- `anima_animus.polarity.self`, `anima_animus.polarity.observer`, `anima_animus.polarity.gap`
- `anima_animus.type.IS`, `.ES`, `.IN`, `.EN`, `.IT`, `.ET`, `.IF`, `.EF`
- `anima_animus.type.dominant`, `.auxiliary`, `.inferior`
- Since 2026-12-12 (docs/VISION.md, fifteenth statement; before, the take's `extra`):
  `anima_animus.anima.stage_mean.1` … `.stage_mean.4` and `anima_animus.animus.stage_mean.1` …
  `.stage_mean.4` (the raw 1–5 mean of each stage's items), `anima_animus.anima.face_score` and
  `anima_animus.animus.face_score` (positive-face mean less negative-face mean, −4…4), and
  `anima_animus.polarity.observer_scores` (each observer's polarity). The integration value and its
  components, the routing summaries (eros, compensatory and classical figure, own gender, same-sex,
  plural) and the type ties are made from other values of the module and are not stored (nineteenth
  statement). Anima / Animus is no longer a Borderline feed (seventeenth statement).
- Since 2026-12-20 (group 4 of the essence change, docs/design/essence.md): a new take stores its answers, the
  four routing answers that are not worked out (`.sex_now`, `.orientation`, `.presentation`,
  `.partner_presentation`) and no reading. The 34 readings above (figure steps, figure, stages, faces, polarity,
  type scores and ranks) are worked out when the vessel is opened (`modules/anima_animus/readings.py`); the 13
  removed keys (`.input.sex_at_birth`, `.input.gender_identity`, the eight stage means, the two face scores and
  `.polarity.observer_scores`) are no longer stored, and an older take loses them when it is opened. The routing
  answers "About you" holds (sex at birth and gender identity) are pointers to it, as before. Nothing stored was
  rewritten.
- Since X21 (2026-12-20, second copies, part one): the four routing answers have one home, the answer rows (a pointer
  where "About you" gave the answer). A new take stores no value for them; the reading function makes them again from
  the rows (`ANSWER_KEYS` in `modules/anima_animus/readings.py`), so every reader finds them as before. A take stored
  before keeps its values and is read as before. So the sentence above holds for takes written from 2026-12-20 until
  X21: since X21 a new take stores no routing answer as a value.

## Symbols

The figures, stages and unions this module scores are held as entries in the
[Symbol Lexicon](symbols.md): `anima_figure`, `animus_figure`, `syzygy`, `coniunctio`, `rebis`,
`mixtum_compositum` and the stage sequences. Bindings from `anima_animus.*` dimensions to those
entries are listed by `python3 symbols.py bound anima_animus` (run from `modules/symbols/`).

## Decisions council rulings (proposed)

`docs/audit/decisions-council/resolution.md` §3 and §6; proposed until the owner ratifies them.

- **Polarity instrument:** the TMF 7-point (self) plus the drafted observer form, in place of
  the AACS 11-point; sign 1 very masculine … 7 very feminine, normalised `(mean − 1) / 6`,
  feminine high (section 2).
- **Neutral band:** raw mean 3.5-4.5 (0.417-0.583 normalised), parameter
  `anima_animus.polarity.neutral_band_raw`. Polarity does not route, so the band affects only the
  compliance read and the write-up, not the operative figure.
- **Routing C1, C2:** settled by the owner's ordered-fallback ruling of 2026-12-10; ratified with
  no change.
- **Conscious gender position:** self-rated; the observer read and the self-observer gap are kept.
- **Axes:** the three reads of this document (stage, polarity, type). OBJECTIVE's "carrier" is the
  type read's inferior mode; "integration" is the AIIA frame that organises the stage read, not a
  separate scored axis.

Added on 2026-12-20 (group 7 of the essence change, docs/design/essence.md; resolutions X4 and T1 of docs/OPEN-ITEMS.md, decided by delegation): Anima / Animus works out the three polar lines made of its answers, `anima_animus.polar.mf`, `anima_animus.polar.draw` and `anima_animus.polar.face` (X4; MF is made of the TMF and own-presentation answers and of the AACS answers, so the essence of an Anima / Animus take also holds the latest AACS take's answers: `SIBLING_ANSWERS` in modules/anima_animus/readings.py), and its share of six lines that draw on several spheres: `anima_animus.polar_share.<LINE>` for the lines OPEN, READ, FITS, MIND, HEART and CHANGE (T1, from the type-mode answers). They are made inside Yesod and leave by Tav. Nothing of this is stored by any take: it is worked out when the vessel is opened, by `modules/polar/home.py` (a library over `modules/polar/score.py`), held `passage` in the registry, and leaves by Tav with its other readings. A person's screen shows none of it. A take with no answers of the sphere has none, and an old take (stored before its answers) none. See docs/modules/polar.md and docs/design/polar-axes.md section (g).
