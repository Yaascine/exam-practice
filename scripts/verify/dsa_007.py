#!/usr/bin/env python3
"""Independent verification of dsa-007 by running real Lomuto quicksort."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-007")
    lv = {x["id"]: x for x in prob["levels"]}
    a = [17, 4, 29, 11, 38, 23, 8, 31]
    initial = a[:]
    stats = {"calls": 0, "first": None}

    def partition(lo, hi):
        pivot = a[hi]
        i = lo - 1
        swaps = 0
        for j in range(lo, hi):
            if a[j] <= pivot:
                i += 1
                if i != j:
                    a[i], a[j] = a[j], a[i]
                    swaps += 1
        if i + 1 != hi:
            a[i + 1], a[hi] = a[hi], a[i + 1]
            swaps += 1
        return i + 1, swaps

    def quicksort(lo, hi):
        if lo < hi:
            stats["calls"] += 1
            p, swaps = partition(lo, hi)
            if stats["first"] is None:
                stats["first"] = (a[:], p, swaps)
            quicksort(lo, p - 1)
            quicksort(p + 1, hi)

    quicksort(0, len(a) - 1)
    assert a == sorted(initial), "quicksort did not sort"
    first_arr, pivot_idx, first_swaps = stats["first"]

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 array after first partition", [str(x) for x in first_arr], lv["l1"]["answer"]["values"])
    check("l2 first pivot index", pivot_idx, lv["l2"]["answer"]["value"])
    check("l3 first-partition distinct swaps", first_swaps, lv["l3"]["answer"]["value"])
    check("l4 partition calls (size>=2)", stats["calls"], lv["l4"]["answer"]["value"])
    check("visual steps", [initial, first_arr, a], prob["visual"]["steps"])

    if fails:
        print("FAIL dsa-007:", fails)
        sys.exit(1)
    print("PASS dsa-007: real Lomuto quicksort confirms partition, pivot and call count")


if __name__ == "__main__":
    main()
