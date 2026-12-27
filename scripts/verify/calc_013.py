#!/usr/bin/env python3
"""Independent verification of calc-013 (mass and moments of inertia of the
triangle x,y>=0, x+y<=1 with density x+y). Nested Simpson in both integration
orders. Stdlib only."""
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


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-013")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-5):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    rho = lambda x, y: x + y

    # order dy dx
    m = simpson(lambda x: simpson(lambda y: rho(x, y), 0, 1 - x), 0, 1)
    Ix = simpson(lambda x: simpson(lambda y: y * y * rho(x, y), 0, 1 - x), 0, 1)
    Iy = simpson(lambda x: simpson(lambda y: x * x * rho(x, y), 0, 1 - x), 0, 1)
    close("l1 mass", m, lv["l1"]["answer"]["value"])
    close("l2 I_x", Ix, lv["l2"]["answer"]["value"])
    close("l3 I_0 = I_x + I_y", Ix + Iy, lv["l3"]["answer"]["value"])
    close("l4 radius of gyration", math.sqrt(Ix / m), lv["l4"]["answer"]["value"])

    # independent order dx dy
    m2 = simpson(lambda y: simpson(lambda x: rho(x, y), 0, 1 - y), 0, 1)
    Ix2 = simpson(lambda y: simpson(lambda x: y * y * rho(x, y), 0, 1 - y), 0, 1)
    close("mass (swapped order)", m2, m, tol=1e-6)
    close("I_x (swapped order)", Ix2, Ix, tol=1e-6)
    close("symmetry I_y = I_x", Iy, Ix, tol=1e-6)

    if fails:
        print("FAIL calc-013:", fails)
        sys.exit(1)
    print("PASS calc-013: both integration orders confirm mass, inertia and gyration radius")


if __name__ == "__main__":
    main()
