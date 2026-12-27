#!/usr/bin/env python3
"""Independent verification of calc-014 (Green's theorem on the unit square,
F=(x^2-y, x+y^2)). Computes BOTH sides independently: the double integral of
Q_x-P_y (finite-difference partials) and the direct four-edge line integral.
Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"


def simpson(f, a, b, n=2000):
    if n % 2:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-014")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    P = lambda x, y: x * x - y
    Q = lambda x, y: x + y * y
    h = 1e-5

    def Qx(x, y):
        return (Q(x + h, y) - Q(x - h, y)) / (2 * h)

    def Py(x, y):
        return (P(x, y + h) - P(x, y - h)) / (2 * h)

    close("l1 Q_x - P_y", Qx(0.5, 0.5) - Py(0.5, 0.5), lv["l1"]["answer"]["value"])

    # Green side: double integral of the (constant) integrand
    green = simpson(lambda x: simpson(lambda y: Qx(x, y) - Py(x, y), 0, 1), 0, 1)
    close("l2 Green side", green, lv["l2"]["answer"]["value"])

    # direct side: four edges, counterclockwise
    edges = [
        lambda t: (t, 0.0),        # bottom
        lambda t: (1.0, t),        # right
        lambda t: (1.0 - t, 1.0),  # top
        lambda t: (0.0, 1.0 - t),  # left
    ]
    hd = 1e-6

    def edge_integral(r):
        def integrand(t):
            a, b = r(t + hd), r(t - hd)
            v = ((a[0] - b[0]) / (2 * hd), (a[1] - b[1]) / (2 * hd))
            x, y = r(t)
            return P(x, y) * v[0] + Q(x, y) * v[1]
        return simpson(integrand, 0, 1)

    parts = [edge_integral(r) for r in edges]
    direct = sum(parts)
    close("l3 direct four-edge sum", direct, lv["l3"]["answer"]["value"])
    close("l4 bottom edge", parts[0], lv["l4"]["answer"]["value"])
    close("theorem equality", green, direct, tol=1e-5)

    if fails:
        print("FAIL calc-014:", fails)
        sys.exit(1)
    print("PASS calc-014: both sides of Green's theorem computed independently and agree")


if __name__ == "__main__":
    main()
