#!/usr/bin/env python3
"""Independent verification of dsa-023 by compiling and running the real C++ loops."""
import json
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
  for (int i = 0; i < n; i++)
    for (int j = 0; j < i; j++)
      count++;
  printf("%lld\n", count);
  return 0;
}
"""


def run_cpp(n, exe):
    out = subprocess.run([exe, str(n)], capture_output=True, text=True, check=True)
    return int(out.stdout.strip())


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-023")
    lv = {x["id"]: x for x in prob["levels"]}
    with tempfile.TemporaryDirectory() as td:
        src = pathlib.Path(td) / "t.cpp"
        exe = pathlib.Path(td) / "t"
        src.write_text(CPP)
        subprocess.run(["g++", "-std=c++17", "-O2", str(src), "-o", str(exe)], check=True)
        c10 = run_cpp(10, exe)
        c100 = run_cpp(100, exe)
        # growth: T(2n)/T(n) = 4 + 2/(n-1) -> 4 from above (quadratic)
        r1 = run_cpp(2000, exe) / run_cpp(1000, exe)
        r2 = run_cpp(4000, exe) / run_cpp(2000, exe)
    quadratic = abs(r2 - 4) < 0.01 and abs(r2 - 4) < abs(r1 - 4)

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 count n=10", c10, lv["l1"]["answer"]["value"])
    check("l2 complexity string", lv["l2"]["answer"]["value"], "O(n^2)")
    check("l2 quadratic growth confirmed", quadratic, True)
    check("l3 doubling factor", round(r2), lv["l3"]["answer"]["value"])
    check("l4 count n=100", c100, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL dsa-023:", fails)
        sys.exit(1)
    print("PASS dsa-023: compiled C++ loops confirm counts and quadratic growth")


if __name__ == "__main__":
    main()
