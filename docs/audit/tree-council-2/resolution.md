# Resolution of the second Tree of Life council

## For the owner

- **1. Station table: ratified as is.** All three members agreed, and none proposed a change.
- **2. Path letters: kept as derived, and the `letter_derived` flag stays.** No readable source gives a letter
  for each Ari line. Cordovero (Pardes 7:2, read) sends all 22 letters through the single
  Chokhmah-Binah channel, and Etz Chaim 1:2 and the Gra on SY 1:1 (read) give none per line.
  Kaplan's Ari diagram could not be read. Routes are stored by path number, so a later source
  would only change the labels.
- **3. Four worlds: ratified, with one amendment.** Each world is a pipeline stage holding all ten
  stations (EC 1:2 seg. 5, read): Atzilut is the input, Beriah the scoring, Yetzirah the composition
  (Da'at, letters, relay, gather), and Assiah the output. The per-station `world` field (YHVH) stays as a
  correspondence only. The stages are in `tree.json` `ruling.worlds`, and `audit.py` checks them.
- **Your decision, recorded:** the Netzach and Hod shares stay in `face` and `feet`, on the basis of
  Pardes 8:23 ("the thighs, which are Netzach and Hod", read). They do not move to Yesod.
- Still open: decisions 4-9 of [`../tree-decisions-explained.md`](../tree-decisions-explained.md).

---

## How the council ran

The owner delegated three decisions to an Opus council. This session had no agent tool, so the
chair wrote the three positions one after another, each from its own discipline and reading,
before reconciling them here. Treat them as three briefs by one hand, not three independent votes.

| Member | Position |
|---|---|
| Classical Lurianic scholar (Etz Chaim, Pardes Rimonim) | [`lurianic-scholar.md`](lurianic-scholar.md) |
| Sefer Yetzirah textual scholar (Short, Long, Saadia, Gra) | [`sefer-yetzirah-scholar.md`](sefer-yetzirah-scholar.md) |
| Systems designer | [`systems-designer.md`](systems-designer.md) |

Sources: [`../tree-decisions-explained.md`](../tree-decisions-explained.md),
[`../council/resolution.md`](../council/resolution.md),
[`../architecture-council/resolution.md`](../architecture-council/resolution.md).

## What was read in this session (Sefaria API)

| Text | Used for | Result |
|---|---|---|
| Pardes Rimonim 7:1-7:5 (Hebrew) | letters on channels | No letter is given for any single channel. 7:2 seg. 7: the 32 paths, "the 22 letters and the 10 sayings", are drawn through the one Chokhmah-Binah channel. 7:4 discusses the shapes of Ayin and Tzadi for Yesod's two channels. |
| Pardes 8:23 (Hebrew) | stations; face / feet | Yesod is the *shoshvin* and the *ammah*. Malkhut's third aspect is "toward the arms, Gedulah and Gevurah, and toward the thighs, Netzach and Hod". |
| Etz Chaim 1:2 (Hebrew, English) | worlds | seg. 5: "every world has in it ten specific sefirot". No letters on lines. |
| HaGra on SY 1:1, comments 20-21 | letters | "22 channels between them"; the 32 paths "are explained name by name by the Ra'avad". No letter per line. |
| SY 3:1, 3:3, 6:1 (Warsaw) | the mothers | confirms the rule: fire above, water below, air deciding |
| SY 5:1 (Warsaw); Gra 5:2 | the simples | The two recensions order the 12 diagonal borders of space differently, but list the letters in the same order. |
| Kaplan, *Sefer Yetzirah*, the Ari diagram | letters | **not available, not read** |

## Rulings

### 1. The Ari station table: ratified

All three members ratify it unchanged ([`../council/resolution.md`](../council/resolution.md)
§2.1). Pardes 8:23 (read) confirms the Yesod placement. The count stays ten (SY 1:4), with Da'at
uncounted. The design is already encoded in `ruling.namespace_stations`, `ruling.routes` and
`ruling.design_edges`, and it is checked by `audit.py`.

*Amended 2026-12-13 by tree-council-4 (TC4-11, C4-7), decided by delegation (statement 21): "Hod intake + journal" becomes "Hod the Babylonian reading, intake + journal". "Yesod Anima / Animus + gather" becomes "Yesod Anima / Animus, AACS + gather" (TC4-5). "Chokhmah Jyotish" stands, and is now exact.*

### 2. The path letters: kept as derived

No traditional per-line source could be read (table above). The derivation uses the classes of
Sefer Yetzirah and the letter order, which is the same in every recension read. Three of its
results agree with the tradition without having been built in: Tav on Yesod-Malkhut, Alef between
Chesed and Gevurah, and Bet on Da'at's line. The letters are ratified as the project's assignment,
and every path keeps `letter_derived: true` and its rule. If a source such as Kaplan's diagram is
read later, swapping the letters is a data edit to `paths[]` and to the lexicon's path entries,
with no change to routes.

### 3. The four worlds: ratified, amended

**Ruling.** Each world is a stage of the pipeline and a whole tree: every station has work in
every world (EC 1:2 seg. 5, read).

| World | Stage | Reads | Writes |
|---|---|---|---|
| Atzilut | input | the subject's givens | `subject.*` observations, append-only (`modules/profile/`, instruments, `modules/intake/` capture) |
| Beriah | scoring | `subject.*` | each station's own namespace, scored alone (the scoring modules) |
| Yetzirah | composition | `snapshot(as_of)` | Da'at (`consistency.*`, `clarity.*`), the letters (`symbol.active`), the Tiferet relay, the Yesod gather (`modules/consistency/`, `modules/symbols/`, `modules/descent/`) |
| Assiah | output | the gathered set, plus the provenance view | scene, write-up, `insights.*` (`modules/visualizer/`, `modules/writeup/`, `modules/insights/`) |

**What it means for the software.**

- "World" is a property of a processing stage, not of a module.
- The boundaries between worlds are contracts that already exist: Atzilut to Beriah is a stored
  observation, Beriah to Yetzirah is `snapshot(as_of)`, and Yetzirah to Assiah is the gathered set on
  Tav.
- Feedback (retakes, explanations, journal entries) comes back in as new Atzilut observations.
- This resolves audit finding 11.

**Amendment (Lurianic scholar and systems designer).** The per-station `sefirot[].world` (the YHVH
scheme) is kept as a correspondence of each station's sefirah within the whole. It is not the
stage. `meta.world_scheme` says so. The stage reading is `ruling.worlds`, and `audit.py` checks
that it lists the four worlds in order and that each holds all ten stations.

### 4. Netzach and Hod in `face` and `feet` (owner decision)

Recorded as the owner's decision. The Netzach and Hod shares in Malkhut's `face` and `feet`
zones stay where they are, on the basis of Pardes 8:23 (read: Malkhut's aspect toward "the
thighs, which are Netzach and Hod"). They are fidelity weights delivered through the gather, and
they do not move to Yesod. Rebasing the cited basis in `docs/visualizer/clarity-and-scene.md`
§3.7.2 (from the Golden Dawn legs to Pardes 8:23) is listed in
[`../council/resolution.md`](../council/resolution.md) §5.1. That file was outside this task, so
it was not changed here.

## Changes made

- `modules/structure/tree.json` changes:
  - `meta.ratified_decisions` gains 4-7.
  - `meta.world_scheme` is restated.
  - `ruling.worlds` is new.
  - The worlds row of `ruling.descent` now cites EC 1:2 seg. 5.
  - Finding 11 now points to decision 6.
- `modules/structure/audit.py`: it now expects seven ratified decisions and checks `ruling.worlds`.
  `modules/structure/tests/test_audit.py` adds two tests for the worlds check (17 tests in all).
- `docs/audit/tree-decisions-explained.md`: decisions 1-3 and the face / feet decision are marked
  decided.
