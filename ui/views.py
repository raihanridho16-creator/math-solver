"""
Halaman-halaman aplikasi MATH SOLVER.

Pola state: input disimpan di st.session_state (key "<mode>_a", "<mode>_b", ...).
Hasil perhitungan disimpan sebagai "bundle" (solusi + PNG grafik + PNG garis
bilangan + PDF) di st.session_state["<mode>_result"]. Tombol memakai on_click
(callback) supaya state berubah SEBELUM halaman digambar ulang.
"""
from html import escape

import streamlit as st

from core import plots, report
from core.examples import EXAMPLES
from core.solver import OPS, InputError, parse_number, problem_strings, solve

# (kunci, ikon, nama menu)
PAGES = [
    ("dashboard", "🏠", "Dashboard"),
    ("linear", "📈", "Pertidaksamaan Linear"),
    ("abs", "📐", "Pertidaksamaan Harga Mutlak"),
    ("examples", "📝", "Contoh Soal"),
    ("guide", "📖", "Panduan Penggunaan"),
    ("about", "ℹ️", "Tentang Aplikasi"),
]
PAGE_LABEL = {k: f"{icon}  {name}" for k, icon, name in PAGES}

MODES = {
    "linear": {"title": "Pertidaksamaan Linear", "form": "ax + b  (tanda)  c",
               "icon": "📈", "defaults": ("3", "-2", "4", "≥")},
    "abs": {"title": "Pertidaksamaan Harga Mutlak", "form": "|ax + b|  (tanda)  c",
            "icon": "📐", "defaults": ("1", "-2", "3", "<")},
}

DESCRIPTION = ("Aplikasi interaktif untuk menyelesaikan pertidaksamaan linear dan harga "
               "mutlak secara otomatis, lengkap dengan langkah penyelesaian, grafik, dan "
               "garis bilangan.")


# ==========================================================================
# State & callback
# ==========================================================================
def init_state() -> None:
    ss = st.session_state
    ss.setdefault("nav", "dashboard")
    ss.setdefault("history", [])
    for mode, cfg in MODES.items():
        a, b, c, op = cfg["defaults"]
        ss.setdefault(f"{mode}_a", a)
        ss.setdefault(f"{mode}_b", b)
        ss.setdefault(f"{mode}_c", c)
        ss.setdefault(f"{mode}_op", op)
        ss.setdefault(f"{mode}_result", None)
        ss.setdefault(f"{mode}_error", None)


def go(page: str) -> None:
    """Callback navigasi: pindah halaman."""
    st.session_state["nav"] = page


def _read_inputs(mode: str):
    ss = st.session_state
    return (parse_number(ss[f"{mode}_a"], "a"), parse_number(ss[f"{mode}_b"], "b"),
            ss[f"{mode}_op"], parse_number(ss[f"{mode}_c"], "c"))


def _raw_inputs(mode: str):
    ss = st.session_state
    return (ss[f"{mode}_a"], ss[f"{mode}_b"], ss[f"{mode}_op"], ss[f"{mode}_c"])


def run_calc(mode: str, record: bool = True) -> None:
    """Hitung penyelesaian dari input saat ini dan simpan hasilnya."""
    ss = st.session_state
    try:
        a, b, op, c = _read_inputs(mode)
    except InputError as err:
        ss[f"{mode}_error"], ss[f"{mode}_result"] = str(err), None
        return
    sol = solve(mode, a, b, op, c)
    graph, line = plots.graph_png(sol), plots.numberline_png(sol)
    ss[f"{mode}_result"] = {"sol": sol, "graph": graph, "line": line,
                            "pdf": report.make_pdf(sol, graph, line),
                            "inputs": _raw_inputs(mode)}
    ss[f"{mode}_error"] = None
    if record:
        ss["history"].append({"No": len(ss["history"]) + 1,
                              "Jenis": MODES[mode]["title"],
                              "Pertidaksamaan": sol.problem_text, "HP": sol.hp_text})


def reset_inputs(mode: str) -> None:
    """Kosongkan input a, b, c dan hapus hasil."""
    ss = st.session_state
    ss[f"{mode}_a"] = ss[f"{mode}_b"] = ss[f"{mode}_c"] = ""
    ss[f"{mode}_op"] = "<"
    ss[f"{mode}_result"] = ss[f"{mode}_error"] = None


def load_example(ex: dict) -> None:
    """Isi input dengan contoh soal, hitung otomatis, lalu buka kalkulatornya."""
    mode, ss = ex["kind"], st.session_state
    ss[f"{mode}_a"], ss[f"{mode}_b"] = ex["a"], ex["b"]
    ss[f"{mode}_c"], ss[f"{mode}_op"] = ex["c"], ex["op"]
    run_calc(mode, record=True)
    go(mode)


