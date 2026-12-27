#!/usr/bin/env python3
"""Independent verification of calc-001 (Fourier series of f(x)=x) by numerical
integration (composite Simpson, stdlib only)."""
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


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-001")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    f = lambda x: x
    a0 = simpson(f, -PI, PI) / PI
    a1 = simpson(lambda x: x * math.cos(x), -PI, PI) / PI
    a2 = simpson(lambda x: x * math.cos(2 * x), -PI, PI) / PI
    b1 = simpson(lambda x: x * math.sin(x), -PI, PI) / PI
    b2 = simpson(lambda x: x * math.sin(2 * x), -PI, PI) / PI

    close("a0 = 0", a0, 0)
    close("a1 = 0", a1, 0)
    close("a2 = 0", a2, 0)
    close("l3 b1", b1, lv["l3"]["answer"]["value"])
    close("l4 b2", b2, lv["l4"]["answer"]["value"])

    # symmetry check (l1 odd)
    odd = all(abs(f(-x) + f(x)) < 1e-12 for x in [0.3, 1.1, 2.7])
    print(f"  {'PASS' if odd else 'FAIL'} l1 f is odd")
    if not odd:
        fails.append("l1 odd")

    if fails:
        print("FAIL calc-001:", fails)
        sys.exit(1)
    print("PASS calc-001: numerical integration confirms coefficients")


if __name__ == "__main__":
    main()