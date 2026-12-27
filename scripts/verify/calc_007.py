#!/usr/bin/env python3
"""Independent verification of calc-007 (harmonic polynomial f=x^3-3xy^2).
Second partials and gradient by finite differences. Stdlib only."""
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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-007")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    f = lambda x, y: x ** 3 - 3 * x * y * y
    h = 1e-4

    def fxx(x, y):
        return (f(x + h, y) - 2 * f(x, y) + f(x - h, y)) / (h * h)

    def fyy(x, y):
        return (f(x, y + h) - 2 * f(x, y) + f(x, y - h)) / (h * h)

    for p in [(0.7, 1.3), (2.0, 5.0), (-1.1, 0.4)]:
        close(f"l1 fxx expr at {p}", fxx(*p), ev(lv["l1"]["answer"]["expr"], x=p[0], y=p[1]))
        close(f"l2 fyy expr at {p}", fyy(*p), ev(lv["l2"]["answer"]["expr"], x=p[0], y=p[1]))

    close("l3 Laplacian at (2,5)", fxx(2, 5) + fyy(2, 5), lv["l3"]["answer"]["value"], tol=1e-3)

    gx = (f(1 + h, 2) - f(1 - h, 2)) / (2 * h)
    gy = (f(1, 2 + h) - f(1, 2 - h)) / (2 * h)
    comps = {c["key"]: c["value"] for c in lv["l4"]["answer"]["components"]}
    close("l4 grad x", gx, comps["x"])
    close("l4 grad y", gy, comps["y"])

    if fails:
        print("FAIL calc-007:", fails)
        sys.exit(1)
    print("PASS calc-007: finite differences confirm second partials, harmonicity and gradient")


if __name__ == "__main__":
    main()