def example_text(ex: dict) -> str:
    """Teks soal contoh, mis. '|2x + 1| ≥ 5'."""
    a, b, c = (parse_number(ex[k], k) for k in ("a", "b", "c"))
    return problem_strings(ex["kind"], a, b, ex["op"], c)[0]


# ==========================================================================
# Komponen kecil
# ==========================================================================
def page_header(icon: str, title: str, sub: str) -> None:
    st.markdown(f'<div class="page-title">{icon} {title}</div>'
                f'<div class="page-sub">{sub}</div>', unsafe_allow_html=True)


def card(icon: str, title: str, body: str) -> None:
    st.markdown(f'<div class="card"><div class="icon">{icon}</div><h4>{title}</h4>'
                f'<p>{body}</p></div>', unsafe_allow_html=True)


def example_card(ex: dict, prefix: str) -> None:
    with st.container(border=True):
        kind = "Harga Mutlak" if ex["kind"] == "abs" else "Linear"
        st.caption(f"Contoh {ex['id']} · {kind}")
        st.markdown(f"### {escape(example_text(ex))}")
        st.markdown(f"Hasil: **{ex['expected']}**")
        st.button("▶ Coba soal ini", key=f"{prefix}_ex_{ex['id']}",
                  on_click=load_example, args=(ex,))


def history_view(mode: str) -> None:
    ss = st.session_state
    with st.expander(f"🕘 Riwayat Perhitungan ({len(ss['history'])})"):
        if ss["history"]:
            st.table(list(reversed(ss["history"])))
            st.button("Hapus riwayat", key=f"clear_hist_{mode}",
                      on_click=lambda: ss["history"].clear())
        else:
            st.caption("Belum ada perhitungan pada sesi ini.")


# ==========================================================================
# Halaman
# ==========================================================================
def render_sidebar() -> None:
    with st.sidebar:
        st.markdown('<div class="brand">🧮 MATH SOLVER</div>'
                    '<div class="brand-sub">Solving Inequalities Made Simple</div>',
                    unsafe_allow_html=True)
        st.radio("Navigasi", [k for k, _, _ in PAGES], key="nav",
                 format_func=PAGE_LABEL.get, label_visibility="collapsed")
        st.divider()
        st.caption("Sistem Bilangan Real · Pertidaksamaan Linear · Pertidaksamaan Harga Mutlak")


def dashboard() -> None:
    st.markdown(f"""
    <div class="hero">
      <div class="hero-badge">EdTech · Sistem Bilangan Real</div>
      <h1>MATH SOLVER</h1>
      <h3>Solving Inequalities Made Simple</h3>
      <p>{DESCRIPTION}</p>
    </div>""", unsafe_allow_html=True)
    st.button("🚀 Mulai Menghitung", type="primary", on_click=go, args=("linear",),
              key="start_btn")

    st.markdown("#### Pilih Materi")
    c1, c2 = st.columns(2)
    for col, mode in zip((c1, c2), ("linear", "abs")):
        with col:
            cfg = MODES[mode]
            card(cfg["icon"], cfg["title"],
                 f"Selesaikan bentuk <b>{escape(cfg['form'])}</b> lengkap dengan langkah, "
                 "grafik, dan garis bilangan.")
            st.button(f"Buka {cfg['title']}", key=f"open_{mode}", on_click=go, args=(mode,))

    st.markdown("#### Petunjuk Singkat")
    steps = [("Pilih materi", "Buka menu Pertidaksamaan Linear atau Harga Mutlak."),
             ("Isi a, b, c", "Masukkan bilangan (boleh desimal atau pecahan seperti 1/2) "
                             "dan pilih tanda <, ≤, >, ≥."),
             ("Hitung", "Tekan Hitung Penyelesaian untuk melihat langkah, HP, grafik, "
                        "dan garis bilangan.")]
    for col, (i, (t, d)) in zip(st.columns(3), enumerate(steps, 1)):
        with col:
            st.markdown(f'<div class="card"><div class="step-no">{i}</div><h4>{t}</h4>'
                        f'<p>{d}</p></div>', unsafe_allow_html=True)

    st.markdown("#### Contoh Soal")
    for col, ex in zip(st.columns(3), (EXAMPLES[0], EXAMPLES[2], EXAMPLES[3])):
        with col:
            example_card(ex, "dash")
    st.button("Lihat semua contoh soal →", key="all_examples", on_click=go,
              args=("examples",))


