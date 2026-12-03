"""
Uji otomatis mesin matematika.
Jalankan:  python tests/test_solver.py     (atau: python -m pytest)
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sympy import Rational

from core.examples import EXAMPLES
from core.solver import OPS, _cmp, parse_number, solve


def test_contoh_wajib():
    for ex in EXAMPLES:
        sol = solve(ex["kind"], parse_number(ex["a"], "a"), parse_number(ex["b"], "b"),
                    ex["op"], parse_number(ex["c"], "c"))
        assert sol.hp_text == ex["expected"], (ex, sol.hp_text)


def _member(pcs, x):
    """Keanggotaan x pada potongan interval (aritmetika Fraction agar cepat)."""
    for lo, hi, lc, hc in pcs:
        ok_lo = lo is None or (x > lo or (lc and x == lo))
        ok_hi = hi is None or (x < hi or (hc and x == hi))
        if ok_lo and ok_hi:
            return True
    return False


def test_brute_force():
    """Bandingkan HP dengan evaluasi langsung pada banyak titik x untuk semua kombinasi."""
    from fractions import Fraction as F
    from sympy import oo
    from core.solver import pieces
    vals = [Rational(v) for v in ("-4", "-2", "-1", "-1/2", "0", "1/2", "2", "7/3")]
    xs = [F(k, 4) for k in range(-80, 81)]
    count = 0
    for kind in ("linear", "abs"):
        for a, b, c, op in itertools.product(vals, vals, vals, OPS):
            sol = solve(kind, a, b, op, c)
            pcs = [(None if lo == -oo else F(int(lo.p), int(lo.q)),
                    None if hi == oo else F(int(hi.p), int(hi.q)), lc, hc)
                   for lo, hi, lc, hc in pieces(sol.result)]
            fa, fb, fc = (F(int(v.p), int(v.q)) for v in (a, b, c))
            crit = [(fc - fb) / fa, (-fc - fb) / fa] if fa != 0 else []
            for x in xs + crit:
                u = fa * x + fb
                u = abs(u) if kind == "abs" else u
                truth = {"<": u < fc, "≤": u <= fc, ">": u > fc, "≥": u >= fc}[op]
                assert _member(pcs, x) == truth, (kind, a, b, op, c, x, sol.hp_text)
            count += 1
    print(f"brute force OK: {count} kombinasi")


def test_validasi():
    for bad in ("", "abc", "1/0", "1..2", "--3"):
        try:
            parse_number(bad, "a")
        except ValueError:
            continue
        raise AssertionError(f"seharusnya error: {bad!r}")
    assert parse_number("1,5", "a") == Rational(3, 2)
    assert parse_number("-1/2", "a") == Rational(-1, 2)


if __name__ == "__main__":
    test_contoh_wajib(); print("contoh wajib OK")
    test_validasi(); print("validasi OK")
    test_brute_force()
