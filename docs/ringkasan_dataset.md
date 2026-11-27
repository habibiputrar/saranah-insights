# Ringkasan Dataset yang Dihasilkan

Semua angka di bawah diambil dari eksekusi nyata generator (seed `20261005`), notebook, dan skrip validasi. Data ini simulasi, bukan transaksi restoran sungguhan. Angka KPI dihitung dari data setelah pembersihan (`data/clean`).

## Ukuran data

| Berkas | Baris | Kolom |
|---|---:|---:|
| branches | 3 | 6 |
| tables | 60 | 4 |
| menu_cost | 30 | 6 |
| orders | 7.715 | 9 |
| order_items | 53.686 | 5 |
| inventory | 93 | 9 |
| feedback | 2.372 (2.363 setelah 9 rating kosong dibuang) | 4 |
| ingredients (pendukung) | 31 | 4 |
| recipes (pendukung) | 145 | 3 |
| inventory_ledger (pendukung) | 2.790 | 8 |

Periode: 5 Oktober 2026 sampai 3 November 2026 (30 hari berturut-turut, Senin sampai Selasa, empat akhir pekan penuh). Rata-rata 214,6 transaksi per hari kerja dan 374,2 per hari akhir pekan untuk ketiga cabang.

Jumlah transaksi jauh di atas target minimum 1.500. Itu akibat dari kebutuhan okupansi: dengan 60 meja, transaksi yang terlalu sedikit membuat meja nyaris selalu kosong dan analisis okupansi tidak bermakna. Kalau mau lebih ringkas, turunkan `ORDER_SCALE` di `src/config.py` (misalnya 0.4 menghasilkan sekitar 3.000 transaksi, tetapi okupansi puncak akan jauh lebih rendah).

## Komposisi transaksi

| Cabang | Transaksi | Pendapatan (Rp) | Dine-in | Takeaway | Delivery |
|---|---:|---:|---:|---:|---:|
| Padang | 3.810 | 555.136.000 | 53% | 17% | 30% |
| Bukittinggi | 2.267 | 474.806.000 | 72% | 12% | 16% |
| Payakumbuh | 1.638 | 239.388.000 | 48% | 33% | 18% |

Rata-rata nilai transaksi Rp164.528 (median Rp143.000, rentang Rp28.000 sampai Rp556.000). Jam tersibuk 12.00 (1.321 transaksi), 13.00 (1.171), 19.00 (1.121), dan 18.00 (1.039). Kontribusi pendapatan terbesar dari kategori Lauk Utama (47,9%).

## KPI (tujuh KPI pada Tabel 6 laporan)

| KPI | Semua cabang | Padang | Bukittinggi | Payakumbuh |
|---|---:|---:|---:|---:|
| Total Revenue (Rp) | 1.269.330.000 | 555.136.000 | 474.806.000 | 239.388.000 |
| Total Orders | 7.715 | 3.810 | 2.267 | 1.638 |
| Avg. Preparation Time (menit) | 14,47 | 12,99 | 16,79 | 14,70 |
| Delayed Orders (%) | 15,01 | 8,92 | 23,86 | 16,91 |
| Occupancy Rate (%) | 18,55 | 19,04 | 22,33 | 12,69 |
| Profit Margin (%) | 45,63 | 45,80 | 45,64 | 45,23 |
| Food Waste (% nilai) | 5,89 | 5,29 | 6,33 | 6,42 |
| Rata-rata rating | 4,27 | 4,37 | 4,05 | 4,38 |

Keterangan:
- Okupansi dihitung dari menit meja terpakai dibanding menit meja tersedia pada jam 10.00 sampai 22.00. Rata-ratanya rendah karena meja kosong di jam sepi, tetapi ada jam yang mencapai 89,9%. Jam dengan okupansi di atas 85%: 2 kali di Padang dan 4 kali di Bukittinggi, tidak ada di Payakumbuh.
- Food waste gabungan memakai bobot nilai rupiah, bukan jumlah mentah, karena satuan bahan berbeda (kg, liter, butir). Rumus di laporan (`waste_qty / qty_terpakai`) tetap dipakai untuk per bahan.
- Pesanan terlambat berarti `prep_time_min > 20`. Hasilnya melebihi target 10% di laporan, itu disengaja supaya peringatan keterlambatan di dashboard punya data untuk diuji.

## Pola yang sengaja ada di data

- Puncak pesanan di jam makan siang dan makan malam; akhir pekan jauh lebih ramai, terutama Bukittinggi.
- Bukittinggi paling banyak terlambat (23,9%), dengan rating terendah (4,05).
- Pesanan terlambat dapat rating rata-rata 3,28 (377 ulasan), sedangkan yang tepat waktu 4,46 (1.986 ulasan).
- Lima menu bermargin di bawah 25%: Gulai Kepala Ikan Kakap (20,8%), Es Durian (21,9%), Jus Alpukat (22,6%), Rendang Daging (23,3%), Gulai Tunjang (23,7%). Margin tertinggi 90,5%. Menu-menu ini menyumbang 21,6% pendapatan; Rendang Daging adalah menu terlaris (3.484 porsi) sekaligus bermargin tipis.
- Grill jadi station paling lambat (median sekitar 15 menit), disusul Goreng, Wok, lalu Gulai.
- 13 dari 93 baris inventaris berada di bawah atau sama dengan stok minimum di akhir periode; 43 baris punya food waste di atas 5%. Bahan paling boros menurut persentase nilai: Alpukat (14,7%), Cabai Hijau (13,6%), Jeruk Peras (12,0%), Ikan Kakap (11,4%), Santan (10,5%).
- 74 calon pelanggan dine-in batal karena meja penuh lebih dari 15 menit; mereka tidak tercatat sebagai transaksi.

## Hasil validasi

`python -m src.validate_dataset --repro` pada `data/raw`: 84 OK, 7 temuan, 0 gagal. Ketujuh temuan memang data kotor yang disisipkan dan sudah didokumentasikan:

| Temuan | Jumlah baris |
|---|---:|
| prep_time_min kosong | 37 |
| dine_duration_min kosong (dine-in) | 13 |
| rating kosong | 9 |
| service_type tidak baku | 37 |
| payment_method tidak baku | 74 |
| prep_time_min di luar 0 sampai 90 menit | 21 |
| review_text bermasalah format | 21 |

`python -m src.validate_dataset --dir data/clean --strict`: 90 OK, 0 temuan, 0 gagal. Pengecekan reproduksibilitas (generator dijalankan ulang dengan seed sama, berkas CSV identik byte demi byte) juga lolos. Laporan lengkap ada di `docs/hasil_validasi_raw.txt` dan `docs/hasil_validasi_clean.txt`.

## Hal yang berbeda dari draf laporan

- Bab 1.8 menyebut 500 transaksi, 7 hari, dan 3 tabel. Dataset ini mengikuti permintaan terbaru: 30 hari, tujuh tabel utama, ribuan transaksi. Bagian itu di laporan perlu diperbarui.
- Draf laporan merencanakan duplikasi data pada data kotor. Duplikat primary key dan foreign key rusak tidak disisipkan, karena bertentangan dengan syarat relasi harus valid. Data kotor dibatasi ke nilai kosong, format tidak seragam, dan outlier pada kolom non-kunci.
- Batas pesanan terlambat di laporan masih "[isi]"; dipakai 20 menit (bisa diubah di `config.LATE_LIMIT_MIN`).
- Tabel `ingredients`, `recipes`, dan `inventory_ledger` tambahan (alasan di `skema_dan_relasi.md`).
