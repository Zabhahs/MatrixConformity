# Babylonian council: reconciliation record

Date 2026-12-10. The owner delegated these choices to the council ("I don't want to review those
values … dedicate councilors to decide"), so the rulings below are **ruled**, not proposed. The
machine-readable form is `docs/audit/babylonian-council/rulings.json`.

The yardstick, from the owner's launch instruction: a real, tradition-grounded Babylonian reading,
modelled on the Chaldeans' warning to Alexander (Diodorus 17.112; Arrian 7.16–18; Plutarch,
*Alexander* 73–75), with Calanus beside it, and "correct modification to the armillary display";
and ruling D7: the reading complements Jyotish, higher fidelity leads.

Councilors (each wrote independently, without reading the others):

- Assyriology (A): `docs/audit/babylonian-council/assyriology.md`
- measurement (M): `docs/audit/babylonian-council/measurement.md`
- visual and systems design (D): `docs/audit/babylonian-council/design.md`

## 1. How the positions were reconciled

The decisions council's method (`docs/audit/decisions-council/resolution.md` §1):

1. A unanimous vote stands.
2. Two of three: the majority stands; the dissent is recorded with its reason.
3. A councilor who defers is not counted; the others decide. A point only one councilor raised,
   inside their remit and unopposed, stands.
4. Numbers: the median of the councilors' values.
5. Owner decisions in force are not reopened (D7 and the others in `implementation_plan.md` §3).

One addition was needed: with a deferral, two counted votes can split. The split goes to the
councilor whose remit the point is (sources to A, measurement to M, rendering to D); a
councilor's own stated fallback is honoured.

## 2. Rulings

| # | Item | A / M / D | Ruling | Confidence |
|---|---|---|---|---|
| 1 | Sign colours | two tones / hue wheel / land groups | **Land groups** (below) | medium |
| 2a | HiredMan ram, Furrow crow, Scales scorpion, Pabilsag horse, Tails fish | keep / defer / keep | Keep | medium |
| 2b | Twins | crow (low; "rather keep the lion" if creatures must differ) / defer / lion | **Lion** (kept) | medium |
| 2c | GreatOne | fish / defer / dog | **Fish** (a source point: A's remit) | medium |
| 2d | A familiar when Babylonian leads and there is no Anima/Animus data | — / — / yes | **Yes** (below) | medium |
| 2e | Fantastic forms per sign (two-headed lion, scorpion-man …) | — / — / yes (low) | Not ruled; open | — |
| 3 | Date-only frame | Babylon at sunset / keep / keep | **Keep** (ecliptic pole up, Sun at the east point, no horizon) | medium |
| 3a | Date-frame view | — / — / pitch 0.45, Moon 0.45 when its sign is uncertain, HUD wording | Adopted | medium |
| 3b | Date-only precision | ("44 %" wrong) / ranges, omens over the window, hover ranges, dimming / — | Adopted | high |
| 4 | Confidence date / date + place / full | 0.40, 0.45, 0.55 / 0.52, 0.53, 0.55 / 0.35, 0.45, 0.55 | **0.40 / 0.45 / 0.55** (medians) | medium |
| 4a | Fallback `reliability.babylonian` | — / = date value / — | **0.40** (= date) | medium |

### 2.1 Sign colours (item 1)

A and D both vote to drop the twelve-hue wheel (A: it reads as a tradition's scheme where none
exists; D: neighbouring signs are nearly indistinguishable for protan and deutan viewers and some
hues reach 2.4:1 contrast). A finds no cuneiform colour for the signs and leaves the exact colours to
design; D's land grouping is the Enūma Anu Enlil month-to-land scheme the engine already uses
(`modules/babylonian/data/lands.json`), carried to the signs in groups of three:

| Land | Signs | Skybox | Armillary label |
|---|---|---|---|
| Akkad | HiredMan, Lion, Pabilsag | `#d9a441` | `#e2bb70` |
| Elam | Stars, Furrow, GoatFish | `#6a90d4` | `#8facdf` |
| Amurru | Twins, Scales, GreatOne | `#e3d6b8` | `#eae0ca` |
| Subartu | Crab, Scorpion, Tails | `#b9714f` | `#ca947b` |

Skybox and armillary read one table. Dissent (M, low): the even wheel's smallest difference
(ΔE 14.2) tells all twelve apart; D measures the land palette's neighbours at ΔE ≥ 13.9 under every
simulated colour deficiency, so signs next to each other stay distinct, and the signs are labelled.
D's further point, adopted: the Sun's and Moon's signs are marked by using `sign_opacity` directly as
the band's fill weight.

### 2.2 Familiar creatures (item 2)

M defers. Twins: A's vote is low and A's own fallback is the lion, so the lion stays. GreatOne:
the dog rested on reading GU.LA as Gula; MUL.APIN I ii 20 reads it "Giant, Ea", Gula's own
constellation is the She-goat (A, `assyriology.md`), so the creature becomes the fish of Ea's
streams. The fish then stands for two signs (GreatOne, Tails), as the scorpion does (Scales,
Scorpion) and the lion (Twins, Lion); D's fantastic forms, which would tell such pairs apart, are
left open (2e).

**2d, the second level.** With no Anima/Animus data a Babylonian-led subject gets no familiar
(`sample_babylonian_only`, `sample_babylonian_place`), where a Jyotish-led one does. Ruling: the
creature of the Moon's sign (else the Sun's; the first when the sign is uncertain), unsexed, stage 1,
visibility `0.25 · local('babylonian')`. No period lord: the horoscopes have no dasha.

