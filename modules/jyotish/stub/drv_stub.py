#!/usr/bin/env python3
"""Stand-in for build/drv when build/drv has not been built (tests on a machine without g++).

Same command line and output format as drv.cpp:
  drv_stub.py EPHEPATH pos JDUT LAT LON     replays the recorded pos output of a chart in fixtures.json
  drv_stub.py EPHEPATH sat JD0 JD1 STEP     Saturn's sidereal longitude, interpolated linearly
                                            from the recorded 10-day samples
EPHEPATH is ignored. A pos request for a chart that was not recorded fails with exit 1.
"""
import json, os, sys

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures.json"), encoding="utf-8") as _f:
    FIX = json.load(_f)


def usage():
    sys.stderr.write("usage: drv_stub.py EPHEPATH pos JDUT LAT LON | drv_stub.py EPHEPATH sat JD0 JD1 STEP\n")
    return 2


def saturn(jd):
    s = FIX["sat"]; i = (jd - s["jd0"]) / s["step_days"]; k = int(i)
    if k < 0 or k + 1 >= len(s["lon"]):
        return None
    a, b = s["lon"][k], s["lon"][k + 1]
    if b - a > 180: b -= 360
    if a - b > 180: b += 360
    return (a + (b - a) * (i - k)) % 360


def main(argv):
    if len(argv) != 6 or argv[2] not in ("pos", "sat"):
        return usage()
    try:
        a3, a4, a5 = (float(v) for v in argv[3:6])
    except ValueError:
        sys.stderr.write("ERR non-numeric argument\n"); return usage()
    if argv[2] == "pos":
        for c in FIX["pos"]:
            if abs(float(c["jd"]) - a3) < 1e-5 and abs(c["lat"] - a4) < 1e-9 and abs(c["lon"] - a5) < 1e-9:
                print("\n".join(c["lines"])); return 0
        sys.stderr.write("ERR the stub has no recorded chart for JD %s at %s %s; recorded: %s\n"
                         % (argv[3], argv[4], argv[5], "; ".join(c["chart"] for c in FIX["pos"])))
        return 1
    if not a5 > 0:
        sys.stderr.write("ERR STEP must be positive\n"); return usage()
    out = []; n = 0
    while a3 + n * a5 <= a4:
        jd = a3 + n * a5; lon = saturn(jd)
        if lon is None:
            sys.stderr.write("ERR the stub has no Saturn samples at JD %.2f\n" % jd); return 1
        out.append("%.2f %.5f" % (jd, lon)); n += 1
    print("\n".join(out)); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
