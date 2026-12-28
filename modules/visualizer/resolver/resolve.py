"""The resolver: profile -> scene.json (docs/visualizer/clarity-and-scene.md section 6).

    letters (symbol binding) -> Da'at (clarity main phase) -> descend() (relay + Yesod gather)
    -> sky -> metal -> form -> motion -> familiar -> clarity compose -> style

The first three steps are `gather()`, which the insights and the write-up call too: every output reads
the same clarity.* (one fidelity formula, Da'at's) and the same symbol.active.

Every profile value the passes read comes from the gather returned by modules/descent descend();
the Da'at step reads the as-of view (the vessel metadata it measures) and nothing else.
"""
import mclog
import copy
import hashlib
import json
import os

from descent.gather import as_of_view, descend, load_tree
from structure.spheres import scene_tree

from . import clarity, engine, familiar, form, metal, motion, sky, style
from .binder import bind, load_lexicon
from . import garden as garden_layer
from .fidelity import Daat

HERE = os.path.dirname(os.path.abspath(__file__))
VIS = os.path.dirname(HERE)
MAPS_DIR = os.path.join(VIS, "maps")
SCHEMA = os.path.join(VIS, "schema", "scene.schema.json")
MAP_FILES = {"clarity": "clarity.json", "sky": "skybox.json", "metal": "metals.json", "form": "forms.json",
             "motion": "motion.json", "familiar": "familiar.json", "style": "style.json"}


def scorer_tables(clarity_map):
    """Fill the clarity tables' QCAE and RAADS-R ranges and the RAADS-R cut points from the scorers
    that define them (qcae/scoring.py RANGES, raadsr/key.py MAX and CUT), so the map holds no second
    copy (docs/audit/data-chain/review.md 12). Idempotent; returns the map."""
    from qcae import scoring as qcae_scoring
    from raadsr import key as raadsr_key
    t = clarity_map["tables"]
    kr = t.setdefault("key_ranges", {})
    for k, (lo, hi) in qcae_scoring.RANGES.items():
        kr[k] = [lo, hi]
    for k in raadsr_key.KEYS:
        lo, hi, _ = raadsr_key.score_range(k)
        kr[k] = [lo, hi]
    # the readings that left extra and the 0-1 readings each home module computes (docs/VISION.md, fifteenth
    # and sixteenth statements), from the module that defines them, as the insights engine reads them
    from anima_animus import scorer as aa_scorer
    from pas import signals as pas_signals
    from qcae import signals as qcae_signals
    from raadsr import signals as raadsr_signals
    for m in (pas_signals, qcae_signals, raadsr_signals, aa_scorer):
        for k, (lo, hi, _) in m.RANGES.items():
            kr[k] = [lo, hi]
    cp = t.setdefault("cut_points", {})
    cp.update(raadsr_key.CUT)
    return clarity_map


def load_maps(path=MAPS_DIR):
    out, hashes = {}, {}
    for ns, fn in MAP_FILES.items():
        p = os.path.join(path, fn)
        with open(p, "rb") as f:
            raw = f.read()
        m = json.loads(raw.decode("utf-8"))
        m["_file"] = "modules/visualizer/maps/" + fn
        out[ns] = m
        hashes[m["_file"]] = hashlib.sha256(raw).hexdigest()
    scorer_tables(out["clarity"])
    return out, hashes


class _NoGather:
    """Da'at runs before the gather exists: it reads no gathered key."""
    keys = {}
    measure = {}
    as_of = None

    def get(self, key, default=None):
        return default

    def has(self, key):
        return False

    def route(self, key):
        return None


def symbols_out(active, lexicon_index):
    out = []
    for a in active or []:
        e = dict(a)
        vals = (lexicon_index.get(a["id"]) or {}).get("values")
        if vals:
            e["values"] = vals
        out.append(e)
    return out