### 2.3 Date-only frame (item 3)

M and D keep the frame: it claims nothing the date does not support (no horizon, no day or night, the
east point declared a frame reference, not an ascendant). Dissent (A): the Greek dawn convention is
where Babylonian and Greek horoscopy part; A would draw Babylon's horizon with the Sun setting.
D tested the Sun at the west point and it breaks the skybox; the frame stays, still marked
`conventional`.

Adopted with it (D): default pitch 0.45 rad in the date frame (0.22 before); the Moon's disc at
0.45 opacity when its sign is uncertain; HUD wording "the zodiac laid flat (ecliptic pole up)".

Adopted (M, and A's same finding): the date-only window is 50 hours, so the Moon spans two signs on
about 92 % of dates, not 44 % (44 % holds with a zone or place); the texts are corrected. The
Babylonian day (and, near a month boundary, the month) is shown as the window's range, like the
signs; the day-1 and Moon-latitude omens are checked over the whole window, as the sign omens
already are; the armillary hover at the date and date + place levels gives each body's range over
the window (or whole degrees), not arcminutes; the skybox's below-horizon dimming at date + place is
1.0, since that sky does not turn.

### 2.4 Confidence (item 4)

Medians: date 0.40, date + place 0.45, full 0.55. M shows the values barely move fidelity
(coverage does the work; ΔF = coverage · 0.4 · ΔQ) and that only the full value meets Jyotish: the
Babylonian reading leads when the birth-time uncertainty exceeds `200 · (1 − Q_full)` minutes,
90 minutes at 0.55. The fallback `reliability.babylonian` follows the date value, 0.40.

## 3. Not ruled, recorded

- Fantastic forms per sign (2e), and the swallow-fish for Tails (A), wait for creature geometry.
- M's observations: coverage counts date, place and time as equal thirds, though the lower levels
  hold 77 % and 79 % of the full reading's content; date + zone + time without a place is labelled
  the date level; the Babylonian retake count is fixed at 1; the server names Jyotish as the leading
  chart when both run, while the scene follows fidelity.
- A: the sign-by-sign stone and wood lists (Heeßel 2005; the tabular part of VAT 7847 + AO 6448),
  the one possible cuneiform route to sign colours, could not be read from this session.
- Visibility beyond ±60° latitude is computed at Babylon (`swe_heliacal_ut`'s range); not put to
  the council.
