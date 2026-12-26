"""What every scorer's observation shares: the clock and the source factors.

Used like mclog, with modules/ on sys.path: `import mcobs`.
"""
import json
import os
from datetime import datetime, timezone

_CLARITY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "visualizer", "maps", "clarity.json")

with open(_CLARITY, encoding="utf-8") as _f:
    # Da'at's table (maps/clarity.json tables.source_factor), the one place the factors are set
    SOURCE_FACTOR = json.load(_f)["tables"]["source_factor"]


def now_iso():
    """The current UTC time to the second, as 2026-12-10T09:30:00Z."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