def _observer(obs):
    """{lat, lon, tz?} given by the caller, checked."""
    if obs is None:
        return None
    try:
        lat, lon = float(obs["lat"]), float(obs["lon"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("observer: {lat, lon, tz?} with numeric lat and lon")
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("observer: lat or lon out of range")
    tz = obs.get("tz")
    return {"lat": lat, "lon": lon, "tz": str(tz) if tz else None}


_DEFAULTS = {}


def _default_maps_and_lexicon():
    if not _DEFAULTS:
        _DEFAULTS["maps"], _DEFAULTS["hashes"] = load_maps()
        _DEFAULTS["lexicon"] = load_lexicon()
    return _DEFAULTS["maps"], _DEFAULTS["hashes"], _DEFAULTS["lexicon"]


def daat_phase(snapshot, as_of=None, maps=None, lexicon=None, previous_scene=None):
    """letters (symbol binding) then Da'at (the clarity main phase), once, for every output.

    -> {"view", "active", "bind_unresolved", "daat", "pre", "flat"}: `flat` is Da'at's clarity.* keys as the
    relay forwards them and `active` is symbol.active; both go into descend(), so the scene, the insights
    and the write-up read one fidelity, one set of gates and one set of letters
    (docs/audit/data-chain/review.md 10)."""
    if maps is None or lexicon is None:
        dmaps, _, dlex = _default_maps_and_lexicon()
        maps = dmaps if maps is None else maps
        lexicon = dlex if lexicon is None else lexicon
    lex_index = {e["id"]: e for e in lexicon}
    ct = scorer_tables(maps["clarity"])["tables"]
    view = as_of_view(snapshot, as_of)
    # letters: symbol binding (borderline.flags.* is never read)
    active, bind_unresolved = mclog.call("resolver.bind", bind, view, lexicon, ct["key_ranges"], ct["bands"])
    # Da'at: the clarity main phase
    daat = Daat(view, maps["clarity"], lex_index, active)
    pre = engine.Context(_NoGather(), maps, previous=previous_scene or {}, daat=daat, lexicon=lexicon)
    mclog.call("resolver.clarity_main", clarity.run_main, pre, daat, _after=lambda: pre.scene.get("clarity"))
    return {"view": view, "active": active, "bind_unresolved": bind_unresolved, "daat": daat, "pre": pre,
            "flat": clarity.daat_keys(pre.scene["clarity"])}


def gather(snapshot, as_of=None, maps=None, lexicon=None, tree=None):
    """The one gather every output reads (the scene, the insights, the write-up): letters -> Da'at ->
    descend(), carrying Da'at's clarity.* (fidelity per module, gates) and symbol.active."""
    p = daat_phase(snapshot, as_of, maps, lexicon)
    # one opening per descent (docs/design/essence.md section 2.2): the view daat_phase() opened is the one
    # the relay and the gather read
    return descend(p["view"], tree=tree or load_tree(), lexicon=lexicon, as_of=as_of, daat=p["flat"],
                   bind=lambda v, l: p["active"])


@mclog.traced("resolver.resolve")
def resolve(snapshot, as_of=None, previous_scene=None, emotion=None, maps=None, lexicon=None, tree=None,
            validate=False, armillary=None, observer=None, garden=None):
    """-> scene dict. `snapshot`: a profile.schema.json document (uprofile Store.snapshot).

    armillary: the subject's chart sphere (visualizer/astrofait/chart_sphere.py), which the resolver does not
    compute: it needs Astrolog, which the server runs (GET /api/me/scene); null when not given.
    observer: {lat, lon, tz} for sky.observer, in place of the profile's birth place.
    garden: {seed, days, streak}, the login days (resolver/garden.py); scene.garden is there only when given."""
    observer = _observer(observer)
    if maps is None:
        maps, hashes = load_maps()
    else:
        hashes = {}
    lexicon = lexicon if lexicon is not None else load_lexicon()
    lex_index = {e["id"]: e for e in lexicon}
    tree = tree or load_tree()

    # 1-2. letters (symbol binding) and Da'at (the clarity main phase): the same step every output's gather runs
    p = daat_phase(snapshot, as_of, maps, lexicon, previous_scene)
    active, bind_unresolved, daat, pre, flat = p["active"], p["bind_unresolved"], p["daat"], p["pre"], p["flat"]

    # 3. relay and gather
    g = mclog.call("resolver.descend", descend, p["view"], tree=tree, lexicon=lexicon, as_of=as_of, daat=flat,
                   bind=lambda v, l: active)

    # 4. the passes
    ctx = engine.Context(g, maps, previous=previous_scene or {}, daat=daat, lexicon=lexicon)
    ctx.scene["clarity"] = copy.deepcopy(pre.scene["clarity"])
    ctx.explain.update(pre.explain)
    ctx.unresolved.extend(pre.unresolved)
    ctx.observer = observer
    mclog.call("resolver.sky", sky.run, ctx, _after=lambda: ctx.scene.get("sky"))
    mclog.call("resolver.metal", metal.run, ctx, _after=lambda: ctx.scene.get("metal"))
    mclog.call("resolver.form", form.run, ctx, _after=lambda: ctx.scene.get("form"))
    mclog.call("resolver.motion", motion.run, ctx, emotion=emotion, _after=lambda: ctx.scene.get("motion"))
    mclog.call("resolver.familiar", familiar.run, ctx, _after=lambda: ctx.scene.get("familiar"))
    mclog.call("resolver.clarity_compose", clarity.run_compose, ctx, _after=lambda: ctx.scene.get("clarity"))
    mclog.call("resolver.style", style.run, ctx, _after=lambda: ctx.scene.get("style"))

    scene = {"schema_version": "1", "snapshot_id": g.snapshot_id or "unknown", "as_of": g.as_of}
    prev_id = (previous_scene or {}).get("snapshot_id")
    if prev_id:
        scene["previous_snapshot_id"] = prev_id
    scene["maps"] = hashes
    for ns in ("sky", "metal", "form", "motion", "style", "clarity", "familiar"):
        scene[ns] = ctx.scene[ns]
    scene["armillary"] = armillary
    if garden is not None:
        scene["garden"] = garden_layer.build(garden)
    op = g.get("anima_animus.figure.operative")
    scene["tree"] = scene_tree(tree, maps["clarity"], p["view"]["blocks"], scene["clarity"])
    # decision S3: the familiar beside the soul, and the figure itself when the form is the anima / animus
    scene["tree"]["figure"] = None if not op else {
        "name": op, "familiar": bool(scene["familiar"].get("present")),
        "form": scene["form"].get("primary") in ("anima_figure", "animus_figure", "syzygy"), "opens": "yesod"}
    scene["explain"] = ctx.explain
    scene["symbols"] = symbols_out(active, lex_index)
    unres = list(bind_unresolved) + list(ctx.unresolved)
    for u in g.unresolved or []:
        unres.append({"where": u.get("where"), "expression": u.get("key"), "reason": u.get("reason")})
    scene["unresolved"] = unres
    scene = engine._json_safe(scene)
    if validate:
        validate_scene(scene)
    return scene


def validate_scene(scene, schema_path=SCHEMA):
    import jsonschema
    with open(schema_path, encoding="utf-8") as f:
        schema = json.load(f)
    jsonschema.validate(scene, schema)
    return True


def dumps(scene):
    """Indented, sorted JSON; the armillary's line set (thousands of vertices) stays on one line."""
    arm = scene.get("armillary") if isinstance(scene, dict) else None
    if not arm:
        return json.dumps(scene, indent=1, sort_keys=True, ensure_ascii=False)
    mark = "\u0001armillary-%s\u0001" % hashlib.sha256(json.dumps(arm, sort_keys=True).encode()).hexdigest()[:16]
    text = json.dumps(dict(scene, armillary=mark), indent=1, sort_keys=True, ensure_ascii=False)
    return text.replace(json.dumps(mark, ensure_ascii=False),
                        json.dumps(arm, sort_keys=True, ensure_ascii=False, separators=(",", ":")), 1)
