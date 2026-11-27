# Kamus Data

Semua uang dalam rupiah (bilangan bulat). Waktu dalam WIB, format `YYYY-MM-DD HH:MM:SS`. Berkas CSV memakai UTF-8. Tanda `*` artinya boleh kosong.

## branches
| Kolom | Tipe | Keterangan |
|---|---|---|
| branch_id | teks | PK, `BR-01` Padang, `BR-02` Bukittinggi, `BR-03` Payakumbuh |
| branch_name | teks | Nama cabang |
| city | teks | Kota |
| address | teks | Alamat simulasi, bukan lokasi usaha nyata |
| latitude, longitude | desimal | Koordinat perkiraan di kota terkait, untuk peta |

## tables
| Kolom | Tipe | Keterangan |
|---|---|---|
| table_id | teks | PK, contoh `BR01-T07` |
| branch_id | teks | FK ke branches |
| table_no | bilangan bulat | Nomor meja di cabang |
| capacity | bilangan bulat | Kapasitas kursi (2, 4, 6, atau 8) |

## menu_cost
| Kolom | Tipe | Keterangan |
|---|---|---|
| menu_id | teks | PK, `M-01` sampai `M-30` |
| menu_name | teks | Nama menu |
| category | teks | Lauk Utama, Sate dan Sup, Paket, Lauk Pendamping, Sayur, Nasi, Minuman, Dessert |
| station | teks | Bagian dapur: Grill, Goreng, Wok, Gulai, Bar, Cold Station |
| selling_price | bilangan bulat | Harga jual per porsi (Rp) |
| food_cost | bilangan bulat | Estimasi biaya bahan per porsi (Rp) dari resep |

Margin tidak disimpan, dihitung `(selling_price - food_cost) / selling_price`.

## orders
| Kolom | Tipe | Keterangan |
|---|---|---|
| order_id | teks | PK, `ORD-00001` dst, urut menurut waktu |
| branch_id | teks | FK ke branches |
| table_id | teks* | FK ke tables, hanya untuk `dine-in` |
| order_datetime | waktu | Waktu pesanan masuk (untuk dine-in, saat duduk di meja) |
| service_type | teks | `dine-in`, `takeaway`, `delivery` |
| payment_method | teks | Tunai, QRIS, Kartu Debit, Dompet Digital |
| total_amount | bilangan bulat | Jumlah nilai item, sebelum pajak dan biaya layanan (Rp) |
| prep_time_min | desimal | Waktu persiapan dapur sampai siap saji (menit) |
| dine_duration_min | bilangan bulat* | Lama meja dipakai (menit), hanya `dine-in` |

Pesanan terlambat: `prep_time_min > 20`. Aturan ini ada di `config.LATE_LIMIT_MIN`.

## order_items
| Kolom | Tipe | Keterangan |
|---|---|---|
| order_item_id | teks | PK, `OI-000001` dst |
| order_id | teks | FK ke orders |
| menu_id | teks | FK ke menu_cost |
| qty | bilangan bulat | Jumlah porsi |
| unit_price | bilangan bulat | Harga satuan saat transaksi (Rp) |

## inventory
Satu baris per bahan per cabang, mewakili total 30 hari.

| Kolom | Tipe | Keterangan |
|---|---|---|
| inventory_id | teks | PK, `INV-001` dst |
| item_id | teks | FK ke ingredients |
| item_name | teks | Nama bahan |
| branch_id | teks | FK ke branches |
| unit | teks | Satuan: kg, liter, butir, kaleng, botol |
| stock_qty | desimal | Stok pada akhir hari ke-30 |
| min_stock | desimal | Batas stok minimum (kurang lebih kebutuhan beberapa hari) |
| used_qty | desimal | Total bahan terpakai 30 hari |
| waste_qty | desimal | Total bahan terbuang 30 hari |

Stok kritis: `stock_qty <= min_stock`. Food waste per bahan: `waste_qty / used_qty`. Untuk angka gabungan antar bahan dipakai nilai rupiah (`qty x unit_cost`), karena satuan bahan berbeda-beda.

## feedback
| Kolom | Tipe | Keterangan |
|---|---|---|
| feedback_id | teks | PK, `FB-00001` dst |
| order_id | teks | FK ke orders, tidak ada duplikat |
| rating | bilangan bulat | 1 sampai 5 |
| review_text | teks | Ulasan singkat bahasa Indonesia |

## ingredients (pendukung)
| Kolom | Tipe | Keterangan |
|---|---|---|
| item_id | teks | PK, `ING-01` sampai `ING-31` |
| item_name, unit | teks | Nama dan satuan bahan |
| unit_cost | bilangan bulat | Harga per satuan (Rp), sama untuk semua cabang |

## recipes (pendukung)
| Kolom | Tipe | Keterangan |
|---|---|---|
| menu_id | teks | PK bagian 1, FK ke menu_cost |
| item_id | teks | PK bagian 2, FK ke ingredients |
| qty_per_portion | desimal | Bahan per satu porsi menu, dalam satuan bahan |

## inventory_ledger (pendukung)
| Kolom | Tipe | Keterangan |
|---|---|---|
| ledger_id | teks | PK, `LDG-00001` dst |
| date | tanggal | Hari ke-1 sampai ke-30 |
| inventory_id | teks | FK ke inventory |
| opening_stock | desimal | Stok awal hari |
| purchase_qty | desimal | Bahan masuk hari itu |
| used_qty | desimal | Pemakaian dari penjualan hari itu |
| waste_qty | desimal | Bahan terbuang hari itu |
| closing_stock | desimal | `opening + purchase - used - waste` |
