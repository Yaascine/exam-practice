#!/usr/bin/env python3
"""Independent verification of calc-011 (double integral of xy over
[0,2]x[0,3]). Nested composite Simpson. Stdlib only."""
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


def ev(expr, **vars):
    env = {"__builtins__": {}, "sin": math.sin, "cos": math.cos, "sqrt": math.sqrt,
           "exp": math.exp, "abs": abs, "pi": math.pi, "e": math.e}
    env.update(vars)
    return eval(expr.replace("^", "**"), env)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-011")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    inner = lambda x: simpson(lambda y: x * y, 0, 3)
    for x in (0.4, 1.1, 1.9):
        close(f"l1 inner integral at x={x}", inner(x), ev(lv["l1"]["answer"]["expr"], x=x))

    I = simpson(inner, 0, 2)
    close("l2 double integral", I, lv["l2"]["answer"]["value"])
    close("l3 average value", I / (2 * 3), lv["l3"]["answer"]["value"])

    if fails:
        print("FAIL calc-011:", fails)
        sys.exit(1)
    print("PASS calc-011: nested Simpson confirms inner integral, total and average")


if __name__ == "__main__":
    main()
