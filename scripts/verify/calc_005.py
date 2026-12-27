#!/usr/bin/env python3
"""Independent verification of calc-005 (Frenet frame of r(t)=(t,t^2,2t^3/3)
at t=1). All derivatives by finite differences; curvature and torsion each
checked two independent ways. Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(dot(a, a))


def unit(a):
    n = norm(a)
    return tuple(v / n for v in a)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-005")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    r = lambda t: (t, t * t, (2 / 3) * t ** 3)
    h = 1e-4
    t = 1.0

    def rp(u):
        a, b = r(u + h), r(u - h)
        return tuple((a[i] - b[i]) / (2 * h) for i in range(3))

    def rpp(u):
        a, m, b = r(u + h), r(u), r(u - h)
        return tuple((a[i] - 2 * m[i] + b[i]) / (h * h) for i in range(3))

    def rppp(u):
        # central third difference, exact for cubics
        return tuple((r(u + 2 * h)[i] - 2 * r(u + h)[i] + 2 * r(u - h)[i] - r(u - 2 * h)[i]) / (2 * h ** 3)
                     for i in range(3))

    v, a, j = rp(t), rpp(t), rppp(t)
    c = cross(v, a)
    T, B = unit(v), unit(c)
    N = cross(B, T)

    for lid, vec in (("l1", T), ("l2", B), ("l3", N)):
        comps = {cc["key"]: cc["value"] for cc in lv[lid]["answer"]["components"]}
        for k, val in zip("xyz", vec):
            close(f"{lid} {k}", val, comps[k])

    kappa = norm(c) / norm(v) ** 3
    close("l4 curvature (cross formula)", kappa, lv["l4"]["answer"]["value"])

    def Tu(u):
        return unit(rp(u))

    Tp = tuple((Tu(t + h)[i] - Tu(t - h)[i]) / (2 * h) for i in range(3))
    k2 = norm(Tp) / norm(v)
    close("l4 curvature (dT/ds)", k2, lv["l4"]["answer"]["value"])

    tau = dot(c, j) / dot(c, c)
    close("l5 torsion (triple product)", tau, lv["l5"]["answer"]["value"])

    def Bu(u):
        return unit(cross(rp(u), rpp(u)))

    Bp = tuple((Bu(t + h)[i] - Bu(t - h)[i]) / (2 * h) for i in range(3))
    tau2 = -dot(Bp, N) / norm(v)
    close("l5 torsion (-dB/ds . N)", tau2, lv["l5"]["answer"]["value"])

    if fails:
        print("FAIL calc-005:", fails)
        sys.exit(1)
    print("PASS calc-005: finite differences confirm T, N, B, curvature and torsion")


if __name__ == "__main__":
    main()
