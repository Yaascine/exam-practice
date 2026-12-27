#!/usr/bin/env python3
"""Independent verification of dld-034. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-034")
    lv = levels(prob)
    ck = Checker("dld-034")

    # transition table (A MSB): A00,B01,C10 ; state 11 unused
    def nextstate(s, x):
        a, b = bits(s, 2)
        if (a, b) == (0, 0): return ((0, 1) if x else (0, 0)), 0
        if (a, b) == (0, 1): return ((0, 1) if x else (1, 0)), 0
        if (a, b) == (1, 0): return ((0, 1) if x else (0, 0)), x
        return (0, 0), 0
    for lid, idx in [("l1", 0), ("l2", 1)]:
        node = bparse(lv[lid]["answer"]["expr"])
        ok = True
        for s in (0, 1, 2):
            for x in (0, 1):
                ns, _ = nextstate(s, x)
                env = dict(zip(["A", "B", "x"], bits(s, 2) + (x,)))
                if beval(node, env) != ns[idx]: ok = False
        ck.ok(f"{lid} D equation matches next-state bit{idx}", ok)
    nodez = bparse(lv["l3"]["answer"]["expr"])
    okz = True
    for s in (0, 1, 2):
        for x in (0, 1):
            _, o = nextstate(s, x)
            env = dict(zip(["A", "B", "x"], bits(s, 2) + (x,)))
            if beval(nodez, env) != o: okz = False
    ck.ok("l3 z equation matches output", okz)
    s = 0; outs = []
    for x in [1, 0, 1, 0, 1]:
        ns, o = nextstate(s, x); s = ns[0] * 2 + ns[1]; outs.append(str(o))
    check_seq(ck, "l4 outputs", outs, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
