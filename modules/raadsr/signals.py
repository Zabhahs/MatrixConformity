"""RAADS-R readings on a 0-1 footing, computed at Gevurah from RAADS-R's own values (docs/modules/raads-r.md,
Profile dimensions). Borderline (Tiferet) reads `raadsr.autistic_overlap` from the profile as its autistic-
overlap signal (docs/modules/borderline.md section 7; docs/VISION.md, sixteenth statement)."""
from . import key

OVERLAP_FROM = ("raadsr.social_relatedness", "raadsr.sensory_motor")
RANGES = {"raadsr.autistic_overlap": (0.0, 1.0, None)}  # (min, max, items)


def _clamp(x):
    return max(0.0, min(1.0, x))


def cut_scaled(x, k):
    """0.5 at the published cut point of key k, linear on each side up to its maximum (proposed)."""
    if not isinstance(x, (int, float)) or isinstance(x, bool):
        return None
    cut, mx = key.CUT[k], key.MAX[k]
    if x < cut:
        return _clamp(0.5 * x / cut)
    return _clamp(0.5 + 0.5 * (x - cut) / (mx - cut))


def autistic_overlap(social_relatedness, sensory_motor):
    parts = [p for p in (cut_scaled(social_relatedness, OVERLAP_FROM[0]), cut_scaled(sensory_motor, OVERLAP_FROM[1]))
             if p is not None]
    return sum(parts) / len(parts) if parts else None


def readings(vals):
    """{raadsr.autistic_overlap: value}: the one 0-1 reading Borderline's coordinate reads. Whether a scale is
    at its published cut is not stored (a banding of the scale's own value; docs/VISION.md, nineteenth
    statement): a reader compares the score with raadsr.key.CUT itself."""
    out = {}
    ao = autistic_overlap(vals.get(OVERLAP_FROM[0]), vals.get(OVERLAP_FROM[1]))
    if ao is not None:
        out["raadsr.autistic_overlap"] = round(ao, 4)
    return out
