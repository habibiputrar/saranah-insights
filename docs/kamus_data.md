# Kamus Data

Nilai uang menggunakan rupiah dan waktu menggunakan WIB. Kunci utama (PK) adalah pengenal unik setiap catatan. Kunci penghubung (FK) mengacu pada catatan di tabel lain. Contoh berikut diambil dari data bersih.

## branches

| Kolom | Tipe data | Jenis data | Keterangan | Contoh |
|---|---|---|---|---|
| `branch_id` | Teks | Nominal | PK, `BR-01` Padang, `BR-02` Bukittinggi, `BR-03` Payakumbuh | BR-01 |
| `branch_name` | Teks | Nominal | Nama cabang | SARANAH Padang |
| `city` | Teks | Nominal | Kota | Padang |
| `address` | Teks | Nominal | Alamat simulasi, bukan lokasi usaha nyata | Jl. Khatib Sulaiman No. 15 (alamat simulasi) |
| `latitude` | Desimal | Interval | Koordinat perkiraan di kota terkait, untuk peta | -0.9215 |
| `longitude` | Desimal | Interval | Koordinat perkiraan di kota terkait, untuk peta | 100.3605 |

## tables

| Kolom | Tipe data | Jenis data | Keterangan | Contoh |
|---|---|---|---|---|
| `table_id` | Teks | Nominal | PK, contoh `BR01-T07` | BR01-T01 |
| `branch_id` | Teks | Nominal | FK ke branches | BR-01 |
| `table_no` | Bilangan bulat | Nominal | Nomor meja di cabang | 1 |
| `capacity` | Bilangan bulat | Rasio | Kapasitas kursi (2, 4, 6, atau 8) | 2 |

## menu_cost

| Kolom | Tipe data | Jenis data | Keterangan | Contoh |
|---|---|---|---|---|
| `menu_id` | Teks | Nominal | PK, `M-01` sampai `M-30` | M-01 |
| `menu_name` | Teks | Nominal | Nama menu | Rendang Daging |
| `category` | Teks | Nominal | Lauk Utama, Sate dan Sup, Paket, Lauk Pendamping, Sayur, Nasi, Minuman, Dessert | Lauk Utama |
| `station` | Teks | Nominal | Bagian dapur: Grill, Goreng, Wok, Gulai, Bar, Cold Station | Gulai |
| `selling_price` | Bilangan bulat | Rasio | Harga jual per porsi (Rp) | 35000 |
| `food_cost` | Bilangan bulat | Rasio | Estimasi biaya bahan per porsi (Rp) dari resep | 26850 |

## orders

| Kolom | Tipe data | Jenis data | Keterangan | Contoh |
|---|---|---|---|---|
| `order_id` | Teks | Nominal | PK, `ORD-00001` dan seterusnya, urut menurut waktu | ORD-00001 |
| `branch_id` | Teks | Nominal | FK ke branches | BR-01 |
| `table_id` | Teks | Nominal | FK ke tables, hanya untuk `dine-in` | BR01-T07 |
| `order_datetime` | Tanggal dan waktu | Interval | Waktu pesanan masuk (untuk dine-in, saat duduk di meja) | 2026-10-05 10:20:09 |
| `service_type` | Teks | Nominal | `dine-in`, `takeaway`, `delivery` | dine-in |
| `payment_method` | Teks | Nominal | Tunai, QRIS, Kartu Debit, Dompet Digital | Tunai |
| `total_amount` | Bilangan bulat | Rasio | Jumlah nilai item, sebelum pajak dan biaya layanan (Rp) | 281000 |
| `prep_time_min` | Desimal | Rasio | Waktu persiapan dapur sampai siap saji (menit) | 15.9 |
| `dine_duration_min` | Desimal | Rasio | Lama meja dipakai (menit), hanya `dine-in` | 63.0 |

## order_items

| Kolom | Tipe data | Jenis data | Keterangan | Contoh |
|---|---|---|---|---|
| `order_item_id` | Teks | Nominal | PK, `OI-000001` dan seterusnya | OI-000001 |
| `order_id` | Teks | Nominal | FK ke orders | ORD-00001 |
| `menu_id` | Teks | Nominal | FK ke menu_cost | M-08 |
| `qty` | Bilangan bulat | Rasio | Jumlah porsi | 1 |
| `unit_price` | Bilangan bulat | Rasio | Harga satuan saat transaksi (Rp) | 32000 |

