#!/usr/bin/env python3
"""Independent verification of dsa-013 by real BST insertion + successor deletion."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

INSERTS = [33, 14, 49, 8, 25, 41, 60, 19, 37, 55]


class Node:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None


def insert(t, k):
    if t is None:
        return Node(k)
    if k < t.key:
        t.left = insert(t.left, k)
    else:
        t.right = insert(t.right, k)
    return t


def inorder(t):
    return inorder(t.left) + [t.key] + inorder(t.right) if t else []


def delete(t, k):
    if t is None:
        return None
    if k < t.key:
        t.left = delete(t.left, k)
    elif k > t.key:
        t.right = delete(t.right, k)
    else:
        if t.left is None:
            return t.right
        if t.right is None:
            return t.left
        s = t.right
        while s.left:
            s = s.left
        t.key = s.key
        t.right = delete(t.right, s.key)
    return t


def size(t):
    return 0 if t is None else 1 + size(t.left) + size(t.right)


def tree_matches(t, spec):
    if t is None or spec is None:
        return t is None and spec is None
    if str(t.key) != spec["label"]:
        return False
    kids = spec.get("children", [])
    have = [x for x in (t.left, t.right) if x]
    if len(have) != len(kids):
        return False
    return all(tree_matches(c, cs) for c, cs in zip(have, kids))


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-013")
    lv = {x["id"]: x for x in prob["levels"]}
    root = None
    for k in INSERTS:
        root = insert(root, k)
    initial = None
    for k in INSERTS:
        initial = insert(initial, k)
    before = inorder(root)
    # inorder successor of 33 = next key in sorted order
    succ = min(k for k in before if k > 33)
    root = delete(root, 33)
    after = inorder(root)

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 inorder before", [str(k) for k in before], lv["l1"]["answer"]["values"])
    check("l2 successor of 33", succ, lv["l2"]["answer"]["value"])
    check("l3 inorder after", [str(k) for k in after], lv["l3"]["answer"]["values"])
    check("l4 left-subtree size of new root", size(root.left), lv["l4"]["answer"]["value"])
    check("visual tree matches initial BST", tree_matches(initial, prob["visual"]["tree"]), True)

    if fails:
        print("FAIL dsa-013:", fails)
        sys.exit(1)
    print("PASS dsa-013: real BST deletion confirms successor and resulting tree")


if __name__ == "__main__":
    main()
