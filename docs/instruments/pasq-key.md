# PASQ scoring key: how it was recovered

Key file: `modules/instruments/pasq_key.json`. Status: **proposed**. The dimension assignments
and the Basic-level option readings are inferred. Only the Primitive option poles come from a
source. PASF's live scoring server was not probed.

## 1. What PASF publishes

| Item | Where | Finding |
|---|---|---|
| Primitive questions (70) | `https://www.pasf.org/pasq/pasq.js` | Stems and options only. No key |
| Primitive driver | `https://www.pasf.org/pasq/pasq.htm` lines 69-71 | "Randomly reverse the choices from the 'natural' order in which they occur with E, R, A, H always the A choice. Make the answers recorded the 'natural' order." |
| Basic questions (36 positions, 72 variants) | `https://www.pasf.org/pasq/pasqbques.js` | Each variant sits under `if (d1/d2/d3 == pole)`, which gives its dimension and the primitive pole it is written for |
| Basic driver | `https://www.pasf.org/pasq/pasqblev.js` | The same "natural order" comment (lines 60-62), copied from the Primitive driver. It also posts `primd1`-`primd3` and `totques` |
| Scoring | `iairesult.php`, `iairesultb.php` (POST targets, lines 182 and 174) | Server-side. Not readable |
| Scoring changes | `https://www.pasf.org/whatsnew.php` line 63 | "The PAS Interactive Assessment Inventory criteria for scoring have been updated based on collected data." The live key is probably empirical, so it may weight items or use data-driven cut-offs |
| Version | `pasq/index.htm` | "Scoring Algorithm Version 2.0. February 2026" |
| Members area | `whatsnew.php` line 153 | A "Heyman-Gittinger Self Descriptive Inventory including questions and scoring key" (March 2021) and Heyman's "Handbook for Indirect Assessment". Password-protected, so not accessed. These are the most likely published keys for an indirect PAS inventory |

The local copies match the live files by SHA-256 (hashes are in the JSON under
`sources_fetched`). Raw fetches are in the scratchpad at
`/tmp/claude-0/s/067666732709/scratchpad/pasf_mine/`.

**Searched with nothing found:**

- On www.pasf.org (GET only, with the 10-second crawl delay that `robots.txt` asks for): the
  old per-combination Basic pages that the commented-out code in `pasqb.htm` would build
  (`pasqbERA.htm` and others), `pasqbgo.php`, `iaikey.js`, `pasqkey.js`, `pasqscore.js`,
  `score.js`, `pasqc.js` and `pasqcques.js`. All returned 404.
- The site's link graph (sitemap, journal index and both news pages) against
  `knowledgebase/pasf/`. Every unmirrored link is a stylesheet, a duplicate or the training
  page.
- Every page and journal article in the mirror. None describes how the PASQ is scored, normed
  or validated. PASF's own summary says "Questionnaire measures have been tried, none of which
  are satisfactory" (`knowledgebase/pasf/summary.htm.md:185`).

**Wayback Machine:** the session's network policy refused `web.archive.org`. Older snapshots
might show an earlier client-side scorer or result pages, so this remains the most promising
route that has not been tried. It needs the host allowed.

## 2. Primitive level

### 2.1 Option poles (source)

The driver comment says option (a) is always the E, R, A or H pole, and answers are recorded in
natural order (`A` = option (a)). Confidence is high for this rule as a whole. Two items read
against it (see 2.3).

### 2.2 Dimension per item (inferred, strong)

The 70 items follow a fixed 7-item cycle:

| Slot `(item-1) % 7` | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Dimension | H/L | E-I | E-I | R-F | R-F | A-U | A-U |

That gives 10 H/L items and 20 each for E-I, R-F and A-U. Every item's wording fits its slot.

- **H/L.** All 10 slot-0 items are self-rated intelligence or grades (items 1, 8, … 64).
- **E-I.** People and action against ideas, plans and inner life (items 2-3, 9-10, …).
- **R-F.** Rules, schedules, detail, steadiness and calm against feelings, impulse,
  flexibility and sensitivity.
- **A-U.** Social ease and adaptability against social anxiety and "being myself".

Two items that are ambiguous on wording alone are placed by the cycle:

- Item 24 ("hard to study for a long period"). PASF's Basic E item 1, "mentally 'tired' when
  doing intellectual work", supports E.
- Item 6 (talking with strangers) goes to A-U.

The inference is strong because the cycle is regular and no item contradicts it. It is still
not confirmed against the server.

