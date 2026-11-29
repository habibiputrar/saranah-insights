# SARANAH Insights

Dashboard interaktif, pengolahan, dan visualisasi data restoran SARANAH untuk proyek akhir mata kuliah Visualisasi Data (DIF61143), S1 Informatika Universitas Andalas.

**Habibi Putra Rizqullah (2411531001)**
**Judul proyek:** Pengembangan Sistem Dashboard Visualisasi Data untuk Analisis Kinerja Restoran SARANAH.

SARANAH merupakan restoran Minangkabau fiktif. Seluruh data dalam proyek ini dibuat melalui simulasi Python, bukan transaksi restoran sebenarnya.

## Isi repositori

| Lokasi | Isi |
|---|---|
| [`app`](app) | Aplikasi Streamlit, pemuatan CSV, filter dan metrik, grafik, dan aset lokal |
| [`tests`](tests) | Uji otomatis metrik, filter, navigasi Streamlit, dan ekspor CSV |
| [`data/raw`](data/raw) | Data sebelum pembersihan dan catatan kesalahan yang disisipkan untuk latihan |
| [`data/clean`](data/clean) | Data setelah pembersihan, siap digunakan untuk analisis |
| [`notebooks`](notebooks) | Langkah pemeriksaan, pembersihan, perhitungan, dan visualisasi data |
| [`src`](src) | Kode simulasi data, perhitungan ukuran kinerja, dan validasi |
| [`docs`](docs) | Kamus data, hubungan antartabel, ERD, dan laporan validasi |
| [`reports/figures`](reports/figures) | Grafik hasil analisis |

Dataset mencakup 3 cabang, 30 menu, 60 meja, dan 7.715 pesanan dalam periode 5 Oktober–3 November 2026. Penjelasan lengkap tersedia di [ringkasan dataset](docs/ringkasan_dataset.md).

## Buka di Google Colab

