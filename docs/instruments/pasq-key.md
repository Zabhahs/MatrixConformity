# PASQ scoring key: how it was recovered

Key file: `modules/instruments/pasq_key.json`. Status: **probed**. On 2026-12-10, on the
owner's instruction, 76 labelled synthetic answer sets were sent to PASF's live scorers. The
item keys, weights, cut-offs and bands below are fitted to what the scorers returned, and the
fitted rules reproduce all 68 answered probes exactly. The method is in section 6. A second
round (49 requests, p077-p125) catalogued the result-page descriptions and checked
determinism, then stopped when PASF returned HTTP 429; see section 7.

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

### 2.1 Option poles (source, confirmed by probe)

The driver comment says option (a) is always the E, R, A or H pole, and that answers are
recorded in natural order (`A` = option (a)). Probing confirms this for every E-I, R-F and A-U
item, including items 23 and 38.

### 2.2 Dimension per item (probed)

The 70 items follow a fixed 7-item cycle:

| Slot `(item-1) % 7` | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Dimension | H/L | E-I | E-I | R-F | R-F | A-U | A-U |

That gives 10 H/L items and 20 each for E-I, R-F and A-U.

- **Slot probes** (p003, p005-p010). Flipping one slot's 10 items from (b) to (a) moves exactly
  one reported dimension, by +20 strength points. Slots 1-2 move E-I, 3-4 move R-F and 5-6
  move A-U. Slot 0 moves nothing.
- **Single-item probes** (p013-p031, p034). Each probe flips one E-I, one R-F and one A-U item.
  All 60 items move only their own dimension, by 2 points each, in the (a) = E/R/A direction.

### 2.3 Items 23 and 38 (resolved)

Both were flagged as possibly reverse-keyed. They are scored as listed: (a) = E, weight 2
(p019 and p024). The flags were moved to `flag_resolved`.

### 2.4 Scoring rule (probed)

- **E-I, R-F, A-U.** Let n be the number of (a) answers out of the dimension's 20 items. Every
  item weighs the same. Strength is s = 2n - 16, so it runs from -16 to +24.
  - s >= 0 (n >= 8) gives E, R or A. s < 0 (n <= 7) gives I, F or U.
  - The page shows the pole and |s| as "relative strength (0-20)". |s| reaches 24 for an
    all-(a) set, despite the label (p001).
  - The cut-off is n = 8, not 10, and is the same on all three dimensions. This is probably
    the "updated based on collected data" change.
- **Ties.** n = 8 gives s = 0 and is reported as the first pole (E, R or A) with strength 0.
  There is no tie symbol (p035 on E-I, p075 on R-F and A-U).
- **Linearity.** Checked at n = 7, 8, 9, 10, 12 and 15 (p035, p036, p075).
- **"+".** Not reported. The result page shows no "+" symbol, so there is no "+" threshold to
  measure. The scorer keeps its proposed `plus_at` of 0.75.
- **H/L.** The page always reports "Medium Activity Level". Eight patterns gave Medium every
  time (p001-p003, p011, p012, p037, p038): all-(a), all-(b), and slot 0 as none, all, two
  interleaved halves, the first five and the last five. The H/L items move no reported value.
  H/L may depend on the demographics, which were held fixed, or may not be computed at all.
  H/L bands are **open**. The H/L items carry `weight: 0` in the key.

## 3. Basic level (probed)

- **Dimension per position (source, confirmed).** The positions cycle E-I, E-I, R-F, R-F, A-U,
  A-U, giving 12 per dimension. `primd1`-`primd3` choose the variant per dimension, and each
  dimension is scored on its own (mixed combination IRA, p076).
- **Option reading (probed).** Both pole sets were probed: ERA for the E, R and A variants and
  IFU for the I, F and U variants. All-(a) gives u on every dimension and all-(b) gives c
  (p039-p042). Flipping any single position from (a) to (b) lowers its own dimension's u
  strength by 2 and moves nothing else (p043-p068). So (a) = u and (b) = c for all 72
  variants, at equal weight. The five low-confidence variants (I1, U11, U23, U29, A17) behave
  the same, and their flags were moved to `flag_resolved`.
- **Scoring rule (probed).** Let b be the number of (b) answers out of 12.

  | b | Reported | Strength shown ("1-20") |
  |---|---|---|
  | 0-5 | u | 12 - 2b (12 down to 2) |
  | 6 | o | none. The profile line shows o (e.g. `Ro`), the details link goes to the c description, and the page says o "will be interpreted as a 'c'" |
  | 7-12 | c | 2b - 12 (2 up to 12) |

  Every b from 0 to 12 was observed (p039-p043, p070-p074).
- **u+ / c+.** Not distinguished. The page says "This tool does not attempt to make that
  distinction". The proposed five-band split (u+, u, o, c, c+) is replaced in the key by the
  measured three bands, u, o and c.

## 4. Confidence summary

