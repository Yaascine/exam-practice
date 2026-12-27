#!/usr/bin/env python3
"""Independent verification of dsa-012 by building a real BST."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

INSERTS = [41, 18, 63, 9, 27, 52, 77, 34, 58]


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


def search_path(t, k):
    path = []
    while t:
        path.append(t.key)
        if k == t.key:
            return path
        t = t.left if k < t.key else t.right
    return path


def height(t):
    if t is None:
        return -1
    return 1 + max(height(t.left), height(t.right))


def leaves(t):
    if t is None:
        return 0
    if t.left is None and t.right is None:
        return 1
    return leaves(t.left) + leaves(t.right)


def tree_matches(t, spec):
    if t is None:
        return spec is None
    if spec is None or str(t.key) != spec["label"]:
        return False
    kids = spec.get("children", [])
    left = t.left
    right = t.right
    # visual lists children left-to-right; match by key sets
    have = [x for x in (left, right) if x]
    if len(have) != len(kids):
        return False
    for child, cs in zip(have, kids):
        if not tree_matches(child, cs):
            return False
    return True


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-012")
    lv = {x["id"]: x for x in prob["levels"]}
    root = None
    for k in INSERTS:
        root = insert(root, k)

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 inorder", [str(k) for k in inorder(root)], lv["l1"]["answer"]["values"])
    check("l2 search path for 58", [str(k) for k in search_path(root, 58)], lv["l2"]["answer"]["values"])
    check("l3 height (edges)", height(root), lv["l3"]["answer"]["value"])
    check("l4 leaf count", leaves(root), lv["l4"]["answer"]["value"])
    check("visual tree matches BST", tree_matches(root, prob["visual"]["tree"]), True)

    if fails:
        print("FAIL dsa-012:", fails)
        sys.exit(1)
    print("PASS dsa-012: real BST confirms traversal, path, height and leaves")


if __name__ == "__main__":
    main()
