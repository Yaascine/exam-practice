#!/usr/bin/env python3
"""Independent verification of dld-015. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-015")
    lv = levels(prob)
    ck = Checker("dld-015")

    CD = [(1, 0), (1, 1), (0, 0), (0, 1), (1, 1), (1, 0)]
    q = 0; trace = []; prev = None; changes = 0; ch0 = 0
    for c, d in CD:
        if c == 1: q = d
        trace.append(str(q))
        if prev is not None and q != prev:
            changes += 1
            if c == 0: ch0 += 1
        prev = q
    check_int(ck, "l1 Q interval2", int(trace[1]), lv["l1"]["answer"])
    check_seq(ck, "l2 Q trace", trace, lv["l2"]["answer"])
    check_int(ck, "l3 changes", changes, lv["l3"]["answer"])
    check_int(ck, "l4 changes while C=0", ch0, lv["l4"]["answer"])
    if prob.get("visual", {}).get("kind") == "timing":
        sig = {s["name"]: s["values"] for s in prob["visual"]["signals"]}
        ck.check("visual Q", [int(x) for x in trace], sig["Q"])

    ck.finish()

if __name__ == "__main__":
    main()
