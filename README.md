# SARANAH Insights

Repositori proyek akhir mata kuliah Visualisasi Data (DIF61143), Program Studi S1 Informatika, Universitas Andalas.

**Judul proyek:** Pengembangan Sistem Dashboard Visualisasi Data untuk Analisis Kinerja Restoran SARANAH.

SARANAH adalah restoran Minangkabau fiktif yang digunakan sebagai studi kasus untuk pengolahan dan visualisasi data. Dataset dibuat menggunakan Python dengan simulasi transaksi, penjualan menu, aktivitas dapur, penggunaan meja, persediaan bahan baku, dan ulasan pelanggan.

Seluruh data dalam repositori ini merupakan data sintetis, bukan data transaksi restoran sebenarnya.

## Struktur Proyek

```text
saranah-insights/
├── data/
│   ├── raw/
│   └── clean/
├── docs/
├── notebooks/
│   └── 01_eksplorasi_dan_pembersihan.ipynb
├── reports/
│   └── figures/
├── src/
│   ├── config.py
│   ├── master_data.py
│   ├── simulate_orders.py
│   ├── simulate_feedback.py
│   ├── simulate_inventory.py
│   ├── inject_dirty.py
│   ├── generate_dataset.py
│   ├── metrics.py
│   └── validate_dataset.py
├── requirements.txt
└── README.md
```

Folder `src` berisi kode pembangkitan data, perhitungan metrik, dan validasi. Dataset mentah disimpan pada `data/raw`, sedangkan dataset yang sudah melalui proses pembersihan tersedia di `data/clean`.

Eksplorasi data dan proses pembersihan dilakukan melalui Jupyter Notebook. Dokumentasi skema tabel, ERD, kamus data, dan hasil validasi disimpan pada folder `docs`.

## Menjalankan Proyek

Pastikan Python dan Git sudah terpasang. Proyek dapat dijalankan melalui terminal VS Code.

### 1. Clone repositori

```bash
git clone https://github.com/habibiputrar/saranah-insights.git
cd saranah-insights
```

### 2. Siapkan lingkungan Python

Untuk Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3. Bangkitkan dataset

```powershell
python -m src.generate_dataset
```

Hasil pembangkitan disimpan pada `data/raw`.

### 4. Jalankan validasi awal

```powershell
python -m src.validate_dataset --repro --report docs/hasil_validasi_raw.txt
```

### 5. Eksplorasi dan pembersihan data

Buka notebook berikut di VS Code:

`notebooks/01_eksplorasi_dan_pembersihan.ipynb`

Pilih kernel Python dari `.venv`, kemudian jalankan seluruh sel secara berurutan.

Dataset yang telah dibersihkan akan disimpan pada `data/clean`.

### 6. Validasi dataset bersih

```powershell
python -m src.validate_dataset --dir data/clean --strict --report docs/hasil_validasi_clean.txt
```

## Konfigurasi

Parameter simulasi dapat diubah melalui `src/config.py`, termasuk jumlah transaksi, karakteristik cabang, harga menu, dan batas waktu keterlambatan pesanan.

Generator juga menerima beberapa opsi:

```powershell
python -m src.generate_dataset --seed 123
python -m src.generate_dataset --no-dirty
```

Penggunaan seed yang sama memungkinkan dataset dibangkitkan kembali dengan hasil yang konsisten.

## Dokumentasi

Dokumentasi yang tersedia pada folder `docs` meliputi:

- `skema_dan_relasi.md` untuk struktur dan hubungan antartabel.
- `kamus_data.md` untuk penjelasan kolom dataset.
- `ringkasan_dataset.md` untuk ringkasan hasil simulasi.
- `ERD.png` dan `ERD.svg` untuk diagram relasi.
- `hasil_validasi_raw.txt` dan `hasil_validasi_clean.txt` untuk hasil pemeriksaan dataset.

Diagram ERD dapat dibuat ulang dengan menjalankan:

```powershell
python docs/make_erd.py
```

Perintah tersebut memerlukan Graphviz.

## Catatan

Visualisasi Plotly pada notebook menggunakan renderer `notebook_connected` yang memerlukan koneksi internet. Jika dijalankan secara offline, renderer dapat diganti menjadi `browser`.

Repositori ini saat ini mencakup pembuatan dataset, eksplorasi, pembersihan, dan validasi data. Pengembangan antarmuka dashboard interaktif menjadi tahap berikutnya.

## Pengembang

**Habibi Putra Rizqullah**  
S1 Informatika, Universitas Andalas
