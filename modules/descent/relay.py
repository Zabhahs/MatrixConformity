"""The Tiferet relay: a distinct, thin step (resolution section 2.3; the letter Resh on every route).

Implemented in gather.py beside the as-of view it shares; this module is its own entry point."""
from .gather import relay_namespaces, tiferet_relay

__all__ = ["tiferet_relay", "relay_namespaces"]
