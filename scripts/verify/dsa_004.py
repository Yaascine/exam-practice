#!/usr/bin/env python3
"""Independent verification of dsa-004 by running a real selection sort."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"


def selection_sort(a):
    a = a[:]
    n = len(a)
    states = [a[:]]
    swaps = comps = skipped = 0
    for i in range(n - 1):
        m = i
        for j in range(i + 1, n):
            comps += 1
            if a[j] < a[m]:
                m = j
        if m != i:
            a[i], a[m] = a[m], a[i]
            swaps += 1
        else:
            skipped += 1
        states.append(a[:])
    return states, swaps, comps, skipped


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-004")
    lv = {x["id"]: x for x in prob["levels"]}
    arr = [10, 33, 27, 14, 35, 19]
    states, swaps, comps, skipped = selection_sort(arr)
    assert states[-1] == sorted(arr), "selection sort did not sort"

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 state after pass i=1", [str(x) for x in states[2]], lv["l1"]["answer"]["values"])
    check("l2 total swaps", swaps, lv["l2"]["answer"]["value"])
    check("l3 total comparisons", comps, lv["l3"]["answer"]["value"])
    check("l4 skipped-swap passes", skipped, lv["l4"]["answer"]["value"])
    check("visual steps", states, prob["visual"]["steps"])

    if fails:
        print("FAIL dsa-004:", fails)
        sys.exit(1)
    print("PASS dsa-004: real selection sort confirms scans, swaps and skips")


if __name__ == "__main__":
    main()
