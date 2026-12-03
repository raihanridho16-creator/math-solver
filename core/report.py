"""Pembuat laporan PDF hasil perhitungan (hanya memakai Matplotlib, tanpa pustaka tambahan)."""
from __future__ import annotations

import io
import re
import textwrap
from datetime import datetime

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.textpath import TextPath  # noqa: E402

from .solver import Solution  # noqa: E402

NAVY = "#0B2545"
PAGE = (8.27, 11.69)  # A4 (inci)


def _to_mathtext(latex: str) -> str:
    """Sesuaikan LaTeX aplikasi dengan subset yang didukung mathtext Matplotlib."""
    s = re.sub(r"\\le(?![a-zA-Z])", r"\\leq", latex)
    s = re.sub(r"\\ge(?![a-zA-Z])", r"\\geq", s)
    s = s.replace(r"\iff", r"\Longleftrightarrow").replace(r"\quad", " ")
    return s.replace("\\ ", " ")


def _safe_math(latex: str) -> str:
    """Kembalikan teks yang aman dirender mathtext; bila gagal, jatuh ke teks polos."""
    candidate = f"${_to_mathtext(latex)}$"
    try:
        TextPath((0, 0), candidate, size=10)
        return candidate
    except Exception:
        return latex.replace("\\", "")


def _page_text(sol: Solution, kind_label: str) -> plt.Figure:
    fig = plt.figure(figsize=PAGE)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    ax.add_patch(plt.Rectangle((0, 0.92), 1, 0.08, color=NAVY))
    ax.text(0.07, 0.962, "MATH SOLVER", color="white", fontsize=20, fontweight="bold",
            va="center")
    ax.text(0.07, 0.932, "Solving Inequalities Made Simple", color="#9FD6F2", fontsize=10,
            va="center")
    ax.text(0.93, 0.945, datetime.now().strftime("%d-%m-%Y %H:%M"), color="white",
            fontsize=9, ha="right", va="center")

    y = 0.88
    ax.text(0.07, y, f"Jenis: {kind_label}", fontsize=11, color=NAVY, fontweight="bold")
    y -= 0.035
    ax.text(0.07, y, "Soal:", fontsize=11, color=NAVY, fontweight="bold")
    ax.text(0.16, y, _safe_math(sol.problem_latex), fontsize=14, color=NAVY)
    y -= 0.05
    ax.text(0.07, y, "Langkah penyelesaian", fontsize=13, color=NAVY, fontweight="bold")
    y -= 0.03

    for i, step in enumerate(sol.steps, 1):
        for line in textwrap.wrap(f"{i}. {step.text}", 98):
            ax.text(0.07, y, line, fontsize=9.5, color="#1b2b40", va="center")
            y -= 0.0185
        if step.math:
            # Rantai panjang dipecah per tanda panah agar tidak melebihi lebar halaman
            lines = step.math.split(r"\quad\Rightarrow\quad")
            for k, part in enumerate(lines):
                part = part.strip() if k == 0 else r"\Rightarrow " + part.strip()
                size = 11 if len(part) < 70 else 9
                ax.text(0.11, y - 0.004, _safe_math(part), fontsize=size, color=NAVY,
                        va="center")
                y -= 0.032
        y -= 0.006

    y -= 0.01
    ax.add_patch(plt.Rectangle((0.07, y - 0.05), 0.86, 0.065, color="#E6F3FB", ec="#2FA8E0"))
    ax.text(0.09, y - 0.018, "Himpunan Penyelesaian (HP):", fontsize=11, color=NAVY,
            fontweight="bold", va="center")
    ax.text(0.45, y - 0.018, sol.hp_text, fontsize=15, color=NAVY, fontweight="bold",
            va="center")
    return fig


def _page_images(graph_png: bytes, line_png: bytes) -> plt.Figure:
    fig = plt.figure(figsize=PAGE)
    fig.text(0.07, 0.95, "Grafik dan Garis Bilangan", fontsize=15, color=NAVY,
             fontweight="bold")
    top = 0.92
    for title, data in (("Grafik", graph_png), ("Garis bilangan", line_png)):
        img = plt.imread(io.BytesIO(data))
        h, w = img.shape[:2]
        width_frac = 0.86
        height_frac = width_frac * PAGE[0] * h / w / PAGE[1]
        fig.text(0.07, top - 0.005, title, fontsize=11, color=NAVY, fontweight="bold")
        ax = fig.add_axes([0.07, top - 0.03 - height_frac, width_frac, height_frac])
        ax.imshow(img)
        ax.axis("off")
        top = top - 0.06 - height_frac
    return fig


def make_pdf(sol: Solution, graph_png: bytes, line_png: bytes) -> bytes:
    """Susun PDF 2 halaman: (1) soal, langkah, HP; (2) grafik & garis bilangan."""
    label = "Pertidaksamaan Harga Mutlak" if sol.kind == "abs" else "Pertidaksamaan Linear"
    buf = io.BytesIO()
    with PdfPages(buf) as pdf:
        for fig in (_page_text(sol, label), _page_images(graph_png, line_png)):
            pdf.savefig(fig)
            plt.close(fig)
        info = pdf.infodict()
        info["Title"] = f"MATH SOLVER - {sol.problem_text}"
        info["Author"] = "MATH SOLVER"
    return buf.getvalue()
