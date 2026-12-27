#!/usr/bin/env python3
"""Independent verification of calc-025 (half-range cosine series of sin x on
(0,pi), the rectified sine). Coefficients by composite Simpson; visual and
partial sum checked. Stdlib only."""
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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-025")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    f = lambda x: math.sin(x)
    a0 = 2 / PI * simpson(f, 0, PI)
    close("l1 a0", a0, lv["l1"]["answer"]["value"])
    an = [2 / PI * simpson(lambda x: f(x) * math.cos(n * x), 0, PI) for n in range(1, 9)]
    close("l2 a1", an[0], lv["l2"]["answer"]["value"], tol=1e-6)
    close("l3 a2", an[1], lv["l3"]["answer"]["value"])
    for n in (3, 5, 7):
        close(f"a{n} = 0 (odd harmonics)", an[n - 1], 0, tol=1e-6)

    vis = prob["visual"]
    close("visual a0", a0, vis["a0"], tol=1e-6)
    for n in range(1, 9):
        close(f"visual an[{n}]", an[n - 1], vis["an"][n - 1], tol=1e-6)

    for x in (0.3, 1.0, 2.4):
        s = a0 / 2 + an[1] * math.cos(2 * x)
        close(f"l4 partial sum at x={x}", s, ev(lv["l4"]["answer"]["expr"], x=x))

    if fails:
        print("FAIL calc-025:", fails)
        sys.exit(1)
    print("PASS calc-025: Simpson coefficients confirm answers, visual and partial sum")


if __name__ == "__main__":
    main()
