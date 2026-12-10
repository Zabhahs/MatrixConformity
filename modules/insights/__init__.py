"""insights: actionable insights from the Universal Profile.

Rules (rules/*.json) state, for a score pattern, what it indicates, what it tends to produce
and what the person can do with it. The engine evaluates them against a profile snapshot,
skips rules whose inputs are absent (and says which exam would supply them), ranks the rest by
strength and by the fidelity of their inputs, fills the templates and writes `insights.*`.

Authoritative description: docs/modules/insights.md. Python 3 standard library only.
Run: python3 -m insights run --profile <snapshot.json>   (from modules/)
"""
__version__ = "1.0.0"
