"""The Jyotish as-of reader, as older callers import it.

It has moved to the station, `modules/jyotish/readings.py` (docs/design/essence.md section 2.3; TC3-15): the
gather's as-of step opens each take through `descent.passage.open_take`, which calls it. The names below are
that module's, re-exported so `descent.asof.period_lists`, `containing` and `to_date` keep working.
"""
from jyotish.readings import (DHAIYA, LIST_KEYS, SADE_SATI, VIMSHOTTARI, YEAR_DAYS, containing,  # noqa: F401
                              engine_lists, has_lists, jyotish_at, period_lists, reference_date, subperiods,
                              to_date)

__all__ = ["DHAIYA", "LIST_KEYS", "SADE_SATI", "VIMSHOTTARI", "YEAR_DAYS", "containing", "engine_lists", "has_lists",
           "jyotish_at", "period_lists", "reference_date", "subperiods", "to_date"]