## inventory

| Kolom | Tipe data | Jenis data | Keterangan | Contoh |
|---|---|---|---|---|
| `inventory_id` | Teks | Nominal | PK, `INV-001` dan seterusnya | INV-001 |
| `item_id` | Teks | Nominal | FK ke ingredients | ING-01 |
| `item_name` | Teks | Nominal | Nama bahan | Daging Sapi |
| `branch_id` | Teks | Nominal | FK ke branches | BR-01 |
| `unit` | Teks | Nominal | Satuan: kg, liter, butir, kaleng, botol | kg |
| `stock_qty` | Desimal | Rasio | Stok pada akhir hari ke-30 | 40.582 |
| `min_stock` | Desimal | Rasio | Batas stok minimum (kurang lebih kebutuhan beberapa hari) | 35.749 |
| `used_qty` | Desimal | Rasio | Total bahan terpakai 30 hari | 536.23 |
| `waste_qty` | Desimal | Rasio | Total bahan terbuang 30 hari | 21.684 |

## feedback

| Kolom | Tipe data | Jenis data | Keterangan | Contoh |
|---|---|---|---|---|
| `feedback_id` | Teks | Nominal | PK, `FB-00001` dan seterusnya | FB-00001 |
| `order_id` | Teks | Nominal | FK ke orders, tidak ada duplikat | ORD-00005 |
| `rating` | Bilangan bulat | Ordinal | 1 sampai 5 | 4 |
| `review_text` | Teks | Nominal | Ulasan singkat bahasa Indonesia | Paket Rendang Komplit bumbunya terasa dan segar. Pesanan datang tepat waktu. |

## ingredients

| Kolom | Tipe data | Jenis data | Keterangan | Contoh |
|---|---|---|---|---|
| `item_id` | Teks | Nominal | PK, `ING-01` sampai `ING-31` | ING-01 |
| `item_name` | Teks | Nominal | Nama dan satuan bahan | Daging Sapi |
| `unit` | Teks | Nominal | Nama dan satuan bahan | kg |
| `unit_cost` | Bilangan bulat | Rasio | Harga per satuan (Rp), sama untuk semua cabang | 140000 |

## recipes

| Kolom | Tipe data | Jenis data | Keterangan | Contoh |
|---|---|---|---|---|
| `menu_id` | Teks | Nominal | PK bagian 1, FK ke menu_cost | M-01 |
| `item_id` | Teks | Nominal | PK bagian 2, FK ke ingredients | ING-01 |
| `qty_per_portion` | Desimal | Rasio | Bahan per satu porsi menu, dalam satuan bahan | 0.14 |

## inventory_ledger

| Kolom | Tipe data | Jenis data | Keterangan | Contoh |
|---|---|---|---|---|
| `ledger_id` | Teks | Nominal | PK, `LDG-00001` dan seterusnya | LDG-00001 |
| `date` | Tanggal | Interval | Hari ke-1 sampai ke-30 | 2026-10-05 |
| `inventory_id` | Teks | Nominal | FK ke inventory | INV-001 |
| `opening_stock` | Desimal | Rasio | Stok awal hari | 71.498 |
| `purchase_qty` | Desimal | Rasio | Bahan masuk hari itu | 0.0 |
| `used_qty` | Desimal | Rasio | Pemakaian dari penjualan hari itu | 12.45 |
| `waste_qty` | Desimal | Rasio | Bahan terbuang hari itu | 0.393 |
| `closing_stock` | Desimal | Rasio | `opening + purchase - used - waste` | 58.655 |

## Isian kosong

Pada pesanan bungkus dan antar, `table_id` serta `dine_duration_min` tidak diisi karena pelanggan tidak memakai meja. Data mentah juga mengandung kesalahan yang disisipkan untuk latihan, termasuk waktu persiapan dan rating kosong. Penanganannya tersedia pada notebook.
