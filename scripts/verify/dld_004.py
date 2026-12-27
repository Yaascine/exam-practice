#!/usr/bin/env python3
"""Independent verification of dld-004. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-004")
    lv = levels(prob)
    ck = Checker("dld-004")

    vn = ["A1", "A0", "B1", "B0"]
    G = lambda a1, a0, b1, b0: int((a1 * 2 + a0) > (b1 * 2 + b0))
    on = on_set(G, 4)
    check_int(ck, "l1 count A>B", len(on), lv["l1"]["answer"])
    check_boolean(ck, "l2 G expr", lv["l2"]["answer"], G, vn)
    check_int(ck, "l3 minimal literals", min_sop_literals(on, [], 4), lv["l3"]["answer"])
    check_int(ck, "l4 G(01,10)", G(0, 1, 1, 0), lv["l4"]["answer"])
    if prob.get("visual", {}).get("kind") == "kmap":
        ck.check("visual minterms", on, prob["visual"]["minterms"])

    ck.finish()

if __name__ == "__main__":
    main()
