#!/usr/bin/env python3
"""Independent verification of calc-008 (scalar line integral of x+y over the
segment (0,0)->(3,4)). Numerical speed + Simpson. Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"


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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-008")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    r = lambda t: (3 * t, 4 * t)
    g = lambda x, y: x + y
    h = 1e-6

    def speed(t):
        a, b = r(t + h), r(t - h)
        return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(2))) / (2 * h)

    close("l1 speed", speed(0.4), lv["l1"]["answer"]["value"])

    for t in (0.15, 0.5, 0.87):
        close(f"l2 integrand at t={t}", g(*r(t)), ev(lv["l2"]["answer"]["expr"], t=t))

    I = simpson(lambda t: g(*r(t)) * speed(t), 0, 1)
    close("l3 line integral", I, lv["l3"]["answer"]["value"])

    L = simpson(speed, 0, 1)
    close("l4 average value", I / L, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL calc-008:", fails)
        sys.exit(1)
    print("PASS calc-008: numerical integration confirms the line integral and average")


if __name__ == "__main__":
    main()
