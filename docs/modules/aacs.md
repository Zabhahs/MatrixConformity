# AACS: Anima-Animus Continuum Scale (self form)

Station: Yesod, beside the Anima / Animus module (`modules/structure/tree.json`,
`ruling.namespace_stations`). Code: `modules/aacs/` (scorer), `modules/instruments/aacs.json` (the
form), `modules/insights/rules/aacs.json` (one insight). Exam: `aacs`
(`modules/exams/defs/aacs.json`, built from the consistency registry).

Ruled by the owner: docs/VISION.md, eleventh statement (C: "I like that"), twelfth statement
(the questions must not be redundant with the extant BPD testing) and thirteenth statement (the
AACS and the TMF are two separate readings: "AACS is direct. they expose different surfaces").
Resolution: `docs/audit/instrument-council/resolution.md` C.

## Construct

One masculine–feminine continuum, the subject's place on it now, read through six contents named
by Chow & Jeffery (2018; `docs/research/aacs/paper.md`): where the person should be, where they
place themself, how they look, how they feel, what they do and what interests them. The article's
own form is observer-rated; this module is the self form. The wordings are the project's
(`docs/research/aacs/proposed-form.md`), adopted by the rulings above.

## Separate from the TMF

The TMF-based polarity in the Anima / Animus module (`tmf_1`…`tmf_6`,
`anima_animus.polarity.self`) is unchanged. The AACS and the TMF are two separate readings
(thirteenth statement): both are always asked, and the consistency registry holds no ask-once or
merge overlap that would let an AACS answer stand in for a TMF answer or the reverse. The one
registry group that names the AACS, `anima_presentation-aacs_self` (with the routing input
`presentation`), is `ask_both` and not compared.

## Separate from the BPD questions

Every AACS item asks for a place on the masculine–feminine line. Item 4 reads "How masculine or
feminine do you feel?", not "How do you feel?", so it does not repeat the emptiness items (PAI-BOR
5, `dcs.7a`, `bollas.9`, `bollas.10`). Item 1 asks where the subject should be on the line, not
about a changing self (PAI-BOR 2 and 11, `dcs.3a`). No AACS answer or key feeds the Borderline
composite. `modules/aacs/tests/test_non_redundancy.py` checks both: no overlap joins the AACS to
`paibor` or `borderline_pas`, and no AACS wording repeats a PAI-BOR or Borderline / PAS item.

## Response options

11 points, 0–10, feminine high (the project's polarity direction). Labels at three points:

| Value | Label |
|---|---|
| 0 | extremely masculine |
| 5 | equally masculine and feminine |
| 10 | extremely feminine |

Instruction: "Place yourself on this line for each question. 0 = extremely masculine, 5 = equally
masculine and feminine, 10 = extremely feminine."

## Items

1. Where do you think you should be?
2. Where would you place yourself?
3. How do you look?
4. How masculine or feminine do you feel?
5. What do you do (your activities and behaviour)?
6. What are your interests?

The self form only, for now; no observer form.

## Scoring

`aacs.continuum` = mean of the answered items / 10 (0 extremely masculine, 1 extremely feminine),
computed when at least 5 of the 6 are answered. No item is reversed. A server take with fewer than 5
answered stores nothing, so the earlier reading stays current. The observation records
`items_answered`, `items_total` (6), `continuum_range` [0, 1] and `feminine_high` true;
`extra.responses` keeps the answers. Since 2026-12-12 the profile store files them as response rows
(`uprofile/ingest.py` `RESPONSE_MAPS`, as for the QCAE and SOI-R answers) and puts them back on export,
so they are not held twice in the store; the scorer CLI used standalone still prints them (docs/VISION.md,
fifteenth statement).

Run from `modules/`: `python3 -m aacs score FILE` with `{"aacs": {"1": 4, …, "6": 5}}`.

## Profile dimensions

`aacs.continuum`

## Insight

`AACS-SIDE` (`modules/insights/rules/aacs.json`): always fires once `aacs.continuum` exists, and
says in words on which side of the line's centre the answers sit. No number is shown on screen
(TODO.md §2).

## Fidelity and the tree

`aacs` sits at Yesod (`modules/structure/tree.json`: `ruling.namespace_stations`, a graph node and
the design edge into the gather). Da'at gives it a vessel like the other modules
(`modules/visualizer/resolver/fidelity.py` `MODULES`, `maps/clarity.json`): coverage from
`items_answered / items_total`, the observation's own confidence, retakes, and the cross-exam
divergences of the registry's AACS overlaps; `clarity.aacs` and `clarity.gate.aacs` travel in the
gather, so the AACS insight is ranked by it. Its importance weight is 0.04 (set on 2026-12-12 on the
owner's instruction, VISION statement 14), so it counts in `clarity.total`. No map reads `aacs.continuum`, and it does not feed the
Borderline composite.

## In the server

The exam runner offers `aacs` like any exam; at finish the pipeline scores it with
`aacs.scoring.score` (`server/examrunner/pipeline.py`, job `aacs`) and stores the take as module
`aacs`.

**What a new take stores (2026-12-19, docs/design/essence.md, Build plan group 3).** The six answers (filed as answer
rows), the provenance and `readings_version` (the version of modules/aacs/readings.py). No `aacs.continuum`: it is
worked out by `work_out` in modules/aacs/readings.py when the vessel is opened (at least five of the six answered). A
session with fewer than five answered is not scored, as before. A take stored before keeps its stored value.

Added on 2026-12-20 (group 7 of the essence change; resolution X4 of docs/OPEN-ITEMS.md): AACS works out no polar reading of its own. Five of the eleven questions of the polar line MF are AACS answers (the other six are Anima / Animus answers), and MF is made inside Yesod by its home module, `anima_animus.polar.mf`; the Anima / Animus essence holds the latest AACS take's answers for it. The AACS take is unchanged.
