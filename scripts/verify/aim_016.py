#!/usr/bin/env python3
"""Independent verification of aim-016: CNN feature-map sizes and parameter count
recomputed from the layer hyperparameters."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-016")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def eq(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got}, stored {exp}")
        if not ok:
            fails.append(name)

    n, k, s, filters, cin = 8, 3, 1, 4, 1
    conv_size = (n - k) // s + 1
    pool_size = conv_size // 2
    flatten = pool_size * pool_size * filters
    params = (k * k * cin + 1) * filters

    eq("l1 conv spatial size", conv_size, lv["l1"]["answer"]["value"])
    eq("l2 conv depth", filters, lv["l2"]["answer"]["value"])
    eq("l3 pool spatial size", pool_size, lv["l3"]["answer"]["value"])
    eq("l4 flatten length", flatten, lv["l4"]["answer"]["value"])
    eq("l5 conv params", params, lv["l5"]["answer"]["value"])

    if fails:
        print("FAIL aim-016:", fails)
        sys.exit(1)
    print("PASS aim-016: CNN sizes and parameter count recomputed")


if __name__ == "__main__":
    main()