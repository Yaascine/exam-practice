#!/usr/bin/env python3
"""Independent verification of calc-018 (Stokes' theorem, F=(z,x,y) on the
triangle (1,0,0)-(0,1,0)-(0,0,1)). BOTH sides computed independently:
surface flux of the finite-difference curl, and the three-edge line integral.
Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"


def simpson(f, a, b, n=2000):
    if n % 2:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(dot(a, a))


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-018")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    F = lambda x, y, z: (z, x, y)
    h = 1e-5

    def pd(fn, i, p):
        a, b = list(p), list(p)
        a[i] += h
        b[i] -= h
        return (fn(*a) - fn(*b)) / (2 * h)

    def curl(p):
        P = lambda *q: F(*q)[0]
        Q = lambda *q: F(*q)[1]
        R = lambda *q: F(*q)[2]
        return (pd(R, 1, p) - pd(Q, 2, p), pd(P, 2, p) - pd(R, 0, p), pd(Q, 0, p) - pd(P, 1, p))

    c = curl((0.3, 0.4, 0.3))
    comps = {cc["key"]: cc["value"] for cc in lv["l1"]["answer"]["components"]}
    for k, v in zip("xyz", c):
        close(f"l1 curl {k}", v, comps[k])

    A, B, C = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    e1 = tuple(B[i] - A[i] for i in range(3))
    e2 = tuple(C[i] - A[i] for i in range(3))
    cr = cross(e1, e2)
    n = tuple(v / norm(cr) for v in cr)
    close("normal matches (1,1,1)/sqrt3", dot(n, (1, 1, 1)) / math.sqrt(3), 1.0)

    close("l2 curl . n", dot(c, n), lv["l2"]["answer"]["value"])

    area = norm(cr) / 2
    # surface side as an actual double integral over the parametrised triangle
    surf = simpson(lambda u: simpson(lambda v: dot(curl(tuple(A[i] + u * e1[i] + v * e2[i] for i in range(3))), n) * norm(cr),
                                     0, 1 - u), 0, 1)
    close("l3 surface side", surf, lv["l3"]["answer"]["value"])
    close("area cross-check", area, math.sqrt(3) / 2)

    # line side: three edges
    edges = [
        lambda t: tuple(A[i] + t * (B[i] - A[i]) for i in range(3)),
        lambda t: tuple(B[i] + t * (C[i] - B[i]) for i in range(3)),
        lambda t: tuple(C[i] + t * (A[i] - C[i]) for i in range(3)),
    ]
    hd = 1e-6

    def edge_integral(r):
        def integrand(t):
            a, b = r(t + hd), r(t - hd)
            v = tuple((a[i] - b[i]) / (2 * hd) for i in range(3))
            return dot(F(*r(t)), v)
        return simpson(integrand, 0, 1)

    line = sum(edge_integral(r) for r in edges)
    close("l4 line side", line, lv["l4"]["answer"]["value"])
    close("Stokes equality", surf, line, tol=1e-5)

    if fails:
        print("FAIL calc-018:", fails)
        sys.exit(1)
    print("PASS calc-018: both sides of Stokes' theorem computed independently and agree")


if __name__ == "__main__":
    main()
