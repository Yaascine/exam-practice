#!/usr/bin/env python3
"""Independent verification of dsa-024 by compiling and running the real C++ loops."""
import json
import math
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

CPP = r"""
#include <cstdio>
#include <cstdlib>
int main(int argc, char** argv) {
  int n = atoi(argv[1]);
  long long count = 0;
  int outer = 0;
  for (int i = 1; i < n; i *= 2) {
    outer++;
    for (int j = 0; j < n; j++)
      count++;
  }
  printf("%d %lld\n", outer, count);
  return 0;
}
"""


def run_cpp(n, exe):
    out = subprocess.run([exe, str(n)], capture_output=True, text=True, check=True)
    outer, count = out.stdout.split()
    return int(outer), int(count)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-024")
    lv = {x["id"]: x for x in prob["levels"]}
    with tempfile.TemporaryDirectory() as td:
        src = pathlib.Path(td) / "t.cpp"
        exe = pathlib.Path(td) / "t"
        src.write_text(CPP)
        subprocess.run(["g++", "-std=c++17", "-O2", str(src), "-o", str(exe)], check=True)
        outer1024, count1024 = run_cpp(1024, exe)
        outer1000, count1000 = run_cpp(1000, exe)
        # growth: T(n)/(n log2 n) constant for powers of two -> Theta(n log n)
        ratios = []
        for k in range(4, 14):
            n = 2**k
            _, c = run_cpp(n, exe)
            ratios.append(c / (n * math.log2(n)))
    nlogn = max(ratios) - min(ratios) < 1e-9

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 outer iterations n=1024", outer1024, lv["l1"]["answer"]["value"])
    check("l2 count n=1024", count1024, lv["l2"]["answer"]["value"])
    check("l3 complexity string", lv["l3"]["answer"]["value"], "O(n log n)")
    check("l3 n-log-n growth confirmed", nlogn, True)
    check("l4 count n=1000", count1000, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL dsa-024:", fails)
        sys.exit(1)
    print("PASS dsa-024: compiled C++ loops confirm trip counts and n log n growth")


if __name__ == "__main__":
    main()
