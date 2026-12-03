# 🧮 MATH SOLVER – Linear Inequality & Absolute Value Calculator

Aplikasi web (Python + Streamlit) untuk menyelesaikan **pertidaksamaan linear** `ax + b (tanda) c`
dan **pertidaksamaan harga mutlak** `|ax + b| (tanda) c`, lengkap dengan langkah penyelesaian,
HP (notasi interval), grafik, garis bilangan, riwayat, dan unduhan PDF.

## Struktur Folder
```
mathsolver/
├── app.py                  # file utama (titik masuk Streamlit)
├── requirements.txt        # daftar library
├── README.md
├── .streamlit/config.toml  # tema warna (navy / putih / biru muda)
├── core/                   # logika matematika & visualisasi (tanpa Streamlit)
│   ├── solver.py           # penyelesaian eksak (SymPy), langkah, format HP
│   ├── plots.py            # grafik & garis bilangan (Matplotlib)
│   ├── report.py           # pembuat laporan PDF
│   └── examples.py         # 6 contoh soal wajib + hasil yang diharapkan
├── ui/                     # tampilan Streamlit
│   ├── styles.py           # CSS tema EdTech
│   └── views.py            # halaman: Dashboard, kalkulator, contoh, panduan, tentang
└── tests/test_solver.py    # uji otomatis (termasuk uji brute-force 4096 kombinasi)
```

## Instalasi & Menjalankan (dari awal)
Butuh **Python 3.9+** (cek: `python --version`).

```bash
# 1. masuk ke folder proyek
cd mathsolver

# 2. (disarankan) buat virtual environment
python -m venv venv
# Windows:      venv\Scripts\activate
# macOS/Linux:  source venv/bin/activate

# 3. pasang library
pip install -r requirements.txt

# 4. jalankan website
streamlit run app.py
```
Browser akan terbuka otomatis di `http://localhost:8501`. Hentikan dengan `Ctrl + C`.

## Menjalankan Uji Otomatis
```bash
python tests/test_solver.py
```
Menguji 6 contoh wajib, validasi input, dan membandingkan HP dengan evaluasi langsung pada
4096 kombinasi (a, b, c, tanda) untuk kedua jenis pertidaksamaan.

## Format Input
Bilangan bulat `3`, desimal `-2.5` / `-2,5`, atau pecahan `1/2`.

## Menyesuaikan
- Nama kelompok/dosen: `about_page()` di `ui/views.py`.
- Warna: `ui/styles.py` dan `.streamlit/config.toml`.
- Contoh soal: `core/examples.py`.
