#!/usr/bin/env python3
"""Stand-in for build/drv_bab when it has not been built (tests on a machine without g++).

Same command line as drv_bab.cpp:  drv_stub.py EPHEPATH COMMAND ARGS... [moshier]
It replays the output recorded from a real build in fixtures.json, keyed by the exact arguments after
EPHEPATH. A call that was not recorded fails with exit 1.

Recording: with BAB_RECORD_DRV=<path to build/drv_bab> in the environment, each call is passed to that
driver (with the .se1 files of BAB_RECORD_EPHE, default modules/astrofait) and its output is stored in
fixtures.json, replacing any earlier record of the same call. Running tests/test_babylonian.py this way
records every call the tests make (see its docstring).
"""
import json, os, subprocess, sys

FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures.json")


def load():
    try:
        with open(FIX, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"calls": []}


def main(argv):
    if len(argv) < 4:
        sys.stderr.write("usage: drv_stub.py EPHEPATH COMMAND ARGS... [moshier]\n"); return 2
    key = argv[2:]
    real = os.environ.get("BAB_RECORD_DRV")
    if real:
        ephe = os.environ.get("BAB_RECORD_EPHE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "astrofait")
        p = subprocess.run([real, ephe, *key], capture_output=True, text=True)
        if p.returncode:
            sys.stderr.write(p.stderr); return p.returncode
        fx = load()
        fx["_about"] = ("Recorded output of build/drv_bab (AstroFAIT Swiss Ephemeris sources, .se1 files) for the "
                        "stub driver drv_stub.py: calls[].args are the arguments after EPHEPATH, calls[].out the "
                        "parsed JSON the driver printed. Re-record: see the docstring of tests/test_babylonian.py.")
        fx["calls"] = [c for c in fx["calls"] if c["args"] != key] + [{"args": key, "out": json.loads(p.stdout)}]
        with open(FIX, "w", encoding="utf-8") as f:
            json.dump(fx, f, separators=(",", ":"))
            f.write("\n")
        sys.stdout.write(p.stdout); return 0
    for c in load()["calls"]:
        if c["args"] == key:
            print(json.dumps(c["out"], separators=(",", ":"))); return 0
    sys.stderr.write("ERR the stub has no recorded call for: %s\n" % " ".join(key))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
