#!/usr/bin/env python3
"""Independent verification of dld-035. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-035")
    lv = levels(prob)
    ck = Checker("dld-035")

    # states A00,B01,C11 ; state 10 unused
    def nextstate(s, x):
        a, b = bits(s, 2)
        if (a, b) == (0, 0): return ((0, 1) if x else (0, 0)), 0
        if (a, b) == (0, 1): return ((1, 1) if x else (0, 0)), 0
        if (a, b) == (1, 1): return ((1, 1) if x else (0, 0)), (1 if not x else 0)
        return (0, 0), 0
    def exc(q, qn):
        if q == 0: return (qn, None)   # J=qn, K=don't care
        return (None, 1 - qn)          # J=don't care, K=1-qn
    # check JA on rows where A=0, KA on rows where A=1
    for lid, ff, which in [("l1", 0, "J"), ("l2", 0, "K")]:
        node = bparse(lv[lid]["answer"]["expr"])
        ok = True
        for s in (0, 1, 3):
            for x in (0, 1):
                ns, _ = nextstate(s, x)
                a = bits(s, 2)[0]
                j, k = exc(a, ns[0])
                want = j if which == "J" else k
                if want is None: continue
                env = dict(zip(["A", "B", "x"], bits(s, 2) + (x,)))
                if beval(node, env) != want: ok = False
        ck.ok(f"{lid} {which}_A equation matches excitation", ok)
    nodez = bparse(lv["l3"]["answer"]["expr"])
    okz = True
    for s in (0, 1, 3):
        for x in (0, 1):
            _, o = nextstate(s, x)
            env = dict(zip(["A", "B", "x"], bits(s, 2) + (x,)))
            if beval(nodez, env) != o: okz = False
    ck.ok("l3 z equation matches output", okz)
    s = 0; outs = []
    for x in [1, 1, 0, 1, 1, 0]:
        ns, o = nextstate(s, x); s = ns[0] * 2 + ns[1]; outs.append(str(o))
    check_seq(ck, "l4 outputs", outs, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
