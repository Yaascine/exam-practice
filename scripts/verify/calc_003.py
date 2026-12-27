#!/usr/bin/env python3
"""Independent verification of calc-003 (helix: speed, arc length, T(0),
curvature). Numerical derivatives + Simpson arc-length integral; curvature
checked two independent ways. Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"
PI = math.pi


def simpson(f, a, b, n=20000):
    if n % 2:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    return math.sqrt(sum(v * v for v in a))


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-003")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    r = lambda t: (3 * math.cos(t), 3 * math.sin(t), 4 * t)
    h = 1e-5

    def rp(t):
        a, b = r(t + h), r(t - h)
        return tuple((a[i] - b[i]) / (2 * h) for i in range(3))

    def rpp(t):
        a, m, b = r(t + h), r(t), r(t - h)
        return tuple((a[i] - 2 * m[i] + b[i]) / (h * h) for i in range(3))

    speed = lambda t: norm(rp(t))
    for t in (0.3, 1.1, 2.5):
        close(f"l1 speed at t={t}", speed(t), lv["l1"]["answer"]["value"])

    L = simpson(speed, 0, 2 * PI)
    close("l2 arc length", L, lv["l2"]["answer"]["value"])

    v0 = rp(0.0)
    T0 = tuple(v / norm(v0) for v in v0)
    comps = {c["key"]: c["value"] for c in lv["l3"]["answer"]["components"]}
    for k, v in zip("xyz", T0):
        close(f"l3 T(0) {k}", v, comps[k], tol=1e-6)

    # curvature method 1: |r' x r''| / |r'|^3
    t = 0.7
    c = cross(rp(t), rpp(t))
    k1 = norm(c) / norm(rp(t)) ** 3
    # curvature method 2: |dT/dt| / |r'|
    def T(u):
        v = rp(u)
        return tuple(x / norm(v) for x in v)

    Tp = tuple((T(t + h)[i] - T(t - h)[i]) / (2 * h) for i in range(3))
    k2 = norm(Tp) / norm(rp(t))
    close("l4 curvature (cross formula)", k1, lv["l4"]["answer"]["value"])
    close("l4 curvature (dT/ds)", k2, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL calc-003:", fails)
        sys.exit(1)
    print("PASS calc-003: numerical speed/length/tangent/curvature confirm stored answers")


if __name__ == "__main__":
    main()
