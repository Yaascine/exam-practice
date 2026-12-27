#!/usr/bin/env python3
"""Independent verification of dsa-002 by running a real bubble sort."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"


def bubble_sort(a):
    a = a[:]
    n = len(a)
    states = [a[:]]
    swaps = comps = passes = 0
    for k in range(1, n):
        swapped = False
        for j in range(n - k):
            comps += 1
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swaps += 1
                swapped = True
        passes += 1
        states.append(a[:])
        if not swapped:
            break
    return states, swaps, passes, comps


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-002")
    lv = {x["id"]: x for x in prob["levels"]}
    arr = [6, 3, 8, 2, 5]
    states, swaps, passes, comps = bubble_sort(arr)
    assert states[-1] == sorted(arr), "bubble sort did not sort"

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 pass-1 state", [str(x) for x in states[1]], lv["l1"]["answer"]["values"])
    check("l2 total swaps", swaps, lv["l2"]["answer"]["value"])
    check("l3 passes executed", passes, lv["l3"]["answer"]["value"])
    check("l4 total comparisons", comps, lv["l4"]["answer"]["value"])
    check("visual steps", states, prob["visual"]["steps"])

    if fails:
        print("FAIL dsa-002:", fails)
        sys.exit(1)
    print("PASS dsa-002: real bubble sort confirms passes, swaps and comparisons")


if __name__ == "__main__":
    main()
