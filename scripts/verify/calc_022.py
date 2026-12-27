#!/usr/bin/env python3
"""Independent verification of calc-022 (Fourier series of |x| on (-pi,pi)).
Coefficients by composite Simpson; visual arrays and the partial-sum
expression checked against the numerically computed coefficients."""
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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-022")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    f = lambda x: abs(x)
    # l1: evenness
    even = all(abs(f(-x) - f(x)) < 1e-12 for x in (0.3, 1.1, 2.7))
    print(f"  {'PASS' if even else 'FAIL'} l1 f is even (choice '{lv['l1']['answer']['value']}')")
    if not even or lv["l1"]["answer"]["value"] != "even":
        fails.append("l1 even")

    a0 = simpson(f, -PI, PI) / PI
    close("l2 a0", a0, lv["l2"]["answer"]["value"])
    an = [simpson(lambda x: f(x) * math.cos(n * x), -PI, PI) / PI for n in range(1, 9)]
    bn = [simpson(lambda x: f(x) * math.sin(n * x), -PI, PI) / PI for n in range(1, 9)]
    close("l3 a1", an[0], lv["l3"]["answer"]["value"])
    close("a2 = 0", an[1], 0)
    for b in bn:
        close("bn = 0 (odd integrand)", b, 0)

    vis = prob["visual"]
    close("visual a0", a0, vis["a0"], tol=1e-6)
    for n in range(1, 9):
        close(f"visual an[{n}]", an[n - 1], vis["an"][n - 1], tol=1e-6)

    for x in (0.4, 1.3, 2.6):
        close(f"l4 partial sum at x={x}", a0 / 2 + an[0] * math.cos(x), ev(lv["l4"]["answer"]["expr"], x=x))

    if fails:
        print("FAIL calc-022:", fails)
        sys.exit(1)
    print("PASS calc-022: Simpson coefficients confirm answers, visual and partial sum")


if __name__ == "__main__":
    main()
