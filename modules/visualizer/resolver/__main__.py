"""python -m visualizer.resolver resolve --profile snapshot.json [--as-of D] [--previous scene.json]
                                     [--emotion NAME|JSON] [--armillary sphere.json]
                                     [--observer LAT,LON[,TZ]] [-o scene.json] [--validate]"""
import argparse
import json
import sys

from .resolve import dumps, resolve, validate_scene


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m visualizer.resolver")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve", help="resolve a profile snapshot to a scene")
    r.add_argument("--profile", required=True, help="profile.schema.json snapshot (uprofile export)")
    r.add_argument("--as-of", dest="as_of", default=None, help="as-of date (default: the snapshot's)")
    r.add_argument("--previous", default=None, help="the previous scene, for clarity.delta")
    r.add_argument("--emotion", default=None,
                   help="motion.emotion.input: a name from motion.json tables.emotions or mixed_states, "
                        "or JSON (a list of {name, weight} or {v, a, d})")
    r.add_argument("--armillary", default=None,
                   help="the subject's chart sphere for scene.armillary (visualizer/astrofait/chart_sphere.py output; "
                        "default: null)")
    r.add_argument("--observer", default=None, metavar="LAT,LON[,TZ]",
                   help="sky.observer in place of the profile's birth place, e.g. 47.6,-122.3,America/Los_Angeles")
    r.add_argument("-o", "--out", default=None, help="write here (default stdout)")
    r.add_argument("--validate", action="store_true", help="validate against scene.schema.json")
    v = sub.add_parser("validate", help="validate a scene against scene.schema.json")
    v.add_argument("scene")
    a = ap.parse_args(argv)
    if a.cmd == "validate":
        with open(a.scene, encoding="utf-8") as f:
            validate_scene(json.load(f))
        print("valid")
        return 0
    with open(a.profile, encoding="utf-8") as f:
        snap = json.load(f)
    prev = None
    if a.previous:
        with open(a.previous, encoding="utf-8") as f:
            prev = json.load(f)
    emo = a.emotion
    if emo and emo.strip()[:1] in "[{":
        emo = json.loads(emo)
    arm = None
    if a.armillary:
        with open(a.armillary, encoding="utf-8") as f:
            arm = json.load(f)
    obs = None
    if a.observer:
        parts = [x.strip() for x in a.observer.split(",")]
        if len(parts) not in (2, 3):
            ap.error("--observer: LAT,LON or LAT,LON,TZ")
        try:
            obs = {"lat": float(parts[0]), "lon": float(parts[1]), "tz": parts[2] if len(parts) == 3 else None}
        except ValueError:
            ap.error("--observer: LAT and LON are numbers")
    scene = resolve(snap, as_of=a.as_of, previous_scene=prev, emotion=emo, validate=a.validate, armillary=arm,
                    observer=obs)
    text = dumps(scene) + "\n"
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
