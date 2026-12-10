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

In Jung's model the anima is the contrasexual figure in a man and the animus is the
contrasexual figure in a woman. A male subject is read on the anima spread and a female
subject on the animus spread.

## The module produces three reads

1. **Stage:** where the subject sits on the four-stage spread for their figure.
2. **Polarity:** where they sit on the masculine ↔ feminine continuum.
3. **Jungian type:** their deployment of the eight type modes, which names the function that
   carries the anima/animus.

## 1. Stage spreads

### Anima (male subjects)

| Stage | Figure | Character |
|---|---|---|
| 1 | **Eve** | Purely instinctual and biological relatedness. |
| 2 | **Helen** (Faust's Helen, Helen of Troy) | The romantic and aesthetic level, still carrying sexual elements. |
| 3 | **Mary** (the Virgin Mary) | Love raised to spiritual devotion. |
| 4 | **Sophia** (Sapientia) | Wisdom that goes beyond even the most holy and pure. |

### Animus (female subjects)

| Stage | Figure | Character | von Franz's examples |
|---|---|---|---|
| 1 | **Man of physical power** | The personification of mere physical power: the athletic champion or "muscle man". | Tarzan |
| 2 | **Man of action** (also the romantic man) | Initiative and the capacity for planned action. | Hemingway as the man of action; Shelley as the romantic man |
| 3 | **Man of the word** | The animus becomes the "word": the professor, the clergyman, the orator. | Lloyd George |
| 4 | **Man of meaning** | The incarnation of meaning. A mediator of spiritual experience through which life takes on new meaning. | Gandhi |

In both spreads the figure moves from the physical, through the active or romantic and the
spoken or devotional, to wisdom and meaning. The stage read is stored as a spread across all
four stages, so movement between stages is visible.

von Franz also describes a negative animus: brutality, recklessness, empty talk, and silent,
obstinate, evil ideas. The module records whether the positive or the negative face of the
figure is showing.

## 2. Polarity read

**Instrument:** the Anima-Animus Continuum Scale (Chow & Jeffery, 2018).

- 6 items on an 11-point scale.
- Unidimensional: one factor accounts for 86% of the variance.
- Internal consistency: .964.
- In the validation study, 245 participants rated someone they were close to. It is an
  observer rating of where a person sits between the masculine and feminine poles.

The polarity read is taken twice: once rated by the subject and once by an observer. The gap
between the two is stored as its own value.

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
carries the anima/animus. Its mode names the carrier, and its score shows how developed the
carrier is.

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

- `anima_animus.figure` (anima or animus)
- `anima_animus.stage.1` … `anima_animus.stage.4` (the spread)
- `anima_animus.polarity.self`, `anima_animus.polarity.observer`, `anima_animus.polarity.gap`
- `anima_animus.type.IS`, `.ES`, `.IN`, `.EN`, `.IT`, `.ET`, `.IF`, `.EF`
- `anima_animus.type.dominant`, `.auxiliary`, `.inferior`