| Part | Status | Confidence |
|---|---|---|
| Response encoding (THEANS, natural order) | source, consistent with every probe | high |
| Primitive option (a) = E/R/A, weight 2 each (items 23 and 38 included) | probed, every item singly | high |
| Primitive dimension per item (7-cycle) | probed | high |
| Primitive cut-off n >= 8 of 20, strength 2n - 16, tie to the first pole | probed | high under the fixed demographics |
| Primitive "+" | not reported by PASF | scorer value stays proposed |
| H/L | always "Medium" | open |
| Basic dimension per position, (a) = u, (b) = c, equal weights | probed, every variant singly | high |
| Basic bands: u 0-5, o 6, c 7-12 | probed, every b from 0 to 12 | high |
| Determinism / drift between rounds | probed (3 repeats byte-identical, section 7.1) | high |
| Dependence on gender, age or education | not tested (held fixed; round 2 was rate-limited first) | open |
| Server validation of malformed input | not tested (rate-limited first) | open |

**What is still open:**

1. H/L bands.
2. Whether the cut-offs or H/L change with demographics. The probes were written (section
   7.6) and will not be sent: probing has ended.
3. How the scorers validate malformed input, and the five Basic pole combinations not yet
   probed (ERU, EFA, EFU, IRU, IFA).
4. The members-area Heyman-Gittinger inventory and key, which may explain H/L.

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


## 6. Probe method (2026-12-10)

On the owner's instruction, synthetic answer sets were posted to
`https://www.pasf.org/pasq/iairesult.php` (Primitive) and `iairesultb.php` (Basic). The fields
were the same as the site's own forms.

- **Marking.** Every submission was marked as synthetic so PASF can filter it out:
  - Name "SYNTHETIC PROBE n" and nationality "Synthetic".
  - Field "synthetic test data - please discard".
  - Comment "SYNTHETIC automated probe, not a real respondent - please discard".
  - Fixed demographics (Male, 35-50, BA). Known-profile fields left at "Unknown".
- **Spacing.** At least 10 seconds between requests, the `robots.txt` crawl delay.
- **Counts.** 76 requests (p001-p076) were sent and 68 were answered.
  - 54 Primitive answers, 14 Basic answers.
  - 8 requests got no response: p004, p020, p021, p032, p033, p044, p049 and p069. The
    session's egress proxy reset the connection (`ws_closed_mid_exchange`). Each was retried
    under a new id. Some of these may still have reached PASF.
  - PASF returned no HTTP error, rate limiting or CAPTCHA.
- **Order of the probes.**
  1. All-(a) and all-(b) sets.
  2. One probe per slot of the 7-cycle.
  3. Single flips: one item per dimension per probe, so 3 items read per probe.
  4. Count sweeps for the cut-offs and bands.
  5. H/L patterns.
- **Logs.** Raw requests and responses are in
  `/tmp/claude-0/s/067666732709/scratchpad/pasf_mine/probes/`, the session scratchpad. They are
  not in the repo. Each probe has `pNNN.req.json`, `pNNN.resp.html` and `pNNN.status`.
  `results.json` holds the parsed results and `summary.tsv` the running notes.
- **Check.** A script refitted the rules in sections 2.4 and 3 against all 68 responses and
  found no mismatches.
- **Scorer.** `modules/pas/pasq.py` reads `primitive.scoring_rule.EI_RF_AU.first_pole_share_cut`
  (0.4) when it is present. With that value the pole is the first pole when share >= 0.4, there
  are no X/Y/Z ties, and `counts.<dim>.pasf_strength` = 40 x share - 16. Basic bands come from
  `basic.scoring_rule.bands`. `modules/pas/tests/test_pasq.py`
  (`test_repo_key_reproduces_pasf_probes`) replays probes p001, p002, p035, p036 and p075 and the
  Basic bands.

## 7. System behaviour (round 2, 2026-12-10)

Round 2 sent 49 requests (p077-p125), 11 seconds apart, marked as in round 1. Both rounds
together sent **125** requests. Logs are in the same scratchpad folder; each round-2 probe also
has `pNNN.headers.json`, and `results_round2.json` lists them.

### 7.1 Determinism and versioning

- **Repeats.** The answers of p001 (all-(a) Primitive), p075 (Primitive tie set) and p071
  (Basic ERA, b = 5/6/7) were re-sent about two hours after round 1 (p121, p122, p123). All
  three result pages were byte-identical to the originals. The scorer shows no randomness and
  no drift between the rounds, so the "updated based on collected data" reweighting is not
  live or per-submission.
- **Threshold recheck.** A new set with every dimension on a cut-off edge (E-I n = 8, R-F
  n = 7, A-U n = 9) gave EFA, E 0, F 2, A 2 (p124), as section 2.4 predicts.
- **Version marks.** No result page or HTTP header carries a version or build id (`Server:
  Apache` only). `pasq/index.htm` is unchanged and still says "Scoring Algorithm Version 2.0.
  February 2026" (p116).
