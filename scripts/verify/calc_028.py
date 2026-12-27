#!/usr/bin/env python3
"""Independent verification of calc-028 (Fourier transform of e^{-t^2},
convention F(w) = integral f(t) e^{-i w t} dt). Transform by Simpson
(truncation at |t|=8, tail < 1e-27); inversion check integrates the verified
transform expression over all frequencies. Stdlib only."""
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
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-028")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    T = 8.0
    f = lambda t: math.exp(-t * t)

    def Fnum(w):
        re = simpson(lambda t: f(t) * math.cos(w * t), -T, T)
        im = -simpson(lambda t: f(t) * math.sin(w * t), -T, T)
        return re, im

    close("l1 F(0) = sqrt(pi)", Fnum(0.0)[0], lv["l1"]["answer"]["value"])
    for w in (0.7, 2.0, 3.5):
        re, im = Fnum(w)
        close(f"l2 F expr at w={w}", re, ev(lv["l2"]["answer"]["expr"], w=w))
        close(f"imaginary part zero at w={w}", im, 0, tol=1e-9)

    close("l3 F(2)", Fnum(2.0)[0], lv["l3"]["answer"]["value"])

    # l4: inversion at t=0: (1/2pi) * integral of the (verified) transform
    I = simpson(lambda w: ev(lv["l2"]["answer"]["expr"], w=w), -40, 40, n=40000)
    close("l4 inversion at 0", I / (2 * PI), lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL calc-028:", fails)
        sys.exit(1)
    print("PASS calc-028: numerical Gaussian transform and inversion check confirm all levels")


if __name__ == "__main__":
    main()