### 2.3 Flagged items (low confidence)

| Item | Issue |
|---|---|
| 23 | Option (a) is "others, including teachers, thought I was not very smart". It sits in an E-I slot, and (a) = E by the driver rule, but the wording does not read as E on its face |
| 38 | Option (a) is "seldom concerned with my own personal security … I can take care of myself". This reads closer to I (self-sufficient) than to E; compare item 10, where (a) "dependent on others" is E. It may be reverse-keyed on the server |

### 2.4 Scoring rule (proposed, no source)

- **E-I, R-F, A-U.** Count the (a) answers out of 20. 11-20 gives E, R or A; 0-9 gives I, F
  or U; 10 is a tie and is reported as undetermined.
- **"+" strength (E+, R+, …).** The result form offers it, but no threshold is published:
  open.
- **H/L.** Count the (a) answers out of 10. The form offers H+, H, M, L+ and L. No cut-offs
  are published: open.

## 3. Basic level

- **Dimension per position (source).** `pasqbques.js` selects each variant by the
  respondent's primitive pole. The positions cycle E-I, E-I, R-F, R-F, A-U, A-U, giving 12
  per dimension.
- **Option reading (inferred, medium).** In each variant, (a) describes the primitive tendency
  left as it is (uncompensated, `u`), and (b) its acquired opposite or the strain of
  acquiring it (compensated, `c`). This was read item by item from the wording.
- **Low confidence:** I1, U11, U23, U29 and A17 (pole letter, then position); see the `flag`
  fields in the JSON.
- **Note.** The "E, R, A, H always the A choice" comment in `pasqblev.js` is copied from the
  Primitive driver. Read literally it cannot apply to the Basic items, because each variant
  is written for one pole.
- **Scoring rule (proposed).** As in `docs/instruments/borderline-and-pas.md` §3.2: b = the
  number of (b) answers out of 12. 0-2 gives u+, 3-5 u, 6 o, 7-9 c, 10-12 c+. The `o` band is
  still an open owner decision (TODO.md).

## 4. Confidence summary

| Part | Status | Confidence |
|---|---|---|
| Response encoding (THEANS, natural order) | source | high |
| Primitive option (a) = E/R/A/H | source | high (items 23 and 38 flagged) |
| Primitive dimension per item (7-cycle) | inferred | medium-high |
| Basic dimension per position | source | high |
| Basic (a) = u, (b) = c | inferred | medium (5 variants low) |
| Cut-offs, "+" thresholds, H/L bands, tie handling, the o band | proposed or open | none from PASF. The live algorithm is data-driven (v2.0) |

**Ways to confirm:**

1. The Wayback Machine (needs `web.archive.org` allowed).
2. Probing `iairesult.php` and `iairesultb.php`. This was not done: whether to submit
   synthetic answer sets to PASF's research database is the owner's decision, and it has to
   come from the owner directly.
3. Asking PASF for the key.
4. The members-area Heyman-Gittinger inventory and key.

## 5. SL-TDI scoring (published literature)

Item text and the item-to-mode key are not public. They are published by Moving Boundaries,
whose host the network policy refused; see `docs/instruments/jungian.md` §3. The published
structure of the scoring:

- **Items.** 20 hypothetical situations, each followed by 8 reactions, one per mode (an
  attitude, E or I, combined with a function: T, F, S or N). That makes 160 items, each rated
  1 = never to 5 = always (Arnau, Thompson & Rosen 1997, ERIC ED414335, p. 8; Lee & Kim 2024,
  §2.2.1).
- **Mode scores.** Eight mode scales of 20 items each, one reaction per situation, scored
  independently. The format is non-forced-choice and the scales are not ipsative (Arnau
  et al. 1997, p. 8). If the scale is a sum, the range is 20-100; that is an inference, since
  neither source states sum or mean.
- **Function scores.** The E and I modes of the same function are combined: four scales of
  40 items.
- **Attitude scores.** Overall Extraversion and Introversion are "inferred by combining
  scores from all the scales involving the use of functions" in that attitude: two scales of
  80 items (Arnau et al. 1997, p. 15).
- **Reliability.** Alpha is .64-.75 for the modes, .79-.85 for the functions and .90 for each
  attitude. The authors say the combined attitude and function scores are "probably more
  important for interpretive purposes".
- **Not published.** No cut-offs or norms are published in these sources. The rule for a
  dominant mode (the highest mode score) comes from the Interpretive Guide, which was not
  accessed.
