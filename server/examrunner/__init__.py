"""Exam runner backend: an HTTP API over the exam definitions, the consistency planner, the scorers,
the Universal Profile store, the insights engine and the write-up engine. See docs/modules/server.md.

The repository's modules are imported from modules/ (and modules/profile for the `uprofile` store);
this package puts both on sys.path.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MODULES = os.path.join(REPO, "modules")
for _p in (MODULES, os.path.join(MODULES, "profile")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

__version__ = "1"
