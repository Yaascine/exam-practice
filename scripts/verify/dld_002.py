#!/usr/bin/env python3
"""Independent verification of dld-002. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-002")
    lv = levels(prob)
    ck = Checker("dld-002")

    raw = 7 + 8
    check_int(ck, "l1 raw binary sum", raw, lv["l1"]["answer"])
    corr = 6 if raw > 9 else 0
    check_int(ck, "l2 correction constant", corr, lv["l2"]["answer"])
    corrected = raw + corr
    seq = [format(corrected >> 4, "04b"), format(corrected & 15, "04b")]
    # sanity: corrected BCD must encode the original decimal sum
    ck.ok("l3 BCD encodes 15", (corrected >> 4) * 10 + (corrected & 15) == raw)
    check_seq(ck, "l3 corrected BCD digits", seq, lv["l3"]["answer"])
    cnt = sum(1 for a in range(10) for b in range(10) if a + b > 9)
    check_int(ck, "l4 pairs needing correction", cnt, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