- **File dates.** `pasq/desc/` has an open directory index (p114): 40 description files and a
  `ppt/` folder. Most are dated 2026-04-02; `fdAUBAc`, `fdAUBUu`, `fdAUU1` and `fdEIBIu` were
  changed on 2026-10-20. The scorer scripts' own dates are not visible.

### 7.2 Rate limiting (why round 2 stopped)

At p120 (a GET of `desc/RF.htm`, the 120th request of the session and the 44th of round 2)
PASF answered **HTTP 429** with `Retry-After: 300` and the header
`copper-block-reason: OverClassSpam(0.40625)`. Static pages and the scorers share the limit.
The submission run was queued behind the GET run in the same shell chain, so it still sent
p121-p124 (all answered) before its own stop check caught a second 429 at p125. Nothing was
sent after p125. The stop rule was applied: the round was not resumed after the Retry-After.

### 7.3 H/L

Still "Medium Activity Level" in every answered Primitive probe (p121, p122, p124 included).
The linked page `desc/HL.htm` (p095) calls the activity level "a less reliable measure than
the other personality dimensions", describes only low (moodiness, musing) and high (action;
holding the contact level under stress), and gives no scoring rule. Whether demographics,
known-profile fields or hidden fields move it is **open**.

### 7.4 Description catalogue

Texts are saved in the scratchpad only, at
`/tmp/claude-0/s/067666732709/scratchpad/pasf_mine/desc_catalogue/` (one `.txt` per page plus
`index.json`). What exists:

| Result | Link | Page | Fetched |
|---|---|---|---|
| Primitive profile | `desc/ppt/<type>.htm` | One per primitive type (ERA ... IFU), 760-1830 words | all 8 (p086-p093) |
| Primitive dimension | `resei.php?p1=`, `resrf.php?p2=`, `resau.php?p3=` | Link pages, not text. Each gives 4 links: `desc/<DIM>.htm` (the dimension), `desc/fd<DIM>.htm` (its early development), `desc/fd<DIM><pole>.htm` (the pole), `desc/fd<DIM><pole>1.htm` (the pole's early development) | all 6 (p077-p082); EI.htm, AU.htm (p118, p119) |
| Activity | `desc/HL.htm` | One page for every result | p095 |
| Primitive pointer | `../pasfj/b64.pdf` | "The Sixty-four Basic Adjustments" | p117 |
| Basic dimension | `desc/fd<DIM>B.htm` | Introduction to the dimension's basic level | all 3 |
| Basic symbol | `desc/fd<DIM>B<pole><u/c>.htm` | 12 pages (Eu Ec Iu Ic, Ru Rc Fu Fc, Au Ac Uu Uc); o links to the c page | all 12 (p096-p111) |
| Basic profile | `../b64types/b<..>.htm` | The 64-type pages (o read as c) | already in `knowledgebase/pasf/b64types/` |

- **No strength- or band-dependent text.** The Primitive page varies only in the pole letters
  and names, the links and the strength number. The Basic page varies in the symbols, the
  links and the strength number; u and c share one page per pole whatever the strength, and
  o has no page of its own (`desc/fdEIBEo.htm` is 404, p113).
- **Link-page quirks.** `resei.php` gives the I page for any `p1` other than `E`, including
  none or `X` (p083, p084); an extra strength parameter changes nothing (p085). `resau.php` is
  titled "Intellectual Dimension" though it serves the Social links. The Basic page's
  commented-out profile link `desc/ppt/EuRoAc.htm` does not exist (p112).
- **Listed but not linked.** `fdEIBC/U`, `fdRFBC/U` and `fdAUBC/U` (300-470 bytes each) are in
  the directory and linked from no result page seen.
- **Not fetched** (rate limit): `desc/RF.htm`, `fdEI/fdRF/fdAU`, the 12 `fd<DIM><pole>[1]`
  pages, the six `fd<DIM>B<C/U>` pages, and the `desc/ppt/` and `pasq/` directory indexes.

### 7.5 Other endpoints

`iairesultc.php` does not exist (404, p115); the Contact level is still "Not yet developed".
The result pages reference no other scoring endpoint. `pasqbgo.php` and the other names from
round 1 remain 404.

### 7.6 Prepared and not sent

**Probing has ended** (owner decision, 2026-12-10): 125 requests were sent, the last ones
rate-limited, and the 96 prepared submissions below will not be sent. They were held in
`pasf_probe_tools/plan_a.json` in the session scratchpad, for `probe2.py`: every gender, age band and education level against the threshold set
with H items all (a) and all (b), nationality and known-profile variants, hidden-field
guesses, malformed input (empty POST, GET, missing/short/long/lowercase/blank/C/numeric
THEANS, duplicate and array fields), the five unprobed Basic pole combinations and the eight
combinations on one answer set, invalid and swapped `primd`, `totques` variants, and end
repeats. PASF's limiter tripped after about 43 requests in nine minutes; a later run would need
a wider spacing than the 10-second crawl delay.
