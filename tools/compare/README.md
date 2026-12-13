# Before-and-after comparison (docs/design/essence.md section 10)
Run from the repository root: `python3 tools/compare/compare.py` (about two minutes; `--check N` for one check, `--reuse-old` to reuse the old build's recorded outputs).
It runs the old build (commit 747e637, branch `claude/pre-reduction-build`, extracted to `--before`, again when missing) and this working tree through the same steps, with a fixed clock and fixed random ids.
The old build is on branch `claude/pre-reduction-build`: ee50738 is the build before the Babylonian reading moved to Hod, and 747e637 (the same build with that move) is the one compared.
Checks: 1 every reading of the battery and its variants; 2 outputs over the samples, the insights fixtures and the battery profiles; 3 end to end through the server; 4 the sequences; 5 an old store, and an export read back; 6 the running periods on every boundary date.
It prints every difference not listed in `allowed.json`, then PASS (exit 0) or FAIL (exit 1). Outputs are kept in `compare-results` beside `--before`.
A later step adds an allowed difference to `allowed.json`: a name, the group of the Build plan that allowed it, a kind and the paths (kinds and path syntax: `jsondiff.py`).
Kind `changed` sets aside one exact change of value at a path (`old` to `new`), for example the export's format string; any other value there is still a difference.
`--after` must name a whole tree, `docs/` included: several scorers read their settings from `docs/audit/decisions-council/rulings.json` in the tree they run from. A tree with only `server/`, `modules/` and `tools/` gives false differences (for example in `borderline.coordinate`).
`scenarios.py` holds the steps, `run_tree.py` runs one tree, `fixedclock.py` fixes the clock; the differ's tests: `python3 -m unittest discover -s tools/compare -p 'test_*.py'`.
The server is driven through its own request entry (`App.dispatch`); each answer is written as its HTTP handler writes it.
Beside every `readings` output there is a `kept` output: every reading a take of a module whose group is done still stores although its home function gives back another value (`descent/passage.py` `disagreements`). A new take keeps such a reading so nothing is lost, and the other outputs then do not move; `kept` is empty in the old build, so any entry there is a difference.
The step `writing` puts the person's journal and chat intake into the profile store: the journal fixture through the tree's own intake store and `intake stats --journal` (with `--entries` where the tree has it), and a chat export manifest. Scenario `journal_and_chat` uses it; the `old_store` scenario's old build writes them too.
Neither tree computes the chart sphere (`scene.armillary` is null in both), so Astrolog does not need to be built.
This tool is not part of any test suite or CI.
