#!/usr/bin/env python3
"""Independent verification of aim-017: temperature-scaled softmax recomputed,
including the low-temperature (greedy) limit."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

Z = [2.0, 1.0, 0.0]


def softmax_top(logits):
    exps = [math.exp(v) for v in logits]
    s = sum(exps)
    return exps[0] / s, s


def stable_top(logits):
    m = max(logits)
    exps = [math.exp(v - m) for v in logits]
    return exps[0] / sum(exps)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-017")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []
    T = 2.0

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    scaled = [v / T for v in Z]
    p_top, s = softmax_top(scaled)
    close("l1 scaled top logit", scaled[0], lv["l1"]["answer"]["value"])
    close("l2 normalizer", s, lv["l2"]["answer"]["value"])
    close("l3 top-token prob", p_top, lv["l3"]["answer"]["value"])

    # Low-temperature limit -> greedy (probability 1 on the max logit).
    p_small = stable_top([v / 1e-6 for v in Z])
    close("l4 T->0 limit", p_small, lv["l4"]["answer"]["value"], tol=1e-6)

    if fails:
        print("FAIL aim-017:", fails)
        sys.exit(1)
    print("PASS aim-017: temperature softmax and greedy limit recomputed")


if __name__ == "__main__":
    main()