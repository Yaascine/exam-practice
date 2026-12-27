#!/usr/bin/env python3
"""Independent verification of calc-006 (div and curl of F=(x^2 y, y^2 z, z^2 x)).
All partials by finite differences; stored expressions checked pointwise;
div(curl F) identity checked numerically. Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"


def ev(expr, **vars):
    env = {"__builtins__": {}, "sin": math.sin, "cos": math.cos, "sqrt": math.sqrt,
           "exp": math.exp, "abs": abs, "pi": math.pi, "e": math.e}
    env.update(vars)
    return eval(expr.replace("^", "**"), env)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-006")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    F = lambda x, y, z: (x * x * y, y * y * z, z * z * x)
    h = 1e-5

    def pd(fn, i, p):
        a, b = list(p), list(p)
        a[i] += h
        b[i] -= h
        return (fn(*a) - fn(*b)) / (2 * h)

    def div(fn, p):
        return sum(pd(lambda *q: fn(*q)[i], i, p) for i in range(3))

    def curl(fn, p):
        P = lambda *q: fn(*q)[0]
        Q = lambda *q: fn(*q)[1]
        R = lambda *q: fn(*q)[2]
        return (pd(R, 1, p) - pd(Q, 2, p), pd(P, 2, p) - pd(R, 0, p), pd(Q, 0, p) - pd(P, 1, p))

    pts = [(0.5, 1.2, 2.1), (1.0, 2.0, 3.0), (-0.7, 0.4, 1.6)]
    for p in pts:
        close(f"l1 div expr at {p}", div(F, p), ev(lv["l1"]["answer"]["expr"], x=p[0], y=p[1], z=p[2]))
    close("l2 div at (1,2,3)", div(F, (1, 2, 3)), lv["l2"]["answer"]["value"])

    comps = {c["key"]: c["expr"] for c in lv["l3"]["answer"]["components"]}
    for p in pts:
        cnum = curl(F, p)
        for k, val in zip("xyz", cnum):
            close(f"l3 curl {k} at {p}", val, ev(comps[k], x=p[0], y=p[1], z=p[2]))

    # div(curl F) = 0, nested finite differences
    hh = 1e-3

    def curl_field(x, y, z):
        return curl(F, (x, y, z))

    def div_outer(p):
        s = 0.0
        for i in range(3):
            a, b = list(p), list(p)
            a[i] += hh
            b[i] -= hh
            s += (curl_field(*a)[i] - curl_field(*b)[i]) / (2 * hh)
        return s

    close("l4 div(curl F)", div_outer((0.8, 1.3, 2.2)), lv["l4"]["answer"]["value"], tol=1e-3)

    if fails:
        print("FAIL calc-006:", fails)
        sys.exit(1)
    print("PASS calc-006: finite differences confirm divergence, curl and the div-curl identity")


if __name__ == "__main__":
    main()
