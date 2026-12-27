#!/usr/bin/env python3
"""Independent verification of calc-010 (circulation of swirl F=(-y,x) and
radial G=(x,y) around the unit circle). Simpson + finite differences."""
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


def ev(expr, **vars):
    env = {"__builtins__": {}, "sin": math.sin, "cos": math.cos, "sqrt": math.sqrt,
           "exp": math.exp, "abs": abs, "pi": math.pi, "e": math.e}
    env.update(vars)
    return eval(expr.replace("^", "**"), env)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-010")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    r = lambda t: (math.cos(t), math.sin(t))
    F = lambda x, y: (-y, x)
    G = lambda x, y: (x, y)
    h = 1e-6

    def rp(t):
        a, b = r(t + h), r(t - h)
        return tuple((a[i] - b[i]) / (2 * h) for i in range(2))

    comps = {c["key"]: c["expr"] for c in lv["l1"]["answer"]["components"]}
    for t in (0.4, 1.7, 3.3, 5.2):
        fv = F(*r(t))
        close(f"l1 F_x at t={t}", fv[0], ev(comps["x"], t=t))
        close(f"l1 F_y at t={t}", fv[1], ev(comps["y"], t=t))

    def dotF(t):
        fx, fy = F(*r(t))
        vx, vy = rp(t)
        return fx * vx + fy * vy

    for t in (0.4, 1.7, 3.3, 5.2):
        close(f"l2 dot at t={t}", dotF(t), ev(lv["l2"]["answer"]["expr"], t=t))

    close("l3 circulation of F", simpson(dotF, 0, 2 * PI), lv["l3"]["answer"]["value"])

    def dotG(t):
        fx, fy = G(*r(t))
        vx, vy = rp(t)
        return fx * vx + fy * vy

    close("l4 circulation of G", simpson(dotG, 0, 2 * PI), lv["l4"]["answer"]["value"], tol=1e-6)

    if fails:
        print("FAIL calc-010:", fails)
        sys.exit(1)
    print("PASS calc-010: numerical circulation confirms swirl = 2pi and radial = 0")


if __name__ == "__main__":
    main()
