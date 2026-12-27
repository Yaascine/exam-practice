#!/usr/bin/env python3
"""Independent verification of dsa-019 by building the real recursion tree."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"


def build_tree(n, level, nodes):
    nodes.append((level, n))
    if n == 1:
        return 1
    total = n  # local work
    for _ in range(3):
        total += build_tree(n // 2, level + 1, nodes)
    return total


def recurrence(n):
    if n == 1:
        return 1
    return 3 * recurrence(n // 2) + n


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-019")
    lv = {x["id"]: x for x in prob["levels"]}
    nodes = []
    total = build_tree(16, 0, nodes)
    assert total == recurrence(16), "tree sum disagrees with recurrence"
    depth = max(l for l, _ in nodes)
    leaves = sum(1 for l, s in nodes if s == 1)
    level2_work = sum(s for l, s in nodes if l == 2)

    # visual tree: root T(16), three T(8) children, nine T(4) grandchildren
    vt = prob["visual"]["tree"]
    visual_ok = (
        vt["label"] == "T(16)"
        and len(vt["children"]) == 3
        and all(c["label"] == "T(8)" and len(c["children"]) == 3 for c in vt["children"])
        and all(g["label"] == "T(4)" for c in vt["children"] for g in c["children"])
    )

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 leaf level", depth, lv["l1"]["answer"]["value"])
    check("l2 leaf count", leaves, lv["l2"]["answer"]["value"])
    check("l3 T(16)", total, lv["l3"]["answer"]["value"])
    check("l4 level-2 work", level2_work, lv["l4"]["answer"]["value"])
    check("visual tree structure", visual_ok, True)

    if fails:
        print("FAIL dsa-019:", fails)
        sys.exit(1)
    print("PASS dsa-019: real recursion tree confirms depth, leaves and work")


if __name__ == "__main__":
    main()
