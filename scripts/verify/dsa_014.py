#!/usr/bin/env python3
"""Independent verification of dsa-014 by running real chained hashing."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

M = 7
KEYS = [24, 11, 38, 5, 19, 32, 46]


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-014")
    lv = {x["id"]: x for x in prob["levels"]}
    table = [[] for _ in range(M)]
    for k in KEYS:
        table[k % M].append(k)

    longest = max(len(c) for c in table)
    empty = sum(1 for c in table if not c)
    # successful search cost: position (1-based) of each key in its chain
    total_comps = sum(pos + 1 for c in table for pos in range(len(c)))

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 chain at slot 4", [str(k) for k in table[4]], lv["l1"]["answer"]["values"])
    check("l2 longest chain", longest, lv["l2"]["answer"]["value"])
    check("l3 empty slots", empty, lv["l3"]["answer"]["value"])
    check("l4 total successful-search comparisons", total_comps, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL dsa-014:", fails)
        sys.exit(1)
    print("PASS dsa-014: real chained hash table confirms chains and search cost")


if __name__ == "__main__":
    main()
