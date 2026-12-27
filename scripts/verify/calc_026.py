#!/usr/bin/env python3
"""Independent verification of calc-026 (Fourier transform of the rect pulse,
convention F(w) = integral f(t) e^{-i w t} dt). The transform is computed by
Simpson integration of cos/sin parts and compared with the stored expression;
the first positive zero is located numerically. Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"
PI = math.pi


def simpson(f, a, b, n=20000):
    if n % 2:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


def ev(expr, **vars):
    env = {"__builtins__": {}, "sin": math.sin, "cos": math.cos, "sqrt": math.sqrt,
           "exp": math.exp, "abs": abs, "pi": math.pi, "e": math.e}
    env.update(vars)
    return eval(expr.replace("^", "**"), env)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-026")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    # f(t) = 1 on (-1,1): F(w) = int cos(wt) dt - i int sin(wt) dt
    def Fnum(w):
        re = simpson(lambda t: math.cos(w * t), -1, 1)
        im = simpson(lambda t: math.sin(w * t), -1, 1)
        return re, im

    close("l1 F(0) = pulse area", Fnum(0.0)[0], lv["l1"]["answer"]["value"])
    for w in (0.5, 1.0, 2.0, 3.0):
        re, im = Fnum(w)
        close(f"l2 F expr at w={w}", re, ev(lv["l2"]["answer"]["expr"], w=w))
        close(f"imaginary part zero at w={w}", im, 0, tol=1e-9)

    # l3: first positive zero is pi
    re_pi, _ = Fnum(PI)
    close("F(pi) = 0", re_pi, 0, tol=1e-6)
    positive_before = all(Fnum(w)[0] > 0 for w in (0.3, 1.0, 2.0, 3.0))
    negative_after = Fnum(PI + 0.2)[0] < 0
    ok = positive_before and negative_after and abs(lv["l3"]["answer"]["value"] - PI) < 1e-9
    print(f"  {'PASS' if ok else 'FAIL'} l3 first positive zero at pi")
    if not ok:
        fails.append("l3 first zero")

    close("l4 F(1)", Fnum(1.0)[0], lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL calc-026:", fails)
        sys.exit(1)
    print("PASS calc-026: numerical transform confirms expression, zero and sample values")


if __name__ == "__main__":
    main()
