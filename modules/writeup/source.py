"""Where the write-up reads the profile: the Yesod gather, and nothing else.

Every value the write-up shows comes through `gather()`, which calls `descent.descend()`
(modules/descent; docs/audit/architecture-council/resolution.md section 2). This is the one place
to change if the gather's entry point changes. Outputs read modules directly only for provenance.
"""
from descent import descend, load_gathered  # noqa: F401  (load_gathered is re-exported for the CLI)


def gather(snapshot, as_of=None):
    """A profile snapshot (profile.schema.json, as the Universal Profile store exports it, or a flat
    key object) -> the gathered view (descent.Gather) the templates read."""
    return descend(snapshot, as_of=as_of)
