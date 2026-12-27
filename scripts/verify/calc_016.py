#!/usr/bin/env python3
"""Independent verification of calc-016 (lateral area of the cone
z=sqrt(x^2+y^2) over the unit disk). Numerical partials + polar Simpson;
cross-check with the unrolled-cone lateral area pi*r*slant. Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"
PI = math.pi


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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-016")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    z = lambda x, y: math.sqrt(x * x + y * y)
    h = 1e-6

    def zx(x, y):
        return (z(x + h, y) - z(x - h, y)) / (2 * h)

    def zy(x, y):
        return (z(x, y + h) - z(x, y - h)) / (2 * h)

    for p in [(0.6, 0.8), (-0.3, 0.5), (0.9, -0.2)]:
        close(f"l1 z_x expr at {p}", zx(*p), ev(lv["l1"]["answer"]["expr"], x=p[0], y=p[1]))

    factor = lambda x, y: math.sqrt(1 + zx(x, y) ** 2 + zy(x, y) ** 2)
    for p in [(0.6, 0.8), (-0.3, 0.5)]:
        close(f"l2 area factor at {p}", factor(*p), ev(lv["l2"]["answer"]["expr"]))

    # polar Simpson; start at tiny radius to avoid the apex (integrand ~ r there)
    def radial(th):
        return simpson(lambda r: factor(r * math.cos(th), r * math.sin(th)) * r, 1e-9, 1, n=500)

    A = simpson(radial, 0, 2 * PI, n=200)
    close("l3 surface area (graph integral)", A, lv["l3"]["answer"]["value"], tol=1e-3)

    # independent: lateral area pi * r * slant height; slant = apex-to-rim distance
    rim = (1.0, 0.0, z(1.0, 0.0))
    slant = math.sqrt(sum(v * v for v in rim))
    close("l3 lateral-area cross-check", PI * 1.0 * slant, lv["l3"]["answer"]["value"])

    if fails:
        print("FAIL calc-016:", fails)
        sys.exit(1)
    print("PASS calc-016: numerical surface integral matches the geometric lateral area")


if __name__ == "__main__":
    main()
