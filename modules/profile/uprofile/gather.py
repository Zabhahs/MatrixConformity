"""Seam for the Tiferet relay and the Yesod gather (docs/audit/council/resolution.md 4.4).

Not implemented here. The council rules on the relay / gather layer separately; this module only
fixes where that layer plugs into the export.

export.build() assembles one block per module (the vessels), then calls

    gather(blocks, ctx) -> blocks

before the snapshot is written. `blocks` is {module: {"observation", "values", "key_meta",
"history", "extra"}}; `ctx` is a GatherContext with the as-of date, each module's station and
route, and each key's station from the axis registry. Whatever the callable returns is what the
snapshot carries. The default, `passthrough`, returns the blocks unchanged: no gating, no
merging, no routing. A gather is named on the command line with --gather package.module:function.
"""
import importlib


class GatherContext:
    def __init__(self, as_of, modules, key_station):
        self.as_of = as_of                    # YYYY-MM-DD
        self.modules = modules                # {module: {"station", "route", ...}} from the module table
        self._key_station = key_station       # callable key -> station code

    def station(self, key):
        return self._key_station(key)

    def route(self, module):
        return (self.modules.get(module) or {}).get("route")


def passthrough(blocks, ctx):
    return blocks


def load(spec):
    """'package.module:function' -> callable."""
    if not spec:
        return passthrough
    mod, _, fn = spec.partition(":")
    if not fn:
        raise ValueError("--gather wants package.module:function, got %r" % spec)
    return getattr(importlib.import_module(mod), fn)
