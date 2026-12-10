# Position of the systems designer

Council of 2026-12-10 ([`resolution.md`](resolution.md)). I read `modules/structure/tree.json`,
`audit.py` and its tests, `modules/descent/` (relay, gather, as-of, provenance), and the
architecture council's resolution.

## 1. The station table: ratify

The table is already the working design. `ruling.namespace_stations`, `ruling.routes` and
`ruling.design_edges` encode it, `audit.py` checks it, and `modules/descent/` routes by it.
Every alternative on the table (SOI-R to Yesod, Anima / Animus to Tiferet, the profile to Yesod)
would change routes, the gather's route stamps and the body-zone shares, with no failing case to
justify it. Ratify unchanged.

## 2. The path letters: keep them

Routes are stored by path number, not by letter (`ruling.routes`, e.g. `chesed: [17, 9]`). The
letter is a label carried in `paths[].letter` and copied into `Gathered.letters`. If a traditional
source turns up later, replacing letters is a data edit to `paths[]` and the lexicon's path
entries. No route, test or computation moves. That makes "keep the derived letters, flagged"
cheap and reversible. Keep them.

## 3. The four worlds: ratify, and make them concrete

Each world is a stage of the pipeline, and every station has work in each stage. The boundary
between two worlds is a data contract that already exists in the code or the design.

| World | Stage | Reads | Writes | Where in the repo |
|---|---|---|---|---|
| Atzilut | input | the subject: birth data, Wechsler scores, answer sheets, chat and journal exports | `subject.*` observations, append-only | `modules/profile/` store; the instruments and `modules/intake/` capture |
| Beriah | scoring | `subject.*` | each station's own namespace (`jyotish.*`, `pas.*`, `qcae.*`, `raadsr.*`, `borderline.*`, `soir.*`, `intake.*`, `journal.*`, `anima_animus.*`) | the scoring modules (`modules/jyotish/`, `modules/pas/`, …) |
| Yetzirah | composition | `snapshot(as_of)` of the vessels | `consistency.*` / `clarity.*` (Da'at), `symbol.active` (the letters), the relay, the gathered set with routes | `modules/consistency/`, `modules/symbols/`, `modules/descent/` (`relay.py`, `gather.py`) |
| Assiah | output | the gathered set only (plus the provenance view) | the scene, the write-up, `insights.*` | `modules/visualizer/`, `modules/writeup/`, `modules/insights/` |

What this means for the software:

- **"World" is a property of a stage, not of a module.** Jyotish has work in all four: the birth
  data (Atzilut), the chart computation (Beriah), its bindings and its route along Chet
  (Yetzirah), the sky and metals (Assiah). The same holds for every station.
- **The boundaries are the existing contracts.** Atzilut to Beriah: an observation in the store.
  Beriah to Yetzirah: `snapshot(as_of)`. Yetzirah to Assiah: the gathered set on Tav. Nothing
  new is needed to implement the worlds; they name what is there.
- **Feedback re-enters at Atzilut.** A retake, an explanation or a journal entry is a new
  observation, not a write into a later stage. That is already how the store works (append-only),
  and the `insights.*` write-back is already ruled to be Malkhut's own record, read by nothing
  upstream.

**Amendment, data model.** `sefirot[].world` holds the YHVH scheme, a per-station value. It
reads as if worlds were stations, which is finding 11. Keep the field (the Lurianic scholar
keeps it as a correspondence) but say so in `meta.world_scheme`, and put the ratified stage
reading in `ruling.worlds` with the columns above. `audit.py` should check that `ruling.worlds`
lists the four worlds in order, each holding all ten stations, so the record cannot drift back.

## 4. The face and feet shares

The shares are fidelity weights applied in the clarity compose step, delivered through the
gather. Keeping them where they are costs nothing; moving them to Yesod would change the zone
tables in `docs/visualizer/clarity-and-scene.md` §3.7.2 and the tests that pin them. Keep.
