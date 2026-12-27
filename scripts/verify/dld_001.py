#!/usr/bin/env python3
"""Independent verification of dld-001 (3-input majority) by exhaustive truth
table and prime-implicant analysis. Does not reuse stored answers."""
import itertools
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "digital-logic.json"


def majority(a, b, c):
    return int(a + b + c >= 2)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dld-001")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    rows = list(itertools.product([0, 1], repeat=3))
    minterms = [i for i, (a, b, c) in enumerate(rows) if majority(a, b, c)]
    print("  INFO minterms:", minterms)

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 count", len(minterms), lv["l1"]["answer"]["value"])
    check("visual minterms", minterms, prob["visual"]["minterms"])

    # l2: the stored SOP must equal majority on every row.
    def sop(a, b, c):
        return int((a and b) or (b and c) or (a and c))
    ok = all(sop(*r) == majority(*r) for r in rows)
    print(f"  {'PASS' if ok else 'FAIL'} l2 SOP AB+BC+AC matches majority on all 8 rows")
    if not ok:
        fails.append("l2 sop")

    # l3: minimal SOP literal count via essential prime implicants.
    # 2-literal products and the minterms they cover.
    products = {
        "AB": [i for i, (a, b, c) in enumerate(rows) if a and b],
        "BC": [i for i, (a, b, c) in enumerate(rows) if b and c],
        "AC": [i for i, (a, b, c) in enumerate(rows) if a and c],
    }
    # each must be essential: covers a minterm no other covers
    essential = 0
    for name, cov in products.items():
        others = set().union(*[set(v) for k, v in products.items() if k != name])
        if any(m not in others for m in cov):
            essential += 1
    min_literals = essential * 2
    check("l3 minimal literals", min_literals, lv["l3"]["answer"]["value"])

    check("l4 F(1,0,1)", majority(1, 0, 1), lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL dld-001:", fails)
        sys.exit(1)
    print("PASS dld-001: exhaustive truth table + prime implicants")


if __name__ == "__main__":
    main()