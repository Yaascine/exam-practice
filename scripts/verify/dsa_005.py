#!/usr/bin/env python3
"""Independent verification of dsa-005 by running a real bottom-up merge sort."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"


def merge_sort_bottom_up(a):
    a = a[:]
    n = len(a)
    comps_by_size = {}
    level_states = {}
    size = 2
    while size <= n:
        total_c = 0
        for lo in range(0, n, size):
            mid = lo + size // 2 - 1
            hi = min(lo + size - 1, n - 1)
            if mid >= hi:
                continue
            L, R = a[lo:mid + 1], a[mid + 1:hi + 1]
            i = j = 0
            k = lo
            while i < len(L) and j < len(R):
                total_c += 1
                if L[i] <= R[j]:
                    a[k] = L[i]; i += 1
                else:
                    a[k] = R[j]; j += 1
                k += 1
            while i < len(L):
                a[k] = L[i]; i += 1; k += 1
            while j < len(R):
                a[k] = R[j]; j += 1; k += 1
        comps_by_size[size] = total_c
        level_states[size] = a[:]
        size *= 2
    return a, comps_by_size, level_states


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-005")
    lv = {x["id"]: x for x in prob["levels"]}
    arr = [31, 14, 25, 7, 42, 19, 3, 36]
    final, comps, states = merge_sort_bottom_up(arr)
    assert final == sorted(arr), "merge sort did not sort"

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 after pair-merge level", [str(x) for x in states[2]], lv["l1"]["answer"]["values"])
    check("l2 final-merge comparisons", comps[8], lv["l2"]["answer"]["value"])
    check("l3 total comparisons", sum(comps.values()), lv["l3"]["answer"]["value"])
    check("l4 sorted array", [str(x) for x in final], lv["l4"]["answer"]["values"])
    check("visual steps", [arr, states[2], states[4], final], prob["visual"]["steps"])

    if fails:
        print("FAIL dsa-005:", fails)
        sys.exit(1)
    print("PASS dsa-005: real bottom-up merge sort confirms level states and comparison counts")


if __name__ == "__main__":
    main()
