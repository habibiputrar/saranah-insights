# SARANAH: Dataset Sintetis dan Eksplorasi Data

Proyek Akhir Visualisasi Data (DIF61143), S1 Informatika Universitas Andalas.
Judul: Pengembangan Sistem Dashboard Visualisasi Data untuk Analisis Kinerja Restoran SARANAH.

Semua data adalah simulasi, bukan transaksi restoran nyata.

## Struktur folder

```
saranah-dashboard/
├── README.md
├── requirements.txt
├── src/
│   ├── config.py             parameter, master data cabang, menu, bahan, resep
│   ├── master_data.py        membangun tabel master
│   ├── simulate_orders.py    transaksi, meja, waktu persiapan
│   ├── simulate_feedback.py  rating dan ulasan
│   ├── simulate_inventory.py riwayat stok dan inventory
│   ├── inject_dirty.py       data kotor kecil untuk latihan pembersihan
│   ├── generate_dataset.py   titik masuk generator
│   ├── metrics.py            rumus KPI (dipakai notebook dan validasi)
│   └── validate_dataset.py   skrip validasi
├── data/
│   ├── raw/                  10 CSV hasil generator + dirty_injection_log.csv
│   └── clean/                10 CSV setelah dibersihkan notebook
├── notebooks/
│   └── 01_eksplorasi_dan_pembersihan.ipynb
├── docs/
│   ├── ERD.png, ERD.svg, erd.dot, make_erd.py
│   ├── skema_dan_relasi.md
│   ├── kamus_data.md
│   ├── ringkasan_dataset.md
│   └── hasil_validasi_raw.txt, hasil_validasi_clean.txt
└── reports/figures/          gambar dari notebook
```

## Cara menjalankan (VS Code)

Buka folder `saranah-dashboard` di VS Code, lalu di terminal:

```
python -m venv .venv
.venv\Scripts\activate            # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

python -m src.generate_dataset    # 1. bangkitkan data/raw
python -m src.validate_dataset --repro --report docs/hasil_validasi_raw.txt
```

Lalu buka `notebooks/01_eksplorasi_dan_pembersihan.ipynb`, pilih kernel `.venv`, dan pilih Run All. Notebook membersihkan data dan menulis `data/clean`. Setelah itu:

```
python -m src.validate_dataset --dir data/clean --strict --report docs/hasil_validasi_clean.txt
python docs/make_erd.py           # opsional, perlu Graphviz (perintah dot)
```

Opsi generator: `--seed 123` mengganti seed, `--no-dirty` menghasilkan data tanpa masalah kualitas. Parameter lain (jumlah transaksi lewat `ORDER_SCALE`, batas terlambat, karakter cabang, harga menu) ada di `src/config.py`. Dengan seed yang sama hasilnya identik.

Grafik Plotly di notebook memakai renderer `notebook_connected`, jadi butuh internet saat dibuka. Kalau offline, ganti ke `pio.renderers.default = "browser"`.
