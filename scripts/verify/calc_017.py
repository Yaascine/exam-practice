#!/usr/bin/env python3
"""Independent verification of calc-017 (flux of F=(0,0,z) through the
paraboloid cap z=x^2+y^2<=1, the lid, and the enclosed volume; Gauss check).
Numerical partials + polar Simpson. Stdlib only."""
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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-017")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    g = lambda x, y: x * x + y * y
    F = lambda x, y, z: (0.0, 0.0, z)
    h = 1e-6

    def gx(x, y):
        return (g(x + h, y) - g(x - h, y)) / (2 * h)

    def gy(x, y):
        return (g(x, y + h) - g(x, y - h)) / (2 * h)

    # upward flux density on the graph: F . (-gx, -gy, 1)
    def flux_density(x, y):
        fx, fy, fz = F(x, y, g(x, y))
        return -fx * gx(x, y) - fy * gy(x, y) + fz

    for r in (0.3, 0.7, 1.0):
        x, y = r * math.cos(0.9), r * math.sin(0.9)
        close(f"l1 polar integrand at r={r}", flux_density(x, y) * r, ev(lv["l1"]["answer"]["expr"], r=r))

    flux = simpson(lambda th: simpson(lambda r: flux_density(r * math.cos(th), r * math.sin(th)) * r,
                                      0, 1, n=500), 0, 2 * PI, n=200)
    close("l2 paraboloid upward flux", flux, lv["l2"]["answer"]["value"], tol=1e-3)

    lid = simpson(lambda th: simpson(lambda r: F(r * math.cos(th), r * math.sin(th), 1.0)[2] * r,
                                     0, 1, n=500), 0, 2 * PI, n=200)
    close("l3 lid flux", lid, lv["l3"]["answer"]["value"], tol=1e-3)

    vol = simpson(lambda th: simpson(lambda r: (1 - g(r * math.cos(th), r * math.sin(th))) * r,
                                     0, 1, n=500), 0, 2 * PI, n=200)
    close("l4 enclosed volume", vol, lv["l4"]["answer"]["value"], tol=1e-3)

    # Gauss: div F = 1 (finite difference), outward flux = lid - upward paraboloid
    hd = 1e-5
    p = (0.4, 0.3, 0.6)
    divF = (F(p[0] + hd, p[1], p[2])[0] - F(p[0] - hd, p[1], p[2])[0]) / (2 * hd) \
         + (F(p[0], p[1] + hd, p[2])[1] - F(p[0], p[1] - hd, p[2])[1]) / (2 * hd) \
         + (F(p[0], p[1], p[2] + hd)[2] - F(p[0], p[1], p[2] - hd)[2]) / (2 * hd)
    close("div F = 1", divF, 1.0)
    close("Gauss: outward flux = volume", lid - flux, vol, tol=1e-3)

    if fails:
        print("FAIL calc-017:", fails)
        sys.exit(1)
    print("PASS calc-017: fluxes, volume and Gauss consistency confirmed numerically")


if __name__ == "__main__":
    main()
