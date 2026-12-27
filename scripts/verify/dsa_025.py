#!/usr/bin/env python3
"""Independent verification of dsa-025 by simulating Amdahl's law with exact fractions."""
import json
import pathlib
import sys
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

P = Fraction(4, 5)  # parallel fraction 0.8


def runtime(n):
    """Execution time on N processors, single-processor time = 1."""
    return (1 - P) + P / n


def speedup(n):
    return 1 / runtime(n)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-025")
    lv = {x["id"]: x for x in prob["levels"]}
    s4 = speedup(4)
    smax = 1 / (1 - P)  # limit as N -> infinity
    # solve S(N) = 4 exactly by scanning integer processor counts
    n_for_4 = next(n for n in range(1, 10000) if speedup(n) == 4)
    serial = 1 - P

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    def check_dec(name, got, ans):
        rel = ans.get("rel", 0.03)
        ok = abs(float(got) - ans["value"]) <= rel * abs(float(got))
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {float(got):.6f} (stored {ans['value']})")
        if not ok:
            fails.append(name)

    check_dec("l1 speedup N=4", s4, lv["l1"]["answer"])
    check("l2 max speedup", int(smax), lv["l2"]["answer"]["value"])
    check("l3 N for speedup 4", n_for_4, lv["l3"]["answer"]["value"])
    check_dec("l4 serial fraction", serial, lv["l4"]["answer"])

    if fails:
        print("FAIL dsa-025:", fails)
        sys.exit(1)
    print("PASS dsa-025: exact Amdahl simulation confirms speedups and serial fraction")


if __name__ == "__main__":
    main()
