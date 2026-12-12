"""Where the write-up reads the profile: the Yesod gather, and nothing else.

Every value the write-up shows comes through `gather()`, which is the resolver's gather
(visualizer.resolver.resolve.gather: letters -> Da'at -> `descent.descend()`; docs/audit/
architecture-council/resolution.md section 2). The write-up therefore reads the same clarity.*
(fidelity and gates) and symbol.active as the scene (docs/audit/data-chain/review.md 10). This is the
one place to change if the gather's entry point changes. Outputs read modules directly only for provenance.
"""
from descent import load_gathered  # noqa: F401  (re-exported for the CLI)


def gather(snapshot, as_of=None):
    """A profile snapshot (profile.schema.json, as the Universal Profile store exports it, or a flat
    key object) -> the gathered view (descent.Gather) the templates read, with Da'at's clarity.* and
    symbol.active."""
    from visualizer.resolver.resolve import gather as outputs_gather
    return outputs_gather(snapshot, as_of=as_of)