CONCEPT = {
    "linear": """
**Pertidaksamaan linear** berbentuk *ax + b (tanda) c*. Langkah umum:
1. Pindahkan konstanta *b* ke ruas kanan → *ax (tanda) c − b*.
2. Bagi kedua ruas dengan *a*.
3. **Jika *a* negatif, tanda pertidaksamaan dibalik** (< menjadi >, ≤ menjadi ≥, dan sebaliknya).
4. Tulis hasilnya sebagai interval. Tanda **<** dan **>** memakai kurung biasa ( ) (bulatan kosong); tanda **≤** dan **≥** memakai kurung siku [ ] (bulatan penuh).

Jika *a = 0*, suku *x* hilang: hasilnya ℝ jika pernyataan *b (tanda) c* benar, dan ∅ jika salah.
""",
    "abs": """
**Harga mutlak** |u| adalah jarak u ke nol, sehingga selalu ≥ 0. Untuk *u = ax + b*:
- **|u| < c** atau **|u| ≤ c** → *u (tanda) c* **dan** *−u (tanda) c* → hasil kedua kasus **diiriskan (∩)**. Untuk c > 0 ini sama dengan −c < u < c.
- **|u| > c** atau **|u| ≥ c** → *u (tanda) c* **atau** *−u (tanda) c* → hasil kedua kasus **digabungkan (∪)**.
- Jika **c < 0**: |u| < c dan |u| ≤ c tidak punya solusi (∅), sedangkan |u| > c dan |u| ≥ c benar untuk semua bilangan real (ℝ).
- Jika **c = 0**: |u| ≤ 0 hanya benar saat u = 0; |u| > 0 benar kecuali saat u = 0.
""",
}


def calculator(mode: str) -> None:
    cfg, ss = MODES[mode], st.session_state
    page_header(cfg["icon"], cfg["title"], f"Bentuk umum: <b>{escape(cfg['form'])}</b>")
    with st.expander("📘 Konsep matematika yang digunakan"):
        st.markdown(CONCEPT[mode])

    with st.container(border=True):
        st.markdown("##### ✏️ Masukkan pertidaksamaan")
        c1, c2, c3, c4 = st.columns([1, 1, 1, 1.4])
        c1.text_input("Koefisien a", key=f"{mode}_a", placeholder="contoh: 3")
        c2.text_input("Konstanta b", key=f"{mode}_b", placeholder="contoh: -2")
        c3.text_input("Konstanta c", key=f"{mode}_c", placeholder="contoh: 4")
        c4.radio("Operator", OPS, key=f"{mode}_op", horizontal=True)

        # Pratinjau soal secara langsung + validasi ringan
        try:
            a, b, op, c = _read_inputs(mode)
            st.latex(problem_strings(mode, a, b, op, c)[1])
        except InputError as err:
            st.caption(f"⚠️ {err}")

        b1, b2, b3, _ = st.columns([1.3, 1, 1, 1.2])
        b1.button("🧮 Hitung Penyelesaian", type="primary", key=f"calc_{mode}",
                  on_click=run_calc, args=(mode, True))
        b2.button("🔄 Hitung Ulang", key=f"recalc_{mode}", on_click=run_calc,
                  args=(mode, False), disabled=ss[f"{mode}_result"] is None)
        b3.button("♻️ Reset", key=f"reset_{mode}", on_click=reset_inputs, args=(mode,))

    if ss[f"{mode}_error"]:
        st.error(ss[f"{mode}_error"])
    show_result(mode)
    history_view(mode)


def show_result(mode: str) -> None:
    bundle = st.session_state.get(f"{mode}_result")
    if not bundle:
        st.info("Isi nilai a, b, c lalu tekan **Hitung Penyelesaian** untuk melihat hasilnya.")
        return
    if bundle["inputs"] != _raw_inputs(mode):
        st.warning("Input sudah berubah sejak perhitungan terakhir. "
                   "Tekan **Hitung Penyelesaian** untuk memperbarui hasil.")
    sol = bundle["sol"]

    st.markdown("### A. Langkah Penyelesaian")
    with st.container(border=True):
        for i, step in enumerate(sol.steps, 1):
            st.markdown(f"**Langkah {i}.** {step.text}")
            if step.math:
                st.latex(step.math)

    st.markdown("### B. Himpunan Penyelesaian (HP)")
    st.markdown(f'<div class="hp-card"><div class="hp-label">Himpunan Penyelesaian</div>'
                f'<div class="hp-problem">{escape(sol.problem_text)}</div>'
                f'<div class="hp-value">HP = {escape(sol.hp_text)}</div></div>',
                unsafe_allow_html=True)

    st.markdown("### C. Grafik")
    st.image(bundle["graph"], caption="Biru tua: y = f(x) · Oranye putus-putus: y = c · "
             "Garis biru muda pada sumbu x: daerah penyelesaian")

    st.markdown("### D. Garis Bilangan")
    st.image(bundle["line"], caption="Bulatan penuh = batas termasuk (≤, ≥) · "
             "Bulatan kosong = batas tidak termasuk (<, >)")

    st.download_button("⬇️ Unduh Hasil (PDF)", data=bundle["pdf"],
                       file_name="math_solver_hasil.pdf", mime="application/pdf",
                       key=f"dl_{mode}")


