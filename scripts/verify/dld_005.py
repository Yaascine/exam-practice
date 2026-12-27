#!/usr/bin/env python3
"""Independent verification of dld-005. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-005")
    lv = levels(prob)
    ck = Checker("dld-005")

    gray = lambda d: d ^ (d >> 1)
    inp = 5 + 3
    seq = [format(inp, "04b"), format(gray(5), "04b")]
    check_seq(ck, "l1 digit 5 codes", seq, lv["l1"]["answer"])
    # check output bits on valid inputs only (others are don't-cares)
    for lid, bit in [("l2", 0), ("l3", 2)]:
        node = bparse(lv[lid]["answer"]["expr"])
        ok = True
        for v in range(3, 13):
            env = dict(zip(["A", "B", "C", "D"], bits(v, 4)))
            if beval(node, env) != ((gray(v - 3) >> bit) & 1): ok = False
        ck.ok(f"{lid} expr matches Gray bit{bit} on valid inputs", ok)
        on = [v for v in range(3, 13) if (gray(v - 3) >> bit) & 1]
        dc = [v for v in range(16) if not (3 <= v <= 12)]
        ck.check(f"{lid} minimal literals", min_sop_literals(on, dc, 4), lv[lid]["answer"]["literals"])
    check_int(ck, "l4 dont-care count", 16 - 10, lv["l4"]["answer"])
    if prob.get("visual", {}).get("kind") == "truth-table":
        rows = prob["visual"]["rows"]; outs = prob["visual"]["outputs"]
        ok = True
        for i, r in enumerate(rows):
            v = int("".join(map(str, r)), 2); g = gray(v - 3)
            for o in outs:
                bit = {"W": 3, "X": 2, "Y": 1, "Z": 0}[o["name"]]
                if o["values"][i] != ((g >> bit) & 1): ok = False
        ck.ok("visual truth-table matches converter", ok)

    ck.finish()

if __name__ == "__main__":
    main()
