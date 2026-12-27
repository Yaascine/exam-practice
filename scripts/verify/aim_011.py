#!/usr/bin/env python3
"""Independent verification of aim-011: gradient descent iterates recomputed,
with the gradient checked by central finite differences."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"


def f(w):
    return (w - 3.0) ** 2


def fd_grad(w, eps=1e-6):
    return (f(w + eps) - f(w - eps)) / (2 * eps)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-011")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []
    eta = 0.25

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    w0 = 1.0
    g0 = fd_grad(w0)
    close("l1 grad at w0 (finite diff)", g0, lv["l1"]["answer"]["value"], tol=1e-4)
    w1 = w0 - eta * g0
    close("l2 w1", w1, lv["l2"]["answer"]["value"])
    g1 = fd_grad(w1)
    w2 = w1 - eta * g1
    close("l3 w2", w2, lv["l3"]["answer"]["value"])
    close("l4 f(w2)", f(w2), lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL aim-011:", fails)
        sys.exit(1)
    print("PASS aim-011: gradient-descent iterates + finite-difference gradient")


if __name__ == "__main__":
    main()