# SARANAH Insights

SARANAH Insights adalah dashboard visualisasi data restoran Minangkabau fiktif untuk proyek akhir mata kuliah Visualisasi Data (DIF61143), Program Studi S1 Informatika, Universitas Andalas.

**Habibi Putra Rizqullah (2411531001)**

Pengembangan Sistem Dashboard Visualisasi Data untuk Analisis Kinerja Restoran SARANAH

Dashboard mencakup Ringkasan, Penjualan, Operasional, Inventaris, Keuangan, Cabang, Ulasan, dan Peringatan. Pengguna dapat memfilter data berdasarkan tanggal, cabang, dan kategori menu, lalu mengunduh CSV dari halaman yang sedang dibuka.

## Menjalankan dashboard

Dashboard diuji secara lokal dengan Python 3.15.2 pada Windows.

```bash
git clone https://github.com/habibiputrar/saranah-insights.git
cd saranah-insights
python -m venv .venv
```

Aktifkan lingkungan virtual sesuai sistem operasi.

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# Linux dan macOS
source .venv/bin/activate
```

Dari direktori repositori, pasang dependensi dan jalankan aplikasi.

```bash
python -m pip install -r requirements.txt
streamlit run app/main.py
```

Buka [http://localhost:8501](http://localhost:8501). Streamlit memuat tema dari `.streamlit/config.toml`. Aplikasi mencari CSV dan aset relatif terhadap lokasi proyek. Grafik dirender dengan Matplotlib, Seaborn, dan Plotly.

## Dataset

Data disimulasikan dengan Python dan mencakup 7.715 pesanan, 30 menu, dan 60 meja pada tiga cabang selama 5 Oktober–3 November 2026. Dashboard membaca sepuluh CSV dari `data/clean/`. Versi sebelum pembersihan dan log masalah data tersedia di `data/raw/`.

| Lokasi | Isi |
| --- | --- |
| [app/](app/) | Aplikasi Streamlit, validasi CSV, perhitungan, grafik, dan aset |
| [src/](src/) | Simulasi, metrik, dan validasi dataset |
| [notebooks/](notebooks/) | Eksplorasi dan pembersihan data |
| [docs/](docs/) | Desain, skema, kamus data, dan hasil validasi |
| [reports/figures/](reports/figures/) | Grafik hasil eksplorasi |
| [tests/](tests/) | Uji metrik, filter, navigasi, dan ekspor CSV |

### Notebook dan validasi

Buka [notebook eksplorasi di Google Colab](https://colab.research.google.com/github/habibiputrar/saranah-insights/blob/main/notebooks/01_eksplorasi_dan_pembersihan.ipynb) atau jalankan dari lingkungan lokal.

```bash
python -m jupyter notebook notebooks/01_eksplorasi_dan_pembersihan.ipynb
```

Jalankan sel secara berurutan untuk menghasilkan kembali data bersih dan grafik eksplorasi. Gunakan perintah berikut untuk memeriksa data dan aplikasi.

```bash
python -m src.validate_dataset --dir data/raw
python -m src.validate_dataset --dir data/clean --strict
python -m unittest discover -s tests -v
```

Jika ingin mencoba simulasi dengan seed berbeda, simpan hasilnya di direktori terpisah agar data utama tetap tersedia.

```bash
python -m src.generate_dataset --seed 123 --out data/percobaan
```

## Metrik dan cakupan filter

| Metrik | Perhitungan |
| --- | --- |
| Pendapatan dan biaya bahan | Jumlah kuantitas dikali harga jual dan kuantitas dikali biaya bahan per porsi pada item yang lolos filter. |
| Pesanan dan nilai rata-rata | Setiap `order_id` dihitung sekali. Jika kategori dipilih, pesanan harus memuat kategori tersebut. Rata-rata memakai pendapatan item terpilih dibagi jumlah pesanan unik. |
| Waktu persiapan dan keterlambatan | Dihitung sekali per pesanan pada cakupan filter. Pesanan terlambat memiliki waktu persiapan lebih dari 20 menit. |
| Margin setelah bahan | Selisih pendapatan dan biaya bahan dibagi pendapatan. Margin per menu dihitung dari harga dan biaya per porsi. |
| Stok | Stok penutup pada tanggal akhir filter dibandingkan dengan batas minimum per bahan dan cabang. Kekurangan adalah selisih apabila stok di bawah minimum. |
| Okupansi | Menit meja terpakai dibagi menit tersedia pada jam 10.00–22.00 untuk tanggal dan cabang terpilih. |
| Rasio bahan terbuang | Kuantitas terbuang dibagi pemakaian per bahan. Ringkasan keseluruhan memakai bobot biaya bahan. |
| Ulasan | Rating dan teks mengikuti pesanan yang lolos filter. Cakupan ulasan adalah jumlah pesanan dengan ulasan dibagi jumlah pesanan unik. |

Tanggal awal dan akhir dihitung inklusif. Pilihan kategori membatasi daftar stok pada bahan yang digunakan dalam resep kategori tersebut. Okupansi, stok pada bahan bersama, dan bahan terbuang tetap mencakup pemakaian semua kategori. Margin setelah bahan belum mencakup biaya operasional seperti gaji, sewa, dan pajak.

Peringatan muncul saat keterlambatan melebihi 10%, stok mencapai atau berada di bawah minimum, margin per menu di bawah 25%, rasio bahan terbuang di atas 5%, okupansi per jam di atas 85%, atau rating rata-rata di bawah 4. Ekspor CSV mengikuti cakupan data halaman aktif. File menggunakan UTF-8 dengan BOM dan menyimpan angka dalam format yang siap diolah.

Peta cabang bersifat ilustratif. Nama dan peran profil berlaku selama sesi Streamlit. Peran digunakan sebagai label tampilan. Mulai ulang server setelah mengganti CSV agar aplikasi memvalidasi dan memuat ulang data.

## Streamlit Community Cloud

Gunakan repositori `habibiputrar/saranah-insights`, branch `main`, dan entry point `app/main.py`. Pengaturan Python untuk deployment adalah 3.12. Dependensi dan tema diambil dari `requirements.txt` serta `.streamlit/config.toml`. Aplikasi tidak memerlukan secrets atau layanan peta eksternal.

## Dokumentasi

- [Ringkasan dataset](docs/ringkasan_dataset.md)
- [Kamus data](docs/kamus_data.md) dan [skema relasi](docs/skema_dan_relasi.md)
- [Desain dashboard](docs/desain/readme.md)
- [Hasil validasi data mentah](docs/hasil_validasi_raw.txt) dan [data bersih](docs/hasil_validasi_clean.txt)
- [Rencana pengujian pengguna](docs/pengujian-pengguna.md)
