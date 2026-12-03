"""
Visualisasi MATH SOLVER (Matplotlib): grafik fungsi dan garis bilangan.
Setiap fungsi mengembalikan bytes PNG agar mudah ditampilkan & dimasukkan ke PDF.
"""
from __future__ import annotations

import io
import math

import matplotlib

matplotlib.use("Agg")  # backend tanpa jendela, aman untuk server
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from sympy import oo  # noqa: E402

from .solver import Solution, lin, num_text, pieces  # noqa: E402

NAVY = "#0B2545"
BLUE = "#1D4E89"
LIGHT = "#2FA8E0"      # aksen biru muda: daerah penyelesaian
CORAL = "#E4572E"      # garis y = c agar kontras


# --------------------------------------------------------------------------
# Utilitas
# --------------------------------------------------------------------------
def _png(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return buf.getvalue()


def _finite_ends(pcs):
    """Ujung-ujung hingga dari potongan interval -> [(nilai_float, label)]."""
    out = {}
    for lo, hi, _, _ in pcs:
        for v in (lo, hi):
            if v not in (oo, -oo):
                out[float(v)] = num_text(v)
    return sorted(out.items())


def _intersections(sol: Solution):
    """Absis titik potong y = f(x) dengan y = c."""
    a, b, c = sol.a, sol.b, sol.c
    if a == 0:
        return []
    if sol.kind == "linear":
        return [(c - b) / a]
    if c > 0:
        return [(c - b) / a, (-c - b) / a]
    if c == 0:
        return [-b / a]
    return []


def x_window(sol: Solution):
    """Rentang sumbu x yang memuat semua titik penting dengan margin."""
    pts = [float(p) for p in _intersections(sol)]
    if sol.kind == "abs" and sol.a != 0:
        pts.append(float(-sol.b / sol.a))                      # titik puncak V
    pts += [v for v, _ in _finite_ends(pieces(sol.result))]
    if not pts:
        return -5.0, 5.0
    lo, hi = min(pts), max(pts)
    span = max(hi - lo, 2.0)
    pad = max(span * 0.6, 2.0)
    return lo - pad, hi + pad


def _draw_pieces(ax, pcs, xlim, y, lw=7, clip=False):
    """Gambar daerah penyelesaian pada ketinggian y:
    garis tebal, bulatan penuh (tutup) / kosong (buka), panah untuk tak hingga."""
    span = xlim[1] - xlim[0]
    for lo, hi, lc, hc in pcs:
        left = xlim[0] if lo == -oo else float(lo)
        right = xlim[1] if hi == oo else float(hi)
        if lo != hi:
            ax.plot([left, right], [y, y], color=LIGHT, lw=lw, solid_capstyle="butt",
                    zorder=5, clip_on=clip)
        for end, inf, closed, side in ((left, lo == -oo, lc, -1), (right, hi == oo, hc, 1)):
            if inf:   # panah menunjukkan daerah berlanjut tanpa batas
                ax.annotate("", xy=(end, y), xytext=(end - side * span * 0.05, y),
                            arrowprops=dict(arrowstyle="-|>", color=LIGHT, lw=lw / 2.2,
                                            mutation_scale=22),
                            zorder=5, annotation_clip=False)
            else:     # bulatan penuh = termasuk, bulatan kosong = tidak termasuk
                ax.plot(end, y, "o", ms=12, mfc=LIGHT if closed else "white",
                        mec=BLUE, mew=2.4, zorder=7, clip_on=False)


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#8AA0B8")
    ax.tick_params(colors=NAVY)


# --------------------------------------------------------------------------
# Grafik y = f(x) dan y = c
# --------------------------------------------------------------------------
def graph_png(sol: Solution) -> bytes:
    a, b, c = float(sol.a), float(sol.b), float(sol.c)
    xmin, xmax = x_window(sol)
    xs = np.linspace(xmin, xmax, 1000)
    ys = a * xs + b
    if sol.kind == "abs":
        ys = np.abs(ys)
    expr = lin(sol.a, sol.b)
    f_label = f"y = |{expr}|" if sol.kind == "abs" else f"y = {expr}"
    pcs = pieces(sol.result)

    fig, ax = plt.subplots(figsize=(8, 4.6))
    # Pita tipis daerah penyelesaian di sepanjang sumbu x
    for lo, hi, _, _ in pcs:
        left = xmin if lo == -oo else float(lo)
        right = xmax if hi == oo else float(hi)
        if lo == hi:
            ax.axvline(left, color=LIGHT, ls=":", lw=1.8, alpha=.8)
        else:
            ax.axvspan(left, right, color=LIGHT, alpha=0.13, lw=0)

    ax.axhline(0, color="#4A5D73", lw=1)
    ax.axvline(0, color="#4A5D73", lw=1)
    ax.plot(xs, ys, color=BLUE, lw=2.8, label=f_label, zorder=3)
    ax.axhline(c, color=CORAL, lw=2.2, ls="--", label=f"y = {num_text(sol.c)}", zorder=3)

    # Titik potong yang relevan
    for xi in _intersections(sol):
        ax.plot(float(xi), c, "o", ms=8, color=NAVY, mec="white", mew=1.5, zorder=8)
        ax.annotate(f"({num_text(xi)}, {num_text(sol.c)})", (float(xi), c),
                    textcoords="offset points", xytext=(0, 12), ha="center",
                    fontsize=9, color=NAVY, fontweight="bold")

    ymin = min(ys.min(), c, 0.0)
    ymax = max(ys.max(), c, 0.0)
    pad = max((ymax - ymin) * 0.12, 1.0)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin - pad, ymax + pad)

    # Daerah penyelesaian pada sumbu x
    _draw_pieces(ax, pcs, (xmin, xmax), 0.0, lw=7)

    handles, labels = ax.get_legend_handles_labels()
    if pcs:
        handles.append(Line2D([0], [0], color=LIGHT, lw=6))
        labels.append("Daerah penyelesaian (sumbu x)")
    ax.legend(handles, labels, loc="best", frameon=True, framealpha=.95, fontsize=9)
    ax.set_xlabel("x", color=NAVY)
    ax.set_ylabel("y", color=NAVY)
    ax.set_title(f"{sol.problem_text}      HP = {sol.hp_text}", color=NAVY,
                 fontweight="bold", fontsize=12, pad=12)
    ax.grid(alpha=.25)
    _style(ax)
    return _png(fig)