[![Buka di Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/habibiputrar/saranah-insights/blob/main/notebooks/01_eksplorasi_dan_pembersihan.ipynb)

1. Buka notebook melalui tombol di atas.
2. Pilih **File → Save a copy in Drive** untuk menyimpan salinan pribadi.
3. Pilih **Runtime → Run all**. CPU sudah cukup untuk analisis ini.

Notebook menyiapkan berkas proyek saat dijalankan di Colab. Data mentah dan data bersih sudah tersedia, sehingga tidak perlu membangkitkan dataset dari awal. Berkas yang dibuat pada penyimpanan sementara Colab perlu diunduh jika ingin disimpan terpisah dari notebook.

## Jalankan di komputer

Dashboard diuji dengan **Python 3.15.2** pada Windows.

```bash
git clone https://github.com/habibiputrar/saranah-insights.git
cd saranah-insights
python -m venv .venv
```

Aktifkan lingkungan Python:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# Linux atau macOS
source .venv/bin/activate
```

Pasang dependensi dan jalankan dashboard dari root proyek.

```bash
python -m pip install -r requirements.txt
streamlit run app/main.py
```

Buka [dashboard lokal](http://localhost:8501). Jalankan dari root repositori agar Streamlit memakai tema proyek. Dari direktori lain, jalankan `streamlit run` dengan path menuju `app/main.py`. CSV dan aset dicari relatif terhadap berkas proyek.

Untuk membuka kembali notebook eksplorasi, jalankan `python -m jupyter notebook notebooks/01_eksplorasi_dan_pembersihan.ipynb`.

Jalankan sel secara berurutan. Hasil pembersihan ditulis ke `data/clean`, sedangkan grafik Matplotlib disimpan ke `reports/figures`.

## Pemeriksaan data

```bash
# Periksa data mentah
python -m src.validate_dataset --dir data/raw --report docs/hasil_validasi_raw.txt

# Periksa hasil pembersihan; temuan dianggap sebagai kegagalan
python -m src.validate_dataset --dir data/clean --strict --report docs/hasil_validasi_clean.txt
```

Data mentah sengaja memiliki isian kosong, penulisan tidak seragam, dan waktu persiapan yang tidak wajar. Catatannya tersedia di `data/raw/dirty_injection_log.csv`. Isian meja pada pesanan bungkus dan antar memang boleh kosong.

## Membuat ulang dataset (opsional)

```bash
python -m src.generate_dataset
python -m src.validate_dataset --dir data/raw --repro
```

Perintah generator menimpa CSV di `data/raw`. Jalankan kembali notebook untuk memperbarui data bersih dan hasil analisis. Parameter simulasi tersedia di `src/config.py`.

Untuk mencoba parameter lain tanpa menimpa data utama:

```bash
python -m src.generate_dataset --seed 123 --out data/percobaan
```

## Dokumentasi

- [Ringkasan dataset dan hasil analisis](docs/ringkasan_dataset.md)
- [Kamus data](docs/kamus_data.md)
- [Skema dan hubungan antartabel](docs/skema_dan_relasi.md)
- [Diagram relasi tabel](docs/ERD.png)
- [Use case dashboard](docs/use_case.png)
- [Alur proses pesanan](docs/alur_pesanan.png)
- [Hasil validasi data mentah](docs/hasil_validasi_raw.txt)
- [Hasil validasi data bersih](docs/hasil_validasi_clean.txt)

## Dashboard

Dashboard Saranah, Penjualan, Operasional, Inventaris, Keuangan, Cabang, Ulasan, dan Peringatan memakai 10 CSV langsung dari `data/clean`. Streamlit menyediakan navigasi, filter, tabel, dan unduhan. Tema hijau dan emas disetel melalui `.streamlit/config.toml`. Pandas dan NumPy menangani data. Matplotlib dan Seaborn merender grafik. Tren penjualan Plotly mendukung hover dan zoom, dan ditampilkan oleh Streamlit.

### Definisi metrik dan cakupan filter

- **Periode dan cabang.** Tanggal mulai dan akhir inklusif, dibatasi tanggal transaksi aktual (5 Oktober–3 November 2026 pada dataset ini). Filter diteruskan antarhalaman. Reset memilih seluruh periode, cabang, dan kategori.
- **Pendapatan dan biaya bahan.** Jumlah `qty × unit_price` dan `qty × food_cost` dihitung pada rincian yang masuk filter. Pendapatan keseluruhan cocok dengan jumlah `orders.total_amount`. Tren dikelompokkan per hari. Peringkat memakai jumlah porsi menurun, dengan ID menu untuk memutus seri.
- **Jumlah dan rata-rata nilai pesanan.** Setiap `order_id` dihitung sekali. Bila kategori dipilih, hitungan mencakup pesanan yang memuat kategori itu, sedangkan pendapatan dan biaya mencakup item kategorinya saja. Rata-rata nilai pesanan adalah pendapatan dalam cakupan dibagi jumlah pesanan unik dalam cakupan.
- **Waktu persiapan dan keterlambatan.** Durasi dihitung sekali per pesanan yang cocok, termasuk saat sebuah pesanan memuat beberapa kategori. Pesanan terlambat memiliki durasi di atas 20 menit. Persentase terlambat memakai jumlah pesanan dalam cakupan sebagai penyebut.
- **Margin.** Margin setelah bahan adalah selisih pendapatan dan biaya bahan dibagi pendapatan. Daftar menu bermargin rendah memakai margin per porsi dari `menu_cost` untuk menu yang terjual dalam cakupan. Gaji, sewa, pajak, dan biaya lain berada di luar perhitungan.
- **Stok.** Posisi stok memakai `inventory_ledger.closing_stock` pada tanggal akhir filter. `inventory.min_stock` dipakai sebagai batas tetap per bahan dan cabang sepanjang periode karena CSV tidak memuat riwayat perubahan batas. Stok menipis berarti stok akhir sama dengan atau di bawah minimum. Kekurangan adalah maksimum dari nol dan minimum dikurangi stok. Kategori membatasi daftar ke bahan pada resep kategori tersebut. Stok bahan bersama tetap mencerminkan pemakaian seluruh kategori. Stok dan biaya satuan memakai kg, liter, butir, kaleng, atau botol sesuai data bahan.
- **Okupansi dan bahan terbuang.** Keduanya mengikuti periode dan cabang. Okupansi memakai menit meja terpakai terhadap menit meja tersedia antara 10.00 dan 22.00. Rasio bahan terbuang keseluruhan berbobot rupiah dari mutasi dalam periode. Rasio per bahan–cabang memakai kuantitas terbuang dibagi pemakaian. Kedua indikator mencakup seluruh kategori karena satu meja atau bahan bisa dipakai oleh beberapa kategori.
- **Ulasan.** Rating adalah rata-rata ulasan pada pesanan yang masuk filter. Cakupan adalah jumlah pesanan dengan ulasan dibagi pesanan unik. Rating dan teks berlaku untuk keseluruhan pesanan. Frekuensi kata menghitung tiap kata paling banyak sekali per ulasan, setelah menghapus tanda baca dan kata umum.
- **Peringatan.** Tabel 7 laporan menjadi acuan untuk enam aturan. Pemicunya adalah proporsi keterlambatan di atas 10%, stok sama dengan atau di bawah minimum, margin menu di bawah 25%, bahan terbuang di atas 5%, okupansi per jam–cabang di atas 85%, dan rating rata-rata di bawah 4. Ambang okupansi dan bahan terbuang memakai semua kategori sesuai cakupan indikator di atas.

### Ekspor dan batasan

Ekspor CSV utama berisi rincian penjualan (Ringkasan), peringkat menu (Penjualan), pesanan (Operasional), posisi stok (Inventaris), penjualan dan biaya per menu (Keuangan), ringkasan cabang terpilih (Cabang), ulasan (Ulasan), atau aturan yang terpicu (Peringatan). Tabel keterlambatan, okupansi tinggi, bahan terbuang, dan margin rendah menyediakan unduhan detail. CSV memakai UTF-8 dengan BOM dan angka mentah untuk analisis.

- Peta lokal menggambarkan lokasi ilustratif. Pin membuka ringkasan masing-masing cabang dari CSV. Jam buka berasal dari konfigurasi simulasi dan kapasitas dihitung dari tabel meja.
- Profil awal bernama Pengguna. Nama dan peran disimpan selama sesi Streamlit yang sedang berjalan. Memuat ulang tab dapat memulai sesi baru. Peran adalah label tampilan. Aplikasi lokal ini belum memiliki autentikasi, hak akses, basis data, atau backend produksi.
- Aplikasi membaca dan memvalidasi CSV saat pertama kali diminta, lalu menyimpannya di memori. Mulai ulang server setelah memperbarui CSV.
- Data sintetis mencakup 30 hari dan hanya sesuai untuk skenario pembelajaran. Peta ilustratif dipertahankan sesuai desain revisi. Grafik frekuensi kata dan diagram alur dipakai untuk visualisasi kualitatif.
- Figma tidak dapat dibuka saat implementasi. Aplikasi memakai [desain revisi lokal](docs/desain/readme.md) dan aset logo PNG asli yang disematkan pada SVG Ringkasan.

## Streamlit Community Cloud

Setelah perubahan tersedia di GitHub, pilih repositori `habibiputrar/saranah-insights` dan branch yang berisi implementasi. Isi **Main file path** dengan `app/main.py`. Di **Advanced settings**, pilih Python 3.12, versi bawaan Community Cloud yang direncanakan untuk deploy. Lingkungan Windows lokal diuji dengan Python 3.15.2.

Community Cloud memasang paket dari `requirements.txt` dan membaca `.streamlit/config.toml` dari root repositori. Dataset `data/clean/` dan aset di `app/assets/` perlu tersedia di branch yang dipilih. Aplikasi dapat berjalan tanpa secrets atau layanan peta eksternal.

Panduan resmi tersedia di [Deploy your app on Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

## Uji aplikasi

```bash
python -m src.validate_dataset --dir data/clean --strict
python -m unittest discover -s tests -v
```

[Rencana pengujian pengguna](docs/pengujian-pengguna.md) memuat skenario, hasil yang diharapkan, dan lembar pencatatan untuk sesi setelah implementasi.
