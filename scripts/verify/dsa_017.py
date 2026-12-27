#!/usr/bin/env python3
"""Independent verification of dsa-017 by executing the real recursive Fibonacci."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-017")
    lv = {x["id"]: x for x in prob["levels"]}
    stats = {"calls": 0, "base": 0, "g2": 0}

    def g(n):
        stats["calls"] += 1
        if n == 2:
            stats["g2"] += 1
        if n < 2:
            stats["base"] += 1
            return n
        return g(n - 1) + g(n - 2)

    value = g(6)
    # cross-check value against iterative Fibonacci
    a, b = 0, 1
    for _ in range(6):
        a, b = b, a + b
    assert value == a, "recursive value disagrees with iterative Fibonacci"

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 g(6)", value, lv["l1"]["answer"]["value"])
    check("l2 total calls", stats["calls"], lv["l2"]["answer"]["value"])
    check("l3 base-case calls", stats["base"], lv["l3"]["answer"]["value"])
    check("l4 evaluations of g(2)", stats["g2"], lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL dsa-017:", fails)
        sys.exit(1)
    print("PASS dsa-017: real recursion confirms value and call-tree counts")


if __name__ == "__main__":
    main()
