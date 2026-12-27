#!/usr/bin/env python3
"""Independent verification of dsa-016 by running real double hashing."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

M = 13
KEYS = [19, 32, 45, 58, 71]


def h1(k):
    return k % M


def h2(k):
    return 11 - (k % 11)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-016")
    lv = {x["id"]: x for x in prob["levels"]}
    table = [None] * M
    probes = {}
    collisions = 0
    for k in KEYS:
        i = 0
        seq = []
        while True:
            s = (h1(k) + i * h2(k)) % M
            seq.append(s)
            if table[s] is None:
                break
            collisions += 1
            i += 1
        table[s] = k
        probes[k] = seq

    load = len(KEYS) / M
    stored = lv["l4"]["answer"]["value"]
    rel = lv["l4"]["answer"].get("rel", 0.03)

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 probe sequence for 45", [str(s) for s in probes[45]], lv["l1"]["answer"]["values"])
    check("l2 final slot of 58", probes[58][-1], lv["l2"]["answer"]["value"])
    check("l3 total collisions", collisions, lv["l3"]["answer"]["value"])
    ok = abs(load - stored) <= rel * abs(load)
    print(f"  {'PASS' if ok else 'FAIL'} l4 load factor: {load:.6f} (stored {stored})")
    if not ok:
        fails.append("l4 load factor")

    if fails:
        print("FAIL dsa-016:", fails)
        sys.exit(1)
    print("PASS dsa-016: real double hashing confirms probes, collisions and load factor")


if __name__ == "__main__":
    main()
