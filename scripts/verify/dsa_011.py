#!/usr/bin/env python3
"""Independent verification of dsa-011 by running real binary search (all targets)."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

ARR = [3, 9, 14, 21, 27, 33, 42, 58, 61, 74, 89]


def binary_search(a, target):
    lo, hi = 0, len(a) - 1
    mids = []
    while lo <= hi:
        mid = (lo + hi) // 2
        mids.append(mid)
        if a[mid] == target:
            return mid, mids
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1, mids


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-011")
    lv = {x["id"]: x for x in prob["levels"]}
    idx, mids = binary_search(ARR, 74)
    # worst case over every integer target in a range covering present and absent keys
    worst = max(len(binary_search(ARR, t)[1]) for t in range(0, 101))

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 probed indices", [str(m) for m in mids], lv["l1"]["answer"]["values"])
    check("l2 probe count", len(mids), lv["l2"]["answer"]["value"])
    check("l3 returned index", idx, lv["l3"]["answer"]["value"])
    check("l4 worst-case probes", worst, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL dsa-011:", fails)
        sys.exit(1)
    print("PASS dsa-011: real binary search confirms probes, index and worst case")


if __name__ == "__main__":
    main()
