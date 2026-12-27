#!/usr/bin/env python3
"""Independent verification of dld-017. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-017")
    lv = levels(prob)
    ck = Checker("dld-017")

    q = 0; trace = []
    for _ in range(6):
        q = 1 - q; trace.append(str(q))
    check_int(ck, "l1 Q first edge", int(trace[0]), lv["l1"]["answer"])
    check_seq(ck, "l2 Q trace", trace, lv["l2"]["answer"])
    check_int(ck, "l3 divide ratio", 2, lv["l3"]["answer"])
    check_int(ck, "l4 count Q=1", trace.count("1"), lv["l4"]["answer"])
    if prob.get("visual", {}).get("kind") == "timing":
        sig = {s["name"]: s["values"] for s in prob["visual"]["signals"]}
        ck.check("visual Q", [int(x) for x in trace], sig["Q"])

    ck.finish()

if __name__ == "__main__":
    main()
