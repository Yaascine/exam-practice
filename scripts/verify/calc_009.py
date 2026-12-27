#!/usr/bin/env python3
"""Independent verification of calc-009 (work of F=(y,x) along y=x^2,
potential xy, path independence). Simpson + finite differences. Stdlib only."""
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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-009")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    F = lambda x, y: (y, x)
    r = lambda t: (t, t * t)
    h = 1e-6

    def rp(t):
        a, b = r(t + h), r(t - h)
        return tuple((a[i] - b[i]) / (2 * h) for i in range(2))

    def integrand(t):
        fx, fy = F(*r(t))
        vx, vy = rp(t)
        return fx * vx + fy * vy

    for t in (0.3, 1.1, 1.9):
        close(f"l1 dot product at t={t}", integrand(t), ev(lv["l1"]["answer"]["expr"], t=t))

    W = simpson(integrand, 0, 2)
    close("l2 work along parabola", W, lv["l2"]["answer"]["value"])

    # potential check: grad of stored expression equals F at sample points
    phi = lambda x, y: ev(lv["l3"]["answer"]["expr"], x=x, y=y)
    hp = 1e-5
    for p in [(0.6, 1.4), (2.0, 4.0), (-0.9, 0.3)]:
        gx = (phi(p[0] + hp, p[1]) - phi(p[0] - hp, p[1])) / (2 * hp)
        gy = (phi(p[0], p[1] + hp) - phi(p[0], p[1] - hp)) / (2 * hp)
        close(f"l3 potential grad x at {p}", gx, F(*p)[0])
        close(f"l3 potential grad y at {p}", gy, F(*p)[1])

    # straight segment (0,0)->(2,4)
    rs = lambda t: (2 * t, 4 * t)

    def rps(t):
        a, b = rs(t + h), rs(t - h)
        return tuple((a[i] - b[i]) / (2 * h) for i in range(2))

    def integrand_s(t):
        fx, fy = F(*rs(t))
        vx, vy = rps(t)
        return fx * vx + fy * vy

    Ws = simpson(integrand_s, 0, 1)
    close("l4 work along segment", Ws, lv["l4"]["answer"]["value"])
    close("path independence (both works equal)", W, Ws)

    if fails:
        print("FAIL calc-009:", fails)
        sys.exit(1)
    print("PASS calc-009: numerical work integrals and potential gradient confirm all levels")


if __name__ == "__main__":
    main()
