#!/usr/bin/env python3
"""Independent verification of calc-004 (curvature of y=x^3 at x=1).
Finite-difference derivatives; curvature checked via the graph formula and
independently via the parametric cross-product formula. Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-004")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    y = lambda x: x ** 3
    h = 1e-5
    yp = (y(1 + h) - y(1 - h)) / (2 * h)
    ypp = (y(1 + h) - 2 * y(1) + y(1 - h)) / (h * h)
    close("l1 y'(1)", yp, lv["l1"]["answer"]["value"])
    close("l2 y''(1)", ypp, lv["l2"]["answer"]["value"])

    kappa = abs(ypp) / (1 + yp * yp) ** 1.5
    close("l3 curvature (graph formula)", kappa, lv["l3"]["answer"]["value"])

    # independent parametric check: r(t) = (t, t^3)
    r = lambda t: (t, t ** 3)

    def d1(t):
        a, b = r(t + h), r(t - h)
        return tuple((a[i] - b[i]) / (2 * h) for i in range(2))

    def d2(t):
        a, m, b = r(t + h), r(t), r(t - h)
        return tuple((a[i] - 2 * m[i] + b[i]) / (h * h) for i in range(2))

    v, a = d1(1.0), d2(1.0)
    k2 = abs(v[0] * a[1] - v[1] * a[0]) / (v[0] ** 2 + v[1] ** 2) ** 1.5
    close("l3 curvature (parametric)", k2, lv["l3"]["answer"]["value"])

    close("l4 radius of curvature", 1 / kappa, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL calc-004:", fails)
        sys.exit(1)
    print("PASS calc-004: finite differences confirm slope, curvature and osculating radius")


if __name__ == "__main__":
    main()
