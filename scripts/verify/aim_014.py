#!/usr/bin/env python3
"""Independent verification of aim-014: gradient checking by finite differences
for f(w)=w^3, and equivalence of the stored expression 3*w^2 with the numerical
derivative at several sample points."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"


def f(w):
    return w ** 3


def fd(w, h=1e-5):
    return (f(w + h) - f(w - h)) / (2 * h)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-014")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []
    w, h = 2.0, 0.01

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    close("l1 f(w+h)", f(w + h), lv["l1"]["answer"]["value"])
    close("l2 f(w-h)", f(w - h), lv["l2"]["answer"]["value"])
    central = (f(w + h) - f(w - h)) / (2 * h)
    close("l3 central difference", central, lv["l3"]["answer"]["value"])

    # l4 is an expression answer; verify it equals the derivative numerically.
    expr = lv["l4"]["answer"]["expr"]
    ok_expr = expr.replace(" ", "") == "3*w^2"
    print(f"  {'PASS' if ok_expr else 'FAIL'} l4 expr is 3*w^2: stored '{expr}'")
    if not ok_expr:
        fails.append("l4 expr form")
    for sample in [0.5, 1.0, 2.0, 3.0, -1.5]:
        analytic = 3 * sample * sample
        close(f"l4 derivative at w={sample}", analytic, fd(sample), tol=1e-4)

    if fails:
        print("FAIL aim-014:", fails)
        sys.exit(1)
    print("PASS aim-014: finite-difference gradient check + expression equivalence")


if __name__ == "__main__":
    main()