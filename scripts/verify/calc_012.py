#!/usr/bin/env python3
"""Independent verification of calc-012 (integral of x^2+y^2 over the disk of
radius 2). Polar Simpson plus an independent Cartesian slice integration."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"
PI = math.pi


def simpson(f, a, b, n=4000):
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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-012")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    # l1: integrand including Jacobian, checked against (x^2+y^2)*r at sample radii
    for r in (0.3, 1.0, 1.8):
        x, y = r * math.cos(0.7), r * math.sin(0.7)
        close(f"l1 polar integrand at r={r}", (x * x + y * y) * r, ev(lv["l1"]["answer"]["expr"], r=r))

    radial = simpson(lambda r: r ** 3, 0, 2)
    close("l2 radial integral", radial, lv["l2"]["answer"]["value"])

    I = simpson(lambda th: radial, 0, 2 * PI)
    close("l3 polar double integral", I, lv["l3"]["answer"]["value"])

    # independent Cartesian check: vertical slices of the disk
    def sliceIntegral(x):
        ymax = math.sqrt(max(0.0, 4 - x * x))
        if ymax == 0:
            return 0.0
        return simpson(lambda y: x * x + y * y, -ymax, ymax, n=1000)

    Ic = simpson(sliceIntegral, -2, 2, n=2000)
    close("l3 Cartesian cross-check", Ic, lv["l3"]["answer"]["value"], tol=1e-3)

    if fails:
        print("FAIL calc-012:", fails)
        sys.exit(1)
    print("PASS calc-012: polar and Cartesian integrations agree with stored answers")


if __name__ == "__main__":
    main()
