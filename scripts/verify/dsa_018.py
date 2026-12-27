#!/usr/bin/env python3
"""Independent verification of dsa-018 by executing the real Tower of Hanoi."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"


def hanoi(n, frm, to, aux, moves):
    if n == 0:
        return
    hanoi(n - 1, frm, aux, to, moves)
    moves.append((frm, to, n))  # (from, to, disk number)
    hanoi(n - 1, aux, to, frm, moves)


def legal_check(moves, n):
    pegs = {"A": list(range(n, 0, -1)), "B": [], "C": []}
    for frm, to, disk in moves:
        assert pegs[frm] and pegs[frm][-1] == disk, "moved wrong disk"
        assert not pegs[to] or pegs[to][-1] > disk, "illegal placement"
        pegs[frm].pop()
        pegs[to].append(disk)
    assert pegs["C"] == list(range(n, 0, -1)), "did not finish on target"


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-018")
    lv = {x["id"]: x for x in prob["levels"]}
    m3, m5 = [], []
    hanoi(3, "A", "C", "B", m3)
    hanoi(5, "A", "C", "B", m5)
    legal_check(m3, 3)
    legal_check(m5, 5)
    seq3 = [f"{a}-{b}" for a, b, _ in m3]
    smallest_moves = sum(1 for _, _, d in m5 if d == 1)
    # growth check: M(n) = 2^n - 1, ratio -> 2 (exponential)
    counts = []
    for n in range(1, 9):
        mv = []
        hanoi(n, "A", "C", "B", mv)
        counts.append(len(mv))
    assert counts == [2**n - 1 for n in range(1, 9)], "move count formula mismatch"
    ratios = [counts[i + 1] / counts[i] for i in range(len(counts) - 1)]
    exponential = abs(ratios[-1] - 2) < 0.02

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 move sequence n=3", seq3, lv["l1"]["answer"]["values"])
    check("l2 moves n=5", len(m5), lv["l2"]["answer"]["value"])
    check("l3 growth is exponential", exponential, True)
    check("l3 complexity string", lv["l3"]["answer"]["value"], "O(2^n)")
    check("l4 smallest-disk moves n=5", smallest_moves, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL dsa-018:", fails)
        sys.exit(1)
    print("PASS dsa-018: real Hanoi execution confirms sequence, counts and growth")


if __name__ == "__main__":
    main()
