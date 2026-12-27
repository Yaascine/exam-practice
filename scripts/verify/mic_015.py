#!/usr/bin/env python3
"""Independent verification of mic-015 (common-base with base resistance).

Full 3-node nodal analysis (base, emitter, collector) with R_B at the base;
R_out with the input zeroed. ngspice cross-check with forced emitter current.
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "microelectronics.json"

NETLIST = """mic-015 CB with base resistance
VCC vcc 0 5
RC vcc dn {RC}
VSEN dn c 0
VEE ee 0 -5
IEE e ee {IE}
RB b 0 {RB}
Q1 c b e NPN
VIN in 0 DC 0 AC 1
CIN in x 1
RSIG x e {Rsig}
.model NPN NPN BF={beta} IS=1e-16
.options TEMP=28.5675
.control
op
print i(vsen)
ac lin 1 1000 1000
print v(c)/v(in)
print -v(e)/i(vin)
.endc
.end
"""


def close(a, b, rel=1e-6, abs_=1e-12):
    return abs(a - b) <= max(abs_, rel * abs(b))


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))) / M[r][r]
    return x


def spice_check(netlist, expected, tol=1e-2):
    if shutil.which("ngspice") is None:
        print("  SKIP ngspice: not installed")
        return []
    with tempfile.TemporaryDirectory() as td:
        cir = pathlib.Path(td) / "p.cir"
        cir.write_text(netlist)
        out = subprocess.run(["ngspice", "-b", str(cir)], capture_output=True, text=True, timeout=60).stdout
    vals = {}
    for line in out.splitlines():
        m = re.match(r"^\s*(\S+)\s*=\s*([-+]?\d+\.?\d*(?:[eE][-+]?\d+)?)", line)
        if m:
            vals[m.group(1)] = float(m.group(2))
    fails = []
    for name, exp in expected.items():
        got = vals.get(name)
        if got is None:
            print(f"  FAIL  ngspice {name}: not found in output")
            fails.append(name)
            continue
        ok = abs(got - exp) <= max(1e-9, tol * abs(exp))
        print(f"  {'PASS' if ok else 'FAIL'}  ngspice {name}: {got:.9g} (expected {exp:.9g})")
        if not ok:
            fails.append(name)
    return fails


def main():
    data = json.loads(DATA.read_text())
    prob = next(p for p in data["problems"] if p["id"] == "mic-015")
    par = prob["params"]
    IC, beta, RB, RC, Rsig, VT = par["IC"], par["beta"], par["RB"], par["RC"], par["Rsig"], par["VT"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    if not par["VCE"] > 0.2:
        failures.append("not in forward active at the stated bias")
    gm = IC / VT
    rpi = beta / gm

    # Unknowns [v_b, v_e, v_c], v_sig = 1 through Rsig.
    A = [
        [1 / RB + 1 / rpi, -1 / rpi, 0.0],
        [-(1 / rpi + gm), 1 / Rsig + 1 / rpi + gm, 0.0],
        [gm, -gm, 1 / RC],
    ]
    vb, ve, vc = solve(A, [0.0, 1 / Rsig, 0.0])
    isig = (1 - ve) / Rsig
    Rin = ve / isig
    check("l1 R_in", Rin, levels["l1"]["answer"]["value"])
    check("l2 A_v", vc / ve, levels["l2"]["answer"]["value"])
    check("l3 G_v", vc, levels["l3"]["answer"]["value"])
    check("l3 mistake detector", vc / ve, levels["l3"]["answer"]["mistakes"][0]["value"])

    # R_out: input zeroed, controlled source off (v_be = 0 with v_sig = 0).
    Rout = RC
    check("l4 R_out", Rout, levels["l4"]["answer"]["value"])

    par["IE"] = IC * (beta + 1) / beta
    failures += spice_check(NETLIST.format(**par), {
        "i(vsen)": IC, "v(c)/v(in)": vc, "-v(e)/i(vin)": Rin,
    })

    if failures:
        print(f"FAIL mic-015: {failures}")
        sys.exit(1)
    print("PASS mic-015: all 4 levels independently verified")


if __name__ == "__main__":
    main()
