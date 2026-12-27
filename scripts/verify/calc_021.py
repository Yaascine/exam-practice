#!/usr/bin/env python3
"""Independent verification of calc-021 (Gauss's theorem for F=(x^3,y^3,z^3)
on the unit sphere). BOTH sides computed independently: spherical triple
integral of the finite-difference divergence, and a direct surface integral
with a finite-difference area element. Stdlib only."""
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


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    return math.sqrt(sum(v * v for v in a))


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-021")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    F = lambda x, y, z: (x ** 3, y ** 3, z ** 3)
    h = 1e-5

    def div(p):
        s = 0.0
        for i in range(3):
            a, b = list(p), list(p)
            a[i] += h
            b[i] -= h
            s += (F(*a)[i] - F(*b)[i]) / (2 * h)
        return s

    for p in [(0.5, 0.4, 0.3), (0.9, -0.2, 0.6)]:
        close(f"l1 div expr at {p}", div(p), ev(lv["l1"]["answer"]["expr"], x=p[0], y=p[1], z=p[2]))

    # volume side in spherical coordinates
    vol = simpson(lambda th: simpson(lambda phi: simpson(lambda rho: div((rho * math.sin(phi) * math.cos(th),
                                                                           rho * math.sin(phi) * math.sin(th),
                                                                           rho * math.cos(phi))) * rho * rho * math.sin(phi),
                                                         0, 1, n=80), 0, PI, n=150), 0, 2 * PI, n=60)
    close("l2 volume side", vol, lv["l2"]["answer"]["value"], tol=1e-3)

    # l3: F . n on the unit sphere (n = position)
    for p in [(0.6, 0.8, 0.0), (0.0, 0.6, 0.8), (1 / math.sqrt(3),) * 3]:
        close(f"l3 F.n expr at {p}", sum(F(*p)[i] * p[i] for i in range(3)),
              ev(lv["l3"]["answer"]["expr"], x=p[0], y=p[1], z=p[2]))

    # surface side: parametrised sphere with numerical area element
    r = lambda phi, th: (math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi))
    hs = 1e-5

    def area_elem(phi, th):
        a, b = r(phi + hs, th), r(phi - hs, th)
        c, d = r(phi, th + hs), r(phi, th - hs)
        rp = tuple((a[i] - b[i]) / (2 * hs) for i in range(3))
        rt = tuple((c[i] - d[i]) / (2 * hs) for i in range(3))
        return norm(cross(rp, rt))

    # integrand is theta-independent (symmetric sum), but integrate theta anyway
    surf = simpson(lambda th: simpson(lambda phi: ev(lv["l3"]["answer"]["expr"],
                                                      x=r(phi, th)[0], y=r(phi, th)[1], z=r(phi, th)[2]) * area_elem(phi, th),
                                      1e-9, PI - 1e-9, n=400), 0, 2 * PI, n=100)
    close("l4 surface side", surf, lv["l4"]["answer"]["value"], tol=1e-3)
    close("Gauss equality", vol, surf, tol=1e-3)

    if fails:
        print("FAIL calc-021:", fails)
        sys.exit(1)
    print("PASS calc-021: both sides of Gauss's theorem computed independently and agree")


if __name__ == "__main__":
    main()
