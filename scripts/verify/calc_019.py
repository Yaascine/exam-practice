#!/usr/bin/env python3
"""Independent verification of calc-019 (triple integral of z over the box
[0,1]x[0,2]x[0,3]). Nested composite Simpson. Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"


def simpson(f, a, b, n=1000):
    if n % 2:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-019")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    zint = simpson(lambda z: z, 0, 3)
    close("l1 z integral", zint, lv["l1"]["answer"]["value"])

    I = simpson(lambda x: simpson(lambda y: simpson(lambda z: z, 0, 3), 0, 2), 0, 1)
    close("l2 triple integral", I, lv["l2"]["answer"]["value"])
    close("l3 average value", I / (1 * 2 * 3), lv["l3"]["answer"]["value"])

    if fails:
        print("FAIL calc-019:", fails)
        sys.exit(1)
    print("PASS calc-019: nested Simpson confirms the triple integral and average")


if __name__ == "__main__":
    main()
