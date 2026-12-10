"""Visualizer resolver: a profile snapshot -> scene.json (docs/visualizer/resolver.md).

    from visualizer.resolver import resolve
    scene = resolve(snapshot, as_of="2026-12-10")

Run with modules/ on sys.path (the descent package imports structure.audit).
"""
from .resolve import dumps, load_maps, resolve, validate_scene  # noqa: F401
