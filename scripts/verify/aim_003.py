#!/usr/bin/env python3
"""Independent verification of aim-003: out-of-bag probabilities recomputed from
first principles (independent Bernoulli misses), plus the large-n limit."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-003")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []
    n = 5

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    p_miss_one = 1.0 - 1.0 / n
    p_oob = p_miss_one ** n
    p_inbag = 1.0 - p_oob
    e_oob = n * p_oob
    limit = math.exp(-1.0)

    close("l1 miss one draw", p_miss_one, lv["l1"]["answer"]["value"])
    close("l2 OOB prob", p_oob, lv["l2"]["answer"]["value"])
    close("l3 in-bag prob", p_inbag, lv["l3"]["answer"]["value"])
    close("l4 expected OOB count", e_oob, lv["l4"]["answer"]["value"])
    close("l5 large-n limit", limit, lv["l5"]["answer"]["value"], tol=1e-6)
    # Cross-check the limit numerically for a large n.
    big = (1.0 - 1.0 / 100000) ** 100000
    close("l5 limit vs numeric n=1e5", big, limit, tol=1e-4)

    if fails:
        print("FAIL aim-003:", fails)
        sys.exit(1)
    print("PASS aim-003: OOB probabilities and limit recomputed")


if __name__ == "__main__":
    main()