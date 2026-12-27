#!/usr/bin/env python3
"""Independent verification of calc-002 (gradient, directional derivative,
steepest ascent). Re-derives everything by finite differences of
f(x,y,z) = x^2*y + y*z^2. Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-002")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    f = lambda x, y, z: x * x * y + y * z * z
    P = (1.0, 2.0, 1.0)
    h = 1e-5

    def partial(i):
        def g(t):
            q = list(P)
            q[i] = t
            return f(*q)
        return (g(P[i] + h) - g(P[i] - h)) / (2 * h)

    grad = [partial(i) for i in range(3)]
    comps = {c["key"]: c["value"] for c in lv["l1"]["answer"]["components"]}
    for k, v in zip("xyz", grad):
        close(f"l1 grad {k}", v, comps[k])

    u = (2 / 3, -1 / 3, 2 / 3)

    def along(s):
        return f(P[0] + s * u[0], P[1] + s * u[1], P[2] + s * u[2])

    du = (along(h) - along(-h)) / (2 * h)
    close("l2 directional derivative", du, lv["l2"]["answer"]["value"])

    ngrad = math.sqrt(sum(v * v for v in grad))
    close("l3 max rate", ngrad, lv["l3"]["answer"]["value"])

    st = {c["key"]: c["value"] for c in lv["l4"]["answer"]["components"]}
    for k, v in zip("xyz", grad):
        close(f"l4 steepest {k}", v / ngrad, st[k])

    if fails:
        print("FAIL calc-002:", fails)
        sys.exit(1)
    print("PASS calc-002: finite differences confirm gradient, directional derivative, steepest ascent")


if __name__ == "__main__":
    main()
