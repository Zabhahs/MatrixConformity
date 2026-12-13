"""Polar scorer: a person's answers in, positions on the 21 polar lines out (docs/modules/polar.md).

score.py   the rule (modules/polar/data/rule.json) applied to one person's answers
table.py   the explorer export (docs/design/polar-spec.json table_contract) from the runner's store,
           GET /api/me/export files or a generated population
synth.py   the generated population
cli.py     python3 -m polar check | score | table | synth
build_data.py  writes data/*.json from the design's spec and key scripts, and checks them

An internal tool: it reads answers and writes nothing to the profile store.
"""
