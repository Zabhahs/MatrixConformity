# Changelog

This branch, claude/pre-reduction-build, keeps the old build. The full record of version changes is
CHANGELOG.md on the development branch.

## Not yet on main

### 2026-12-13 · the Babylonian reading moves to Hod (fourth tree council)
- This branch is now the pre-reduction build, plus the scene fix, plus the Babylonian reading moved
  from Chokhmah to Hod. The move is the fourth tree council's, decided by delegation (statement 21):
  `docs/audit/tree-council-4/resolution.md` on the development branch, "The changes to make",
  sections A to E.
- Commit ee50738 is this build before that move.
- Why it is mirrored here: the development branch has the same move. The before-and-after comparison
  (tools/compare on the development branch) runs this build against the development branch. With
  the move on both sides, the comparison still shows only the storage change.
- What moved here: modules/structure/tree.json (T1 to T12); modules/profile/uprofile/registry/axes.json
  (the babylonian module row: station hod, route "22 10"; the 26 `babylonian.*` axes that carry
  their own station: chokhmah to hod; the Chokhmah, Hod and Yesod occupants);
  modules/visualizer/maps/clarity.json (`row_stand_in` gains `journal`; three basis texts); comments
  in fidelity.py, gather.py and ui/prototype/js/app.js, and the Hod label in the prototype's tree;
  test_descent.py (station and route in 4 assertions and 1 docstring); the descent golden file (the
  48 `babylonian.*` keys of `sample_full`: station and route); the four committed scenes. No version
  number or format name moved.
- Undo: go back to ee50738, or revert this commit.
