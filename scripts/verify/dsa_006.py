#!/usr/bin/env python3
"""Independent verification of dsa-006 by running real heap build + extract-max."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"


def sift_down(a, n, i):
    swaps = 0
    while True:
        l, r, big = 2 * i + 1, 2 * i + 2, i
        if l < n and a[l] > a[big]:
            big = l
        if r < n and a[r] > a[big]:
            big = r
        if big == i:
            break
        a[i], a[big] = a[big], a[i]
        swaps += 1
        i = big
    return swaps


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-006")
    lv = {x["id"]: x for x in prob["levels"]}
    a = [3, 9, 5, 1, 12, 7, 15]
    n = len(a)
    initial = a[:]

    build_swaps = 0
    for i in range(n // 2 - 1, -1, -1):
        build_swaps += sift_down(a, n, i)
    heap_after_build = a[:]
    # heap property check
    for i in range(n):
        for c in (2 * i + 1, 2 * i + 2):
            if c < n:
                assert a[i] >= a[c], "max-heap property violated"

    extract_swaps = 0
    size = n
    full_states = [heap_after_build[:]]
    for _ in range(2):
        a[0], a[size - 1] = a[size - 1], a[0]
        extract_swaps += 1
        size -= 1
        extract_swaps += sift_down(a, size, 0)
        full_states.append(a[:])
    heap_portion = a[:size]

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 heap after build", [str(x) for x in heap_after_build], lv["l1"]["answer"]["values"])
    check("l2 build swaps", build_swaps, lv["l2"]["answer"]["value"])
    check("l3 heap portion after 2 extracts", [str(x) for x in heap_portion], lv["l3"]["answer"]["values"])
    check("l4 extract swaps (incl root swaps)", extract_swaps, lv["l4"]["answer"]["value"])
    check("visual steps", [initial] + full_states, prob["visual"]["steps"])

    if fails:
        print("FAIL dsa-006:", fails)
        sys.exit(1)
    print("PASS dsa-006: real heap operations confirm build, extracts and swap counts")


if __name__ == "__main__":
    main()
