"""The feeds that descend to Tiferet (docs/modules/borderline.md section 7; docs/VISION.md, seventeenth
statement): PAS (Binah, path Yod), RAADS-R (Gevurah, Nun), QCAE (Chesed, Lamed) and Jyotish (Chokhmah,
Chet). SOI-R (Netzach) and Anima / Animus (Yesod) lie below Tiferet and are not feeds: what they say
beside Borderline is said after the gather, by the insights.

Each feed reads its source module's keys. Per scoring run a feed is `on` (the source value), `fixed` (a
stated value) or `off` (not applied). Feeds enter the coordinate only: no Borderline reading from its own
questions is altered by them. The signals (0-1) are the source modules' own keys (pas.stress, ...).
"""

FEED_IDS = (
    "pas.contact", "pas.compensation", "pas.digit_symbol", "pas.regression",
    "raadsr.social_relatedness", "raadsr.sensory_motor",
    "qcae.contagion_vs_perspective",
    "jyotish.dasha", "jyotish.sade_sati",
)
# Feeds of the earlier declaration that rise to Tiferet from below; removed (seventeenth statement). A stored
# take that still carries their switches loads; the switches are ignored at read.
REMOVED = ("soir.behavior", "soir.desire_behavior_gap", "anima_animus.projection", "anima_animus.stage")

# Feeds recorded on every observation but not applied to any score: timing windows, with no 0-1 reading.
RECORDED_ONLY = ("jyotish.dasha", "jyotish.sade_sati")

STATES = ("on", "fixed", "off")
DIMS = ("ei", "rf", "au")

from pas import signals as pas_signals  # noqa: E402  (each signal is its home module's reading)
from qcae import signals as qcae_signals  # noqa: E402
from raadsr import signals as raadsr_signals  # noqa: E402

# Signal -> (home key, the feeds it is made from). With every one of its feeds on, the signal is the home
# module's key, read from the profile like any other consumer reads it; with a feed fixed, the home module's
# function is applied to the stated value (docs/VISION.md, sixteenth statement).
HOME = {
    "pas_contact_instability": ("pas.contact_instability", ("pas.contact",)),
    "pas_repression": ("pas.repression", ("pas.compensation",)),
    "pas_episodic": ("pas.episodic", ("pas.digit_symbol",)),
    "pas_regression": ("pas.regression", ("pas.regression",)),
    "pas_stress": ("pas.stress", ("pas.contact", "pas.compensation", "pas.digit_symbol", "pas.regression")),
    "autistic_overlap": ("raadsr.autistic_overlap", ("raadsr.social_relatedness", "raadsr.sensory_motor")),
    "qcae_signature": ("qcae.contagion_vs_perspective", ("qcae.contagion_vs_perspective",)),
}


class FeedError(ValueError):
    pass


def flatten(snapshot):
    """Return (flat values {key: value}, observations {module: observation}).

    Accepts a visualizer profile snapshot ({"modules": {m: {"observation", "values"}}}) or a flat
    object of profile keys."""
    if not snapshot:
        return {}, {}
    if "modules" not in snapshot:
        return dict(snapshot), {}
    vals, obs = {}, {}
    for m, block in snapshot["modules"].items():
        if isinstance(block, dict):
            vals.update(block.get("values") or {})
            if isinstance(block.get("observation"), dict):
                obs[m] = block["observation"]
    return vals, obs


def _pick(vals, mapping):
    out = {k: vals[src] for k, src in mapping.items() if src in vals}
    return out or None


def source_value(feed_id, vals, params):
    """The feed's value from its source module, in source units, or None. Used for the run's record and
    for a fixed feed's arithmetic; nothing of it is stored under borderline.* (docs/VISION.md, sixteenth
    statement: "drop copied feeds")."""
    if feed_id == "pas.contact":
        return pas_signals.contact_value(vals)
    if feed_id == "pas.compensation":
        return pas_signals.compensation_value(vals)
    if feed_id == "pas.digit_symbol":
        return vals.get("pas.digit_symbol")
    if feed_id == "pas.regression":
        return pas_signals.regression_value(vals)
    if feed_id in ("raadsr.social_relatedness", "raadsr.sensory_motor"):
        return vals.get(feed_id)
    if feed_id == "qcae.contagion_vs_perspective":
        return qcae_signals.feed_value(vals)
    if feed_id == "jyotish.dasha":
        return _pick(vals, {k: "jyotish." + k for k in ("mahadasha", "antardasha", "pratyantardasha")})
    if feed_id == "jyotish.sade_sati":
        return vals.get("jyotish.sade_sati_phase")
    raise FeedError("unknown feed %r" % feed_id)


def resolve(snapshot, overrides, params):
    """Return {feed_id: {"state", "value"}} and the source observations."""
    vals, obs = flatten(snapshot)
    overrides = overrides or {}
    for fid in overrides:
        if fid not in FEED_IDS:
            raise FeedError("unknown feed %r (known: %s)" % (fid, ", ".join(FEED_IDS)))
    out = {}
    for fid in FEED_IDS:
        o = overrides.get(fid, {})
        if isinstance(o, str):
            o = {"state": o}
        state = o.get("state", "on")
        if state not in STATES:
            raise FeedError("feed %s: state must be one of %s" % (fid, STATES))
        if state == "on":
            value = source_value(fid, vals, params)
        elif state == "fixed":
            if "value" not in o:
                raise FeedError("feed %s is fixed but has no value" % fid)
            value = o["value"]
        else:
            value = None
        out[fid] = {"state": state, "value": value}
    return out, obs


# ---- signals (0-1) ---------------------------------------------------------------------------

def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def computed(feeds, obs):
    """{signal name: 0-1 or None}: the home modules' functions applied to the feed values, unrounded, for the signals that
    cannot be read as their home key: those with a feed not on (a feed fixed to a stated value, or off). A signal whose feeds
    are all on is its home module's key, which Tiferet's intake finds in the document opened at the finish (M2)."""
    val = {fid: (f["value"] if f["state"] != "off" else None) for fid, f in feeds.items()}
    s = {}
    p = pas_signals.from_feed_values(val["pas.contact"], val["pas.compensation"], val["pas.digit_symbol"],
                                     val["pas.regression"])
    for k in ("contact_instability", "repression", "episodic", "regression", "stress"):
        if p[k] is not None or k == "stress" or (k == "contact_instability" and isinstance(val["pas.contact"], dict)) \
                or (k == "repression" and isinstance(val["pas.compensation"], dict)):
            s["pas_" + k] = p[k]
    s["autistic_overlap"] = raadsr_signals.autistic_overlap(val["raadsr.social_relatedness"], val["raadsr.sensory_motor"])
    if isinstance(val["qcae.contagion_vs_perspective"], dict):
        s["qcae_signature"] = qcae_signals.contagion_vs_perspective(val["qcae.contagion_vs_perspective"])
    return {name: x for name, x in s.items() if not _all_on(feeds, name)}


def _all_on(feeds, name):
    """Whether every feed the signal is made from is on."""
    return all(feeds[f]["state"] == "on" for f in HOME[name][1]) if name in HOME else False


def signals(feeds, obs, params, vals=None):
    """Return {signal name: 0-1 or None}. A signal whose feeds are all on is its home module's key in the
    profile (vals); otherwise (a fixed feed, or no key in an older take) the home module's function on the
    feed values."""
    vals = vals or {}
    s = computed(feeds, obs)
    for name, (key, fids) in HOME.items():
        if _all_on(feeds, name) and _num(vals.get(key)):
            s[name] = vals[key]
    return {k: (round(x, 4) if isinstance(x, float) else x) for k, x in s.items()}
