"""
Mesin matematika MATH SOLVER.

Seluruh perhitungan memakai bilangan rasional eksak (SymPy Rational) sehingga
tidak ada galat pembulatan. Himpunan penyelesaian (HP) direpresentasikan
sebagai himpunan SymPy (Interval, Union, FiniteSet, EmptySet, Reals).

Ide utama harga mutlak (berlaku untuk semua kombinasi a, c, dan operator):
    |u| < c  atau  |u| <= c  ->  (u op c)  IRISAN  (-u op c)
    |u| > c  atau  |u| >= c  ->  (u op c)  GABUNGAN (-u op c)
Karena setiap kasus hanyalah pertidaksamaan linear, kasus c < 0, c = 0, dan
a = 0 otomatis tertangani dengan benar tanpa percabangan khusus.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import sympy as sp
from sympy import FiniteSet, Interval, Rational, S, Union, oo

OPS = ["<", "≤", ">", "≥"]
FLIP = {"<": ">", "≤": "≥", ">": "<", "≥": "≤"}      # tanda saat dibagi bilangan negatif
LATEX_OP = {"<": "<", "≤": r"\le", ">": ">", "≥": r"\ge"}


class InputError(ValueError):
    """Kesalahan input pengguna (pesan sudah ramah dibaca)."""


@dataclass
class Step:
    text: str          # penjelasan langkah (teks biasa)
    math: str = ""     # rumus LaTeX (opsional)


@dataclass
class Solution:
    kind: str                  # "linear" atau "abs"
    a: Rational
    b: Rational
    c: Rational
    op: str
    steps: list
    result: sp.Basic           # himpunan SymPy
    problem_text: str
    problem_latex: str

    @property
    def hp_text(self) -> str:
        return set_text(self.result)

    @property
    def hp_latex(self) -> str:
        return set_latex(self.result)


# --------------------------------------------------------------------------
# Parsing & format angka
# --------------------------------------------------------------------------
def parse_number(text, name: str) -> Rational:
    """Ubah teks (3, -2.5, 1,5, 1/2) menjadi Rational; lempar InputError bila salah."""
    raw = (text or "").strip().replace("−", "-").replace(" ", "").replace(",", ".")
    if not raw:
        raise InputError(f"Nilai {name} belum diisi.")
    m = re.fullmatch(r"([+-]?\d+(?:\.\d+)?)(?:/([+-]?\d+(?:\.\d+)?))?", raw)
    if not m:
        raise InputError(
            f"Nilai {name} tidak valid: '{text}'. Gunakan bilangan seperti 3, -2.5, atau 1/2."
        )
    value = Rational(m.group(1))
    if m.group(2) is not None:
        den = Rational(m.group(2))
        if den == 0:
            raise InputError(f"Nilai {name} tidak valid: penyebut tidak boleh nol.")
        value = value / den
    if abs(value) > 10**9:
        raise InputError(f"Nilai {name} terlalu besar (maksimal 1.000.000.000).")
    return value


def num_text(v) -> str:
    if v == oo:
        return "∞"
    if v == -oo:
        return "-∞"
    return str(int(v)) if v.is_Integer else f"{v.p}/{v.q}"


def num_latex(v) -> str:
    if v == oo:
        return r"\infty"
    if v == -oo:
        return r"-\infty"
    return sp.latex(v)


def _num(v, latex: bool) -> str:
    return num_latex(v) if latex else num_text(v)


def coef_x(a, latex: bool = False) -> str:
    """Suku 'ax' dengan penulisan rapi (1x -> x, -1x -> -x)."""
    if a == 1:
        return "x"
    if a == -1:
        return "-x"
    if latex or a.is_Integer:
        return f"{_num(a, latex)}x"
    return f"({num_text(a)})x"


def lin(a, b, latex: bool = False) -> str:
    """Ekspresi 'ax + b' yang rapi."""
    if a == 0:
        return _num(b, latex)
    s = coef_x(a, latex)
    if b > 0:
        s += f" + {_num(b, latex)}"
    elif b < 0:
        s += f" - {_num(-b, latex)}"
    return s


def problem_strings(kind, a, b, op, c):
    """Kembalikan (teks, latex) untuk soal."""
    if kind == "abs":
        return (f"|{lin(a, b)}| {op} {num_text(c)}",
                rf"\left|{lin(a, b, True)}\right| {LATEX_OP[op]} {num_latex(c)}")
    return (f"{lin(a, b)} {op} {num_text(c)}",
            f"{lin(a, b, True)} {LATEX_OP[op]} {num_latex(c)}")


# --------------------------------------------------------------------------
# Himpunan -> potongan interval -> teks
# --------------------------------------------------------------------------
def pieces(s):
    """Ubah himpunan SymPy menjadi list (lo, hi, lo_tutup, hi_tutup), terurut."""
    if s == S.EmptySet:
        return []
    if s == S.Reals:
        return [(-oo, oo, False, False)]
    if isinstance(s, Interval):
        return [(s.start, s.end, not s.left_open, not s.right_open)]
    if isinstance(s, FiniteSet):
        return [(v, v, True, True) for v in sorted(s)]
    if isinstance(s, Union):
        out = []
        for part in s.args:
            out += pieces(part)
        return sorted(out, key=lambda p: float(p[0]))
    raise ValueError(f"Himpunan tidak dikenali: {s}")


def _fmt_set(s, nf, empty, reals, cup, brace_l, brace_r):
    ps = pieces(s)
    if not ps:
        return empty
    if len(ps) == 1 and ps[0][0] == -oo and ps[0][1] == oo:
        return reals
    parts = []
    for lo, hi, lc, hc in ps:
        if lo == hi:
            parts.append(f"{brace_l}{nf(lo)}{brace_r}")
        else:
            parts.append(f"{'[' if lc else '('}{nf(lo)}, {nf(hi)}{']' if hc else ')'}")
    return cup.join(parts)


def set_text(s) -> str:
    return _fmt_set(s, num_text, "∅", "ℝ", " ∪ ", "{", "}")


def set_latex(s) -> str:
    return _fmt_set(s, num_latex, r"\emptyset", r"\mathbb{R}", r" \cup ", r"\{", r"\}")


# --------------------------------------------------------------------------
# Inti perhitungan
# --------------------------------------------------------------------------
def _cmp(left, op, right) -> bool:
    return bool({"<": left < right, "≤": left <= right,
                 ">": left > right, "≥": left >= right}[op])


def _ray(op, r):
    """Himpunan x op r."""
    return {"<": Interval.open(-oo, r), "≤": Interval(-oo, r),
            ">": Interval.open(r, oo), "≥": Interval(r, oo)}[op]


def solve_linear_set(a, b, op, c):
    """Himpunan penyelesaian ax + b (op) c."""
    if a == 0:                                   # x hilang: tinggal membandingkan bilangan
        return S.Reals if _cmp(b, op, c) else S.EmptySet
    r = (c - b) / a
    return _ray(op if a > 0 else FLIP[op], r)    # a < 0 -> tanda dibalik


def _linear_chain(a, b, op, c):
    """Rantai LaTeX penyelesaian ax + b (op) c, untuk ditampilkan per kasus."""
    L = LATEX_OP
    chain = [f"{lin(a, b, True)} {L[op]} {num_latex(c)}"]
    if a != 0:
        if b != 0:
            chain.append(f"{coef_x(a, True)} {L[op]} {num_latex(c - b)}")
        o = op if a > 0 else FLIP[op]
        chain.append(f"x {L[o]} {num_latex((c - b) / a)}")
    out = [chain[0]]
    for item in chain[1:]:
        if item != out[-1]:
            out.append(item)
    return out


# --------------------------------------------------------------------------
# Penyelesaian + langkah-langkah
# --------------------------------------------------------------------------
def solve_linear(a, b, op, c) -> Solution:
    """Selesaikan ax + b (op) c beserta langkah-langkahnya."""
    p_text, p_latex = problem_strings("linear", a, b, op, c)
    L = LATEX_OP
    result = solve_linear_set(a, b, op, c)
    steps = [Step("Tuliskan pertidaksamaan linear yang akan diselesaikan.", p_latex)]

    if a == 0:
        steps.append(Step("Koefisien a = 0, sehingga suku x hilang dan pertidaksamaan "
                          "menjadi perbandingan dua bilangan biasa.",
                          f"{num_latex(b)} {L[op]} {num_latex(c)}"))
        if _cmp(b, op, c):
            steps.append(Step("Pernyataan tersebut BENAR untuk setiap x, sehingga semua "
                              "bilangan real adalah penyelesaian."))
        else:
            steps.append(Step("Pernyataan tersebut SALAH untuk setiap x, sehingga tidak "
                              "ada bilangan real yang menjadi penyelesaian."))
    else:
        r = (c - b) / a
        o = op if a > 0 else FLIP[op]
        if b != 0:
            steps.append(Step(f"Pindahkan konstanta ke ruas kanan: kurangi kedua ruas "
                              f"dengan {num_text(b)}.",
                              f"{coef_x(a, True)} {L[op]} {num_latex(c - b)}"))
        if a != 1:
            if a > 0:
                txt = (f"Bagi kedua ruas dengan {num_text(a)}. Karena pembagi positif, "
                       f"tanda pertidaksamaan tetap ({op}).")
            else:
                txt = (f"Bagi kedua ruas dengan {num_text(a)}. Karena pembagi NEGATIF, "
                       f"tanda pertidaksamaan DIBALIK dari {op} menjadi {o}.")
            steps.append(Step(txt, f"x {L[o]} {num_latex(r)}"))

    steps.append(Step("Himpunan penyelesaian (HP) dalam notasi interval:",
                      f"HP = {set_latex(result)}"))
    return Solution("linear", a, b, c, op, steps, result, p_text, p_latex)


def solve_abs(a, b, op, c) -> Solution:
    """Selesaikan |ax + b| (op) c beserta langkah-langkahnya (dua kasus)."""
    p_text, p_latex = problem_strings("abs", a, b, op, c)
    L = LATEX_OP
    intersect = op in ("<", "≤")
    arrow = r"\quad\Rightarrow\quad"

    set1 = solve_linear_set(a, b, op, c)         # Kasus 1:  ax + b (op) c
    set2 = solve_linear_set(-a, -b, op, c)       # Kasus 2: -(ax+b) (op) c
    result = set1.intersect(set2) if intersect else set1.union(set2)

    steps = [Step("Tuliskan pertidaksamaan harga mutlak yang akan diselesaikan.", p_latex)]

    # Aturan penggabungan kedua kasus
    if intersect:
        steps.append(Step(
            f"Untuk tanda {op}, harga mutlak diubah menjadi DUA syarat yang harus "
            "terpenuhi sekaligus: ekspresi di dalamnya (Kasus 1) DAN lawannya (Kasus 2). "
            "Hasil kedua kasus digabung dengan IRISAN (∩).",
            rf"\left|u\right| {L[op]} c \iff u {L[op]} c \ \wedge\ -u {L[op]} c"))
    else:
        steps.append(Step(
            f"Untuk tanda {op}, cukup salah satu dari dua syarat terpenuhi: ekspresi di "
            "dalamnya (Kasus 1) ATAU lawannya (Kasus 2). "
            "Hasil kedua kasus digabung dengan GABUNGAN (∪).",
            rf"\left|u\right| {L[op]} c \iff u {L[op]} c \ \vee\ -u {L[op]} c"))

    # Catatan kasus khusus
    if c < 0:
        steps.append(Step("Catatan: c bernilai negatif, sedangkan harga mutlak selalu ≥ 0. "
                          + ("Maka |u| tidak mungkin lebih kecil (atau sama dengan) bilangan "
                             "negatif, sehingga HP kosong." if intersect else
                             "Maka |u| selalu lebih besar dari bilangan negatif, sehingga "
                             "semua bilangan real memenuhi.")))
    elif c == 0:
        note = {"<": "|u| < 0 mustahil sehingga HP kosong.",
                "≤": "|u| ≤ 0 hanya terpenuhi saat u = 0, sehingga HP berupa satu titik.",
                ">": "|u| > 0 terpenuhi untuk semua u kecuali u = 0.",
                "≥": "|u| ≥ 0 selalu benar sehingga HP adalah seluruh bilangan real."}[op]
        steps.append(Step("Catatan: c = 0. " + note))
    if a == 0:
        steps.append(Step("Catatan: koefisien a = 0, sehingga ekspresi di dalam harga "
                          "mutlak adalah konstanta dan kedua kasus tidak memuat x."))

    # Dua kasus
    chain1 = _linear_chain(a, b, op, c)
    steps.append(Step("Kasus 1: gunakan ekspresi di dalam harga mutlak apa adanya.",
                      rf" {arrow} ".join(chain1) + rf"{arrow} HP_1 = {set_latex(set1)}"))
    chain2 = [rf"-\left({lin(a, b, True)}\right) {L[op]} {num_latex(c)}"] + \
        _linear_chain(-a, -b, op, c)
    steps.append(Step("Kasus 2: gunakan lawan dari ekspresi tersebut, -(ax + b). "
                      "Jika kedua ruas dibagi bilangan negatif, tanda dibalik.",
                      rf" {arrow} ".join(chain2) + rf"{arrow} HP_2 = {set_latex(set2)}"))

    # Penggabungan
    sym = r"\cap" if intersect else r"\cup"
    name = "irisan" if intersect else "gabungan"
    steps.append(Step(f"Gabungkan kedua kasus dengan {name}.",
                      rf"HP = HP_1 {sym} HP_2 = {set_latex(set1)} {sym} "
                      rf"{set_latex(set2)} = {set_latex(result)}"))
    steps.append(Step("Himpunan penyelesaian (HP) dalam notasi interval:",
                      f"HP = {set_latex(result)}"))
    return Solution("abs", a, b, c, op, steps, result, p_text, p_latex)


def solve(kind, a, b, op, c) -> Solution:
    """Pintu masuk tunggal: kind = 'linear' atau 'abs'."""
    return solve_abs(a, b, op, c) if kind == "abs" else solve_linear(a, b, op, c)
