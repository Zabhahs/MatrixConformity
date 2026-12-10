# The open Tree of Life decisions: summary

The full explanation, with diagrams, is in
[`tree-decisions-explained.html`](tree-decisions-explained.html). It is a single self-contained
page that you can open in any browser. The sources are
[`council/resolution.md`](council/resolution.md), [`tree-of-life.md`](tree-of-life.md),
`modules/structure/tree.json` and `modules/structure/proposed_lexicon_kabbalah.json`.

| # | Decision | What it changes in the software | Options | Council |
|---|---|---|---|---|
| 1 | **Ratify the Ari station table** (Keter inputs, Chokhmah Jyotish, Binah PAS, Da'at consistency + fidelity, Chesed QCAE, Gevurah RAADS-R, Tiferet Borderline + relay, Netzach SOI-R, Hod intake, Yesod Anima / Animus + gather, Malkhut outputs) | It fixes each module's route to the outputs, its body-zone shares and the resolver order | Ratify as is; move SOI-R to Yesod, Anima / Animus to Tiferet, or the profile to Yesod | **Decided: ratified as is** ([tree-council-2](tree-council-2/resolution.md)). |
| 2 | **The derived path letters** | Path names, the lexicon's path entries, and any letter shown on screen. The routes are stored by path number, so the data flow does not change. | Accept the derived letters; supply a traditional source (e.g. Kaplan's Ari diagram); switch to the Gra tree | **Decided: kept as derived, still flagged `letter_derived`** ([tree-council-2](tree-council-2/resolution.md)). No readable source gives a letter per Ari line: Pardes 7:2 sends all 22 letters through the Chokhmah-Binah channel, and Kaplan's diagram was not available. |
| 3 | **The four worlds as pipeline stages, each a whole tree** (Atzilut input, Beriah scoring, Yetzirah letters / relay / gather, Assiah maps / render / write-up / insights) | "World" becomes a property of a processing stage, not of a module. This resolves audit finding 11. | This reading; the YHVH scheme (the current `world` field); the triad scheme | **Decided: ratified, amended** ([tree-council-2](tree-council-2/resolution.md)). Each world is a stage holding all ten stations (EC 1:2 seg. 5). The per-station `world` field stays as a YHVH correspondence. The stages are in `tree.json` `ruling.worlds`. |
| 4 | **Inputs below Keter**: `subject.*` into QCAE, RAADS-R, SOI-R, Anima / Animus and intake | Only the record changes: the routes in `tree.json` and the off-path list in `audit.py`. Scoring is the same either way. | A: record them via Bet to Tiferet, then out along Tiferet's lines; B: leave them off-path | No pick. A extends the Bet route the ruling already uses for outputs. Two of A's hops (Lamed, Nun) run upward. |
| 5 | **Feeds for the 12 empty paths** (1, 3-8, 13, 15, 20-22) | Each feed is new module-to-module behaviour that needs a spec, a key and tests. The Ayin feed would add a Borderline input that shapes the figure. | Adopt all; adopt some (timing, screeners, widening gyre, eros routing); reject | No pick. Empty paths break no rule. The descent on 4, 21 and 22 stands either way. |
| 6 | **Rahu and Ketu as the Teli** (SY 6:1-3) | The planets and metals stay seven. The nodes bind to `sy_teli`, not to a letter. This matches the metal rule that already replaces a node dasha lord with its dispositor. | Teli; two extra planets; leave the nodes out of the SY layer | Proposed by the audit and left open without objection |
| 7 | **The `kabbalah.sefer_yetzirah` lexicon tradition** (62 entries) | Its 22 path entries use the Golden Dawn geometry (e.g. "Path 29 Qof, Netzach–Malkhut", a line the Ari tree lacks). As active symbols they would reach the write-up and channels. | Regenerate on the Ari table, then adopt; adopt without the path entries; reject | If it is adopted, regenerate the path entries first. All its sources are marked `recall`. |
| 8 | **Partzufim**: emergence stages or station groups | The meaning and naming of the stages and groups only. The stages are still computed from fidelity. | A: partzufim = the six emergence stages (no pairing was ever written); B: partzufim = station groups, and the stages measure the tikkun | B (Etz Chaim 10:1: the faces stand together). The owner may prefer A. |
| 9 | **Amend `OBJECTIVE.md` §4–5 and `docs/modules/symbols.md`** | The founding spec then agrees with the read / write rule: every value reaches an output through the Yesod gather. Nothing changes on screen. | Amend as listed in resolution §5.5; leave as is | Amend. The changes are listed but were not made, because the files were outside the council's task. |

**Also decided (owner):** "Netzach and Hod maintain their share." Their shares in Malkhut's
`face` and `feet` zones stay where they are, on the basis of Pardes 8:23 (Malkhut's aspect toward
"the thighs, which are Netzach and Hod"). They do not move to Yesod. This was resolution §7 item 7, and it is
recorded in `tree.json` as `meta.ratified_decisions` 7.

Decisions 1-3 were delegated by the owner to the second council and are decided there. Decisions
4-9 are still open.

One observation in the page is marked **proposed**: under option 4A, the hops from Tiferet up to
Chesed and Gevurah run against the direction of descent. This does not matter for the data, but
it does for the picture.
