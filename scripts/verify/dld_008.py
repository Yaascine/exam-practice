#!/usr/bin/env python3
"""Independent verification of dld-008. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-008")
    lv = levels(prob)
    ck = Checker("dld-008")

    lit = {0, 2, 3, 5, 6, 7, 8, 9}
    check_int(ck, "l1 lit digit count", len(lit), lv["l1"]["answer"])
    node = bparse(lv["l2"]["answer"]["expr"])
    ok = all(beval(node, dict(zip(["A", "B", "C", "D"], bits(d, 4)))) == int(d in lit) for d in range(10))
    ck.ok("l2 expr matches segment a on digits 0-9", ok)
    on = sorted(lit); dc = list(range(10, 16))
    ck.check("l2 minimal literals", min_sop_literals(on, dc, 4), lv["l2"]["answer"]["literals"])
    off = [str(d) for d in sorted(set(range(10)) - lit)]
    check_seq(ck, "l3 off digits", off, lv["l3"]["answer"])
    check_int(ck, "l4 dont-care count", len(dc), lv["l4"]["answer"])
    if prob.get("visual", {}).get("kind") == "kmap":
        ck.check("visual minterms", on, prob["visual"]["minterms"])
        ck.check("visual dontcares", dc, prob["visual"]["dontcares"])

    ck.finish()

if __name__ == "__main__":
    main()
