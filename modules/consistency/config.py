"""Tuning values for the consistency module. Each is listed in docs/modules/consistency.md
(tuning table) with its file:line; change a value here and the table's "current value"."""

# Divergence threshold per relation: a compared group is flagged when its magnitude
# (max - min of its members' values on the common 0-1 footing) is >= the threshold.
THRESHOLD_IDENTICAL = 0.5
THRESHOLD_NEAR_IDENTICAL = 0.5
THRESHOLD_OPPOSITE_POLE = 0.5
THRESHOLD_SAME_CONSTRUCT = 0.67
THRESHOLD_SCALE = 0.5

# Weight of each relation in consistency.score.* and consistency.severity.
WEIGHT_IDENTICAL = 1.0
WEIGHT_NEAR_IDENTICAL = 1.0
WEIGHT_OPPOSITE_POLE = 1.0
WEIGHT_SAME_CONSTRUCT = 0.5
WEIGHT_SCALE = 0.5

# Scale-level sides: fraction of the side's items that must be answered for it to be compared.
SCALE_MIN_ANSWERED = 0.8

# RAADS-R answers carry a time frame. A footing gives each option a 0-1 value in the
# direction of the statement's wording ("true" = 1). "now" is the default for comparisons
# with present-tense items; "scored" follows the sheet's 3/2/1/0 symptom coding.
RAADS_FOOTINGS = {
    "now": {"now_and_young": 1.0, "only_now": 1.0, "only_young": 0.0, "never": 0.0},
    "lifetime": {"now_and_young": 1.0, "only_now": 1.0, "only_young": 1.0, "never": 0.0},
    "young": {"now_and_young": 1.0, "only_now": 0.0, "only_young": 1.0, "never": 0.0},
    "both": {"now_and_young": 1.0, "only_now": 0.5, "only_young": 0.5, "never": 0.0},
    "scored": {"now_and_young": 1.0, "only_now": 2 / 3, "only_young": 1 / 3, "never": 0.0},
}
# Footing used for a RAADS-R member when the group does not set one, chosen from the time
# frame of the other members' items (registry time_frame); anything else uses "now".
RAADS_FOOTING_BY_PARTNER_TIME = {"school years / growing up": "young", "growing up and now": "both"}
# ask_once: the RAADS-R option written for a derived "true" under each footing.
RAADS_DERIVE_TRUE = {"now": "only_now", "lifetime": "now_and_young", "young": "only_young", "both": "now_and_young"}

# Two answers further apart than this many days are reported with interval_days so a
# reader can tell change over time from inconsistency (no effect on flagging).
LONG_INTERVAL_DAYS = 90

# Rounding of reported magnitudes and scores.
DECIMALS = 4

THRESHOLDS = {
    "identical": THRESHOLD_IDENTICAL,
    "near-identical": THRESHOLD_NEAR_IDENTICAL,
    "opposite pole": THRESHOLD_OPPOSITE_POLE,
    "same construct": THRESHOLD_SAME_CONSTRUCT,
    "scale": THRESHOLD_SCALE,
}
WEIGHTS = {
    "identical": WEIGHT_IDENTICAL,
    "near-identical": WEIGHT_NEAR_IDENTICAL,
    "opposite pole": WEIGHT_OPPOSITE_POLE,
    "same construct": WEIGHT_SAME_CONSTRUCT,
    "scale": WEIGHT_SCALE,
}
