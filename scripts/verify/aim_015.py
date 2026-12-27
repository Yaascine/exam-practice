#!/usr/bin/env python3
"""Independent verification of aim-015: classical-momentum iterates recomputed,
with the gradient checked by central finite differences."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"


def f(w):
    return 0.5 * (w - 2.0) ** 2


def fd_grad(w, eps=1e-6):
    return (f(w + eps) - f(w - eps)) / (2 * eps)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-015")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []
    eta, beta = 0.1, 0.9

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    w, v = 0.0, 0.0
    g0 = fd_grad(w)
    v = beta * v + g0
    close("l1 v after step1", v, lv["l1"]["answer"]["value"], tol=1e-4)
    w = w - eta * v
    close("l2 w1", w, lv["l2"]["answer"]["value"])
    g1 = fd_grad(w)
    v = beta * v + g1
    close("l3 v after step2", v, lv["l3"]["answer"]["value"], tol=1e-4)
    w = w - eta * v
    close("l4 w2", w, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL aim-015:", fails)
        sys.exit(1)
    print("PASS aim-015: momentum iterates + finite-difference gradient")


if __name__ == "__main__":
    main()