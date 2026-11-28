# SARANAH Insights

Pengolahan dan visualisasi data restoran SARANAH untuk proyek akhir mata kuliah Visualisasi Data (DIF61143), S1 Informatika Universitas Andalas.

**Habibi Putra Rizqullah (2411531001)**
**Judul proyek:** Pengembangan Sistem Dashboard Visualisasi Data untuk Analisis Kinerja Restoran SARANAH.

SARANAH merupakan restoran Minangkabau fiktif. Seluruh data dalam proyek ini dibuat melalui simulasi Python, bukan transaksi restoran sebenarnya.

## Isi repositori

| Lokasi | Isi |
|---|---|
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

Gunakan Python 3.10 atau lebih baru.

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

Pasang kebutuhan dan buka notebook:

```bash
python -m pip install -r requirements.txt
python -m jupyter notebook notebooks/01_eksplorasi_dan_pembersihan.ipynb
```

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

## Progres

Tahap saat ini adalah pengolahan data. Dataset, notebook, dan hasil pemeriksaan sudah tersedia. Tahap berikutnya adalah membuat wireframe sebelum mengerjakan dashboard.

Margin pada analisis dihitung dari harga jual setelah dikurangi biaya bahan. Nilai tersebut belum memperhitungkan gaji, sewa, pajak, dan biaya operasional lain, sehingga tidak dapat dianggap sebagai laba bersih restoran.
