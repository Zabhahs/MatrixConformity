"""The resolver: profile -> scene.json (docs/visualizer/clarity-and-scene.md section 6).

    letters (symbol binding) -> Da'at (clarity main phase) -> descend() (relay + Yesod gather)
    -> sky -> metal -> form -> motion -> familiar -> clarity compose -> style

Every profile value the passes read comes from the gather returned by modules/descent descend();
the Da'at step reads the as-of view (the vessel metadata it measures) and nothing else.
"""
import mclog
import copy
import hashlib
import json
import os

from descent.gather import as_of_view, descend, load_tree

from . import clarity, engine, familiar, form, metal, motion, sky, style
from .binder import bind, load_lexicon
from .fidelity import Daat

HERE = os.path.dirname(os.path.abspath(__file__))
VIS = os.path.dirname(HERE)
MAPS_DIR = os.path.join(VIS, "maps")
SCHEMA = os.path.join(VIS, "schema", "scene.schema.json")
MAP_FILES = {"clarity": "clarity.json", "sky": "skybox.json", "metal": "metals.json", "form": "forms.json",
             "motion": "motion.json", "familiar": "familiar.json", "style": "style.json"}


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


@mclog.traced("resolver.resolve")
def resolve(snapshot, as_of=None, previous_scene=None, emotion=None, maps=None, lexicon=None, tree=None,
            validate=False):
    """-> scene dict. `snapshot`: a profile.schema.json document (uprofile Store.snapshot)."""
    if maps is None:
        maps, hashes = load_maps()
    else:
        hashes = {}
    lexicon = lexicon if lexicon is not None else load_lexicon()
    lex_index = {e["id"]: e for e in lexicon}
    tree = tree or load_tree()
    ct = maps["clarity"]["tables"]
    view = as_of_view(snapshot, as_of)

    # 1. letters: symbol binding (borderline.flags.* is never read)
    active, bind_unresolved = mclog.call("resolver.bind", bind, view, lexicon, ct["key_ranges"], ct["bands"])

    # 2. Da'at: the clarity main phase
    daat = Daat(view, maps["clarity"], lex_index, active)
    pre = engine.Context(_NoGather(), maps, previous=previous_scene or {}, daat=daat, lexicon=lexicon)
    mclog.call("resolver.clarity_main", clarity.run_main, pre, daat, _after=lambda: pre.scene.get("clarity"))
    flat = clarity.daat_keys(pre.scene["clarity"])

    # 3. relay and gather
    g = mclog.call("resolver.descend", descend, snapshot, tree=tree, lexicon=lexicon, as_of=as_of, daat=flat, bind=lambda v, l: active)

    # 4. the passes
    ctx = engine.Context(g, maps, previous=previous_scene or {}, daat=daat, lexicon=lexicon)
    ctx.scene["clarity"] = copy.deepcopy(pre.scene["clarity"])
    ctx.explain.update(pre.explain)
    ctx.unresolved.extend(pre.unresolved)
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
    return json.dumps(scene, indent=1, sort_keys=True, ensure_ascii=False)
