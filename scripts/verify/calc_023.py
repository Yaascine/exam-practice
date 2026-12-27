#!/usr/bin/env python3
"""Independent verification of calc-023 (Fourier series of f(x)=x on (0,2),
period 2, L=1). Coefficients by composite Simpson over one period; visual
arrays and partial sum checked. Stdlib only."""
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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-023")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    f = lambda x: x
    L = 1.0
    w = PI / L
    a0 = simpson(f, 0, 2 * L) / L
    close("l1 a0", a0, lv["l1"]["answer"]["value"])
    an = [simpson(lambda x: f(x) * math.cos(n * w * x), 0, 2 * L) / L for n in range(1, 7)]
    bn = [simpson(lambda x: f(x) * math.sin(n * w * x), 0, 2 * L) / L for n in range(1, 7)]
    close("l2 a1", an[0], lv["l2"]["answer"]["value"], tol=1e-6)
    close("l3 b1", bn[0], lv["l3"]["answer"]["value"])
    for a in an:
        close("an = 0", a, 0, tol=1e-6)

    vis = prob["visual"]
    close("visual period", 2 * L, vis["period"])
    close("visual a0", a0, vis["a0"], tol=1e-6)
    for n in range(1, 7):
        close(f"visual an[{n}]", an[n - 1], vis["an"][n - 1], tol=1e-6)
        close(f"visual bn[{n}]", bn[n - 1], vis["bn"][n - 1], tol=1e-6)

    for x in (0.3, 0.9, 1.6):
        s2 = a0 / 2 + bn[0] * math.sin(w * x) + bn[1] * math.sin(2 * w * x)
        close(f"l4 partial sum at x={x}", s2, ev(lv["l4"]["answer"]["expr"], x=x))

    if fails:
        print("FAIL calc-023:", fails)
        sys.exit(1)
    print("PASS calc-023: Simpson coefficients confirm answers, visual and partial sum")


if __name__ == "__main__":
    main()
