#!/usr/bin/env python3
"""Independent verification of calc-015 (astroid area via Green's area
formula). The line integral uses finite-difference derivatives; the area is
cross-checked independently by quadrant integration of y dx. Stdlib only."""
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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-015")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    x = lambda t: math.cos(t) ** 3
    y = lambda t: math.sin(t) ** 3
    h = 1e-6

    def xp(t):
        return (x(t + h) - x(t - h)) / (2 * h)

    def yp(t):
        return (y(t + h) - y(t - h)) / (2 * h)

    integrand = lambda t: x(t) * yp(t) - y(t) * xp(t)
    for t in (0.3, 1.0, 2.2, 4.1):
        close(f"l1 integrand at t={t}", integrand(t), ev(lv["l1"]["answer"]["expr"], t=t))

    loop = simpson(integrand, 0, 2 * PI)
    close("l2 loop integral", loop, lv["l2"]["answer"]["value"])
    close("l3 area = loop/2", loop / 2, lv["l3"]["answer"]["value"])

    # independent area: 4 quadrants, A_q = integral of y dx from x=0 to x=1
    # (t runs pi/2 -> 0); Simpson handles the reversed limits directly.
    Aq = simpson(lambda t: y(t) * xp(t), PI / 2, 0)
    close("l3 area via quadrant y dx", 4 * Aq, lv["l3"]["answer"]["value"], tol=1e-5)

    if fails:
        print("FAIL calc-015:", fails)
        sys.exit(1)
    print("PASS calc-015: Green area formula and quadrant integration agree")


if __name__ == "__main__":
    main()
