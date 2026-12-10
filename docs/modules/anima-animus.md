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
is read on is decided by the routing below, from sex at birth, gender identity, partner
preference and gender-role compliance. Both spreads are scored for every subject.

## Inputs

| Input | Values |
|---|---|
| `sex_at_birth` | male, female, intersex, unknown |
| `gender_identity` | man, woman, non-binary, unknown |
| Partner preference | attraction to men (0–1), attraction to women (0–1), or unknown. Sexual attraction; romantic attraction is used when sexual attraction is absent (asexual subjects). |
| Gender-role compliance | Derived from the polarity self-read (section 2): the signed position of the self-rated polarity toward the pole of the gender identity. Positive = conforming, negative = non-conforming. |

## Routing

The module computes three figure determinations, stores each, and derives the operative figure.

| Determination | Rule |
|---|---|
| **Classical** | Opposite of `sex_at_birth`: male → anima, female → animus, intersex or unknown → undetermined. (Jung; Emma Jung; von Franz; Goss; Gullì.) |
| **Compensatory** | Opposite of the conscious gender position: masculine → anima, feminine → animus, no single position → both. (Jung CW 6 and CW 9ii; Young-Eisendrath; Colman.) |
| **Eros** | Gender of the desired partner: men → animus, women → anima, both → both (weighted by the two attraction values), none → none. (Walker's Double; Hopcke.) |

**Conscious gender position.** If the self-rated polarity lies outside the neutral band, the
position is the side it lies on. If it lies inside the band or is missing, the position is the
gender identity (man → masculine, woman → feminine; non-binary → no single position). If both
polarity and gender identity are missing, `sex_at_birth` is used and the basis is recorded as
`sex_at_birth`. The band width is set when the AACS items and norms are in hand.

**Operative figure.**
1. Compensatory and eros figures agree → that figure.
2. Compensatory figure is "both" or undetermined → the eros figure if there is one, otherwise
   both.
3. Compensatory and eros figures diverge → the compensatory figure, with the eros figure stored
   and `divergent` set. *(Proposed, pending owner ratification: the eros-first school, Walker
   and Hopcke, makes the eros figure operative here; the plural school gives both equal
   standing.)*

The compensatory figure follows the conscious attitude when compliance crosses the neutral
band, so a non-conforming subject's compensatory figure flips. *(Proposed, pending owner
ratification: the identity-anchored school, Young-Eisendrath and Colman, keeps it opposite to
gender identity and lets compliance change only degree; Goss and the Ulanovs, quoted in
Taxidis, likewise read a male subject's conscious femininity as anima.)*

| Case | Classical | Compensatory | Eros | Operative |
|---|---|---|---|---|
| Cis straight man | anima | anima | anima | anima |
| Cis straight woman | animus | animus | animus | animus |
| Gay man, conforming | anima | anima | animus | anima (divergent) |
| Gay man, non-conforming | anima | animus | animus | animus |
| Lesbian, conforming | animus | animus | anima | animus (divergent) |
| Lesbian, non-conforming | animus | anima | anima | anima |
| Bisexual man / woman, conforming | anima / animus | anima / animus | both | anima / animus |
| Straight trans woman | anima | animus | animus | animus |
| Lesbian trans woman | anima | animus | anima | animus (divergent) |
| Straight trans man | animus | anima | anima | anima |
| Gay trans man | animus | anima | animus | anima (divergent) |
| Non-binary, polarity in band | by sex at birth | both | by preference | eros figure, or both |
| Non-binary, polarity outside band | by sex at birth | opposite of polarity side | by preference | compensatory |
| Intersex | undetermined | by identity / attitude | by preference | compensatory |
| Asexual and aromantic | by sex at birth | by identity / attitude | none | compensatory |
| Partner preference unknown | — | — | unknown | compensatory |
| All inputs unknown | undetermined | undetermined | unknown | both |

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

**Instrument:** the Anima-Animus Continuum Scale (Chow & Jeffery, 2018).

- 6 items on an 11-point scale.
- Unidimensional: one factor accounts for 86% of the variance.
- Internal consistency: .964.
- In the validation study, 245 participants rated someone they were close to. It is an
  observer rating of where a person sits between the masculine and feminine poles.

The polarity read is taken twice: once rated by the subject and once by an observer. The gap
between the two is stored as its own value. The self-rated polarity, read against the gender
identity, gives gender-role compliance and the conscious gender position used by the routing.

The six item wordings are in the published paper and are not yet in hand.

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

The SL-TDI item set is proprietary to its publisher and is not yet in hand.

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

- Inputs: `anima_animus.input.sex_at_birth`, `.gender_identity`, `.attraction.men`,
  `.attraction.women`
- `anima_animus.compliance` (signed gender-role compliance; null if polarity or gender identity
  is missing)
- `anima_animus.figure.classical` (anima, animus, undetermined)
- `anima_animus.figure.compensatory` (anima, animus, both, undetermined) and
  `anima_animus.figure.compensatory_basis` (polarity, gender_identity, sex_at_birth)
- `anima_animus.figure.eros` (anima, animus, both, none, unknown)
- `anima_animus.figure.operative` (anima, animus, both)
- `anima_animus.figure.divergent` (compensatory ≠ eros; null if either is undetermined or
  unknown)
- `anima_animus.anima.stage.1` … `.stage.4` and `anima_animus.anima.face` (positive or
  negative)
- `anima_animus.animus.stage.1` … `.stage.4` and `anima_animus.animus.face`
- `anima_animus.polarity.self`, `anima_animus.polarity.observer`, `anima_animus.polarity.gap`
- `anima_animus.type.IS`, `.ES`, `.IN`, `.EN`, `.IT`, `.ET`, `.IF`, `.EF`
- `anima_animus.type.dominant`, `.auxiliary`, `.inferior`
