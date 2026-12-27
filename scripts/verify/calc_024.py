#!/usr/bin/env python3
"""Independent verification of calc-024 (half-range cosine series of x^2 on
(0,pi)). Coefficients by composite Simpson; visual and partial sum checked;
bonus Basel-sum check from the series value at x=pi. Stdlib only."""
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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-024")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    f = lambda x: x * x
    a0 = 2 / PI * simpson(f, 0, PI)
    close("l1 a0", a0, lv["l1"]["answer"]["value"])
    an = [2 / PI * simpson(lambda x: f(x) * math.cos(n * x), 0, PI) for n in range(1, 7)]
    close("l2 a1", an[0], lv["l2"]["answer"]["value"])
    close("l3 a2", an[1], lv["l3"]["answer"]["value"])

    vis = prob["visual"]
    close("visual a0", a0, vis["a0"], tol=1e-6)
    for n in range(1, 7):
        close(f"visual an[{n}]", an[n - 1], vis["an"][n - 1], tol=1e-6)

    for x in (0.4, 1.2, 2.7):
        s2 = a0 / 2 + an[0] * math.cos(x) + an[1] * math.cos(2 * x)
        close(f"l4 partial sum at x={x}", s2, ev(lv["l4"]["answer"]["expr"], x=x))

    # series at x=pi must equal pi^2 (Basel identity); tail ~ 4/N
    N = 40000
    s = a0 / 2 + sum(4 * (-1) ** n / (n * n) * math.cos(n * PI) for n in range(1, N + 1))
    close("series at x=pi equals pi^2", s, PI * PI, tol=5e-4)

    if fails:
        print("FAIL calc-024:", fails)
        sys.exit(1)
    print("PASS calc-024: Simpson coefficients, visual, partial sum and Basel check confirm all")


if __name__ == "__main__":
    main()