# --------------------------------------------------------------------------
# Garis bilangan
# --------------------------------------------------------------------------
def numberline_png(sol: Solution) -> bytes:
    pcs = pieces(sol.result)
    xmin, xmax = x_window(sol)
    span = xmax - xmin
    ends = _finite_ends(pcs)

    fig, ax = plt.subplots(figsize=(8, 2.4))
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(-1.0, 1.1)
    ax.axis("off")
    # Garis dasar dengan panah di kedua ujung
    ax.annotate("", xy=(xmax, 0), xytext=(xmin, 0),
                arrowprops=dict(arrowstyle="<|-|>", color=NAVY, lw=2, mutation_scale=16))

    # Tanda bilangan bulat (diatur agar tidak bertabrakan dengan ujung penyelesaian)
    step = max(1, math.ceil(span / 12))
    t = math.ceil(xmin / step) * step
    while t <= xmax:
        if all(abs(t - v) > 0.045 * span for v, _ in ends):
            ax.plot([t, t], [-0.07, 0.07], color=NAVY, lw=1.2)
            ax.text(t, -0.22, str(t), ha="center", va="top", fontsize=9, color="#4A5D73")
        t += step
    # Tanda ujung penyelesaian
    for v, label in ends:
        ax.plot([v, v], [-0.1, 0.1], color=NAVY, lw=1.8)
        ax.text(v, -0.22, label, ha="center", va="top", fontsize=10.5,
                color=NAVY, fontweight="bold")

    _draw_pieces(ax, pcs, (xmin, xmax), 0.0, lw=9)

    if not pcs:
        ax.text((xmin + xmax) / 2, 0.55, "Tidak ada solusi (HP = ∅)", ha="center",
                fontsize=13, color=CORAL, fontweight="bold")
    elif len(pcs) == 1 and pcs[0][0] == -oo and pcs[0][1] == oo:
        ax.text((xmin + xmax) / 2, 0.55, "Seluruh bilangan real (HP = ℝ)", ha="center",
                fontsize=13, color=BLUE, fontweight="bold")
    ax.set_title(f"Garis bilangan:  {sol.problem_text}      HP = {sol.hp_text}",
                 color=NAVY, fontweight="bold", fontsize=11.5, pad=6)
    return _png(fig)
