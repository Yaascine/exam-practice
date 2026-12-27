#!/usr/bin/env python3
"""Independent verification of dsa-015 by running real linear-probing insertion."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

M = 11
KEYS = [22, 33, 44, 12, 55, 27]


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-015")
    lv = {x["id"]: x for x in prob["levels"]}
    table = [None] * M
    probes = {}
    total_probes = 0
    for k in KEYS:
        s = k % M
        seq = []
        while table[s] is not None:
            seq.append(s)
            s = (s + 1) % M
        seq.append(s)
        table[s] = k
        probes[k] = seq
        total_probes += len(seq)

    # longest cluster of occupied slots, wrap-around allowed
    occ = [x is not None for x in table]
    longest = 0
    if all(occ):
        longest = M
    else:
        run = 0
        for i in range(2 * M):
            if occ[i % M]:
                run += 1
                longest = max(longest, run)
            else:
                run = 0
        longest = min(longest, M)

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 probe sequence for 12", [str(s) for s in probes[12]], lv["l1"]["answer"]["values"])
    check("l2 final slot of 55", probes[55][-1], lv["l2"]["answer"]["value"])
    check("l3 total probes", total_probes, lv["l3"]["answer"]["value"])
    check("l4 longest cluster", longest, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL dsa-015:", fails)
        sys.exit(1)
    print("PASS dsa-015: real linear probing confirms probes, slots and cluster")


if __name__ == "__main__":
    main()
