"""Anima / Animus scorer: routing, polarity, type, stage and integration reads.
Spec: docs/modules/anima-animus.md; scorer: docs/modules/anima-animus-scorer.md."""
from .config import Config
from .scorer import score, snapshot

__all__ = ["Config", "score", "snapshot"]
