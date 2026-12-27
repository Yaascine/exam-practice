#!/usr/bin/env python3
"""Independent verification of dsa-003 by running a real insertion sort."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"


def insertion_sort(a):
    a = a[:]
    states = [a[:]]
    shifts = zero_shift_iters = front_placements = 0
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        it_shifts = 0
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
            it_shifts += 1
        a[j + 1] = key
        shifts += it_shifts
        if it_shifts == 0:
            zero_shift_iters += 1
        if j + 1 == 0:
            front_placements += 1
        states.append(a[:])
    return states, shifts, zero_shift_iters, front_placements


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-003")
    lv = {x["id"]: x for x in prob["levels"]}
    arr = [8, 3, 5, 7, 2, 9]
    states, shifts, zero_iters, front = insertion_sort(arr)
    assert states[-1] == sorted(arr), "insertion sort did not sort"

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 state after i=3", [str(x) for x in states[3]], lv["l1"]["answer"]["values"])
    check("l2 total shifts", shifts, lv["l2"]["answer"]["value"])
    check("l3 zero-shift iterations", zero_iters, lv["l3"]["answer"]["value"])
    check("l4 keys placed at index 0", front, lv["l4"]["answer"]["value"])
    check("visual steps", states, prob["visual"]["steps"])

    if fails:
        print("FAIL dsa-003:", fails)
        sys.exit(1)
    print("PASS dsa-003: real insertion sort confirms shifts and placements")


if __name__ == "__main__":
    main()
