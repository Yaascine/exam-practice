#!/usr/bin/env python3
"""Independent verification of calc-020 (volume of the ball rho<=2 in
spherical coordinates). The volume element is checked against a finite-
difference Jacobian determinant; the volume is cross-checked by Cartesian
disk slices. Stdlib only."""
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


def det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-020")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    # spherical map and its numerical Jacobian
    def cart(rho, phi, th):
        return (rho * math.sin(phi) * math.cos(th), rho * math.sin(phi) * math.sin(th), rho * math.cos(phi))

    h = 1e-5
    for p in [(1.3, 0.9, 0.5), (0.7, 2.1, 4.0)]:
        J = []
        for i in range(3):
            col = []
            for j in range(3):
                a, b = list(p), list(p)
                a[j] += h
                b[j] -= h
                col.append((cart(*a)[i] - cart(*b)[i]) / (2 * h))
            J.append(col)
        close(f"l1 Jacobian at {p}", abs(det3(J)), ev(lv["l1"]["answer"]["expr"], rho=p[0], phi=p[1]))

    radial = simpson(lambda rho: rho * rho, 0, 2)
    close("l2 radial integral", radial, lv["l2"]["answer"]["value"])

    V = simpson(lambda th: simpson(lambda phi: simpson(lambda rho: rho * rho * math.sin(phi), 0, 2, n=100),
                                   0, PI, n=200), 0, 2 * PI, n=100)
    close("l3 spherical volume", V, lv["l3"]["answer"]["value"])

    # independent Cartesian slices: disk of radius sqrt(4-z^2) at height z
    Vc = simpson(lambda z: PI * (4 - z * z), -2, 2)
    close("l3 Cartesian cross-check", Vc, lv["l3"]["answer"]["value"])

    if fails:
        print("FAIL calc-020:", fails)
        sys.exit(1)
    print("PASS calc-020: numerical Jacobian and two volume integrations confirm all levels")


if __name__ == "__main__":
    main()