def examples_page() -> None:
    page_header("📝", "Contoh Soal", "Klik tombol untuk mengisi input dan menghitung otomatis.")
    cols = st.columns(2)
    for i, ex in enumerate(EXAMPLES):
        with cols[i % 2]:
            example_card(ex, "page")

    st.markdown("### 🧪 Uji Otomatis")
    st.caption("Menjalankan seluruh contoh dan membandingkan hasil program dengan jawaban yang benar.")
    if st.button("Jalankan uji semua contoh", key="selftest"):
        rows, ok_all = [], True
        for ex in EXAMPLES:
            a, b, c = (parse_number(ex[k], k) for k in ("a", "b", "c"))
            sol = solve(ex["kind"], a, b, ex["op"], c)
            ok = sol.hp_text == ex["expected"]
            ok_all &= ok
            rows.append({"Soal": sol.problem_text, "Hasil program": sol.hp_text,
                         "Hasil seharusnya": ex["expected"], "Status": "✅ Sesuai" if ok else "❌ Berbeda"})
        st.table(rows)
        (st.success if ok_all else st.error)(
            "Semua contoh soal sesuai." if ok_all else "Ada hasil yang tidak sesuai.")


def guide_page() -> None:
    page_header("📖", "Panduan Penggunaan", "Langkah singkat memakai MATH SOLVER.")
    st.markdown("""
**1. Pilih materi** pada sidebar: *Pertidaksamaan Linear* (`ax + b (tanda) c`) atau
*Pertidaksamaan Harga Mutlak* (`|ax + b| (tanda) c`).

**2. Isi nilai a, b, dan c.** Boleh berupa bilangan bulat (`3`), desimal (`-2.5` atau `-2,5`),
atau pecahan (`1/2`). Pilih operator `<`, `≤`, `>`, atau `≥`. Pratinjau soal tampil otomatis.

**3. Tekan _Hitung Penyelesaian_.** Aplikasi menampilkan:
- **A. Langkah penyelesaian** bertahap (pembalikan tanda saat dibagi bilangan negatif, dan dua kasus pada harga mutlak),
- **B. Himpunan Penyelesaian (HP)** dalam notasi interval,
- **C. Grafik** y = f(x) dan y = c beserta titik potong,
- **D. Garis bilangan** dengan bulatan penuh/kosong dan arsiran.

**4. Tombol lain:** *Hitung Ulang* (memperbarui hasil), *Reset* (mengosongkan input),
*Unduh Hasil (PDF)*, dan *Riwayat Perhitungan* selama sesi.

**Membaca notasi HP**

| Simbol | Arti |
|---|---|
| `[ ]` dan bulatan penuh | batas **termasuk** (≤, ≥) |
| `( )` dan bulatan kosong | batas **tidak termasuk** (<, >) |
| `∪` | gabungan dua interval |
| `∅` | himpunan kosong (tidak ada solusi) |
| `ℝ` | seluruh bilangan real |
""")


def about_page() -> None:
    page_header("ℹ️", "Tentang Aplikasi", "MATH SOLVER – Linear Inequality & Absolute Value Calculator")
    c1, c2 = st.columns(2)
    with c1:
        card("🎓", "Tujuan",
             "Proyek pembelajaran matematika: Sistem Bilangan Real, Pertidaksamaan Linear, "
             "dan Pertidaksamaan Harga Mutlak (Kasus B).")
    with c2:
        card("🛠️", "Teknologi",
             "Python · Streamlit · SymPy (bilangan rasional eksak & himpunan) · "
             "Matplotlib (grafik, garis bilangan, PDF) · NumPy.")
    st.markdown("#### Ringkasan Konsep")
    st.markdown("""
- **Sistem bilangan real (ℝ):** himpunan semua bilangan pada garis bilangan.
- **Interval:** (a, b) terbuka · [a, b] tertutup · (−∞, b] dan [a, ∞) setengah tertutup.
- **Sifat pertidaksamaan:** menambah/mengurangi kedua ruas tidak mengubah tanda; mengalikan/membagi dengan bilangan **negatif membalik** tanda.
- **Harga mutlak:** |u| = u jika u ≥ 0 dan −u jika u < 0.
""")
    st.caption("Isi nama kelompok / dosen pembimbing Anda di ui/views.py (fungsi about_page).")


PAGE_FUNCS = {
    "dashboard": dashboard,
    "linear": lambda: calculator("linear"),
    "abs": lambda: calculator("abs"),
    "examples": examples_page,
    "guide": guide_page,
    "about": about_page,
}


def render_page() -> None:
    PAGE_FUNCS[st.session_state["nav"]]()
