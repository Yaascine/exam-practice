#!/usr/bin/env python3
"""Independent verification of aim-018: single-query attention recomputed from
the query/key/value vectors (dot-product scores, softmax, weighted sum)."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

Q = (1.0, 0.0)
KEYS = [(1.0, 1.0), (0.0, 2.0)]
VALUES = [(2.0, 0.0), (0.0, 4.0)]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-018")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    scores = [dot(Q, k) for k in KEYS]
    exps = [math.exp(s) for s in scores]
    total = sum(exps)
    weights = [e / total for e in exps]
    context = [sum(weights[i] * VALUES[i][d] for i in range(2)) for d in range(2)]

    close("l1 score q.k1", scores[0], lv["l1"]["answer"]["value"])
    close("l2 weight on key1", weights[0], lv["l2"]["answer"]["value"])
    close("l3 context x", context[0], lv["l3"]["answer"]["value"])
    close("l4 context y", context[1], lv["l4"]["answer"]["value"])
    close("weights sum to 1", sum(weights), 1.0)

    if fails:
        print("FAIL aim-018:", fails)
        sys.exit(1)
    print("PASS aim-018: attention scores, weights and context recomputed")


if __name__ == "__main__":
    main()