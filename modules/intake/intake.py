#!/usr/bin/env python3
"""Script entry point: python3 modules/intake/intake.py <subcommand> ...  (same as python3 -m intake)."""
import os
import sys

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    # run as a script: make the package importable as `intake` instead of this file
    sys.path = [p for p in sys.path if os.path.abspath(p or ".") != here]
    sys.path.insert(0, os.path.dirname(here))
    sys.modules.pop("intake", None)
    from intake.cli import main
    raise SystemExit(main())
