# Skema dan Relasi Tabel

Data terdiri dari tujuh tabel utama dan tiga tabel pendukung. Hubungan antartabel ditampilkan pada [ERD](ERD.png). Kunci utama (primary key) membedakan setiap catatan, sedangkan kunci penghubung (foreign key) menghubungkan catatan dengan tabel lain.

## Tabel utama

| Tabel | Isi | Primary key |
|---|---|---|
| `branches` | 3 cabang, kota, alamat simulasi, koordinat | `branch_id` |
| `tables` | 60 meja (25 + 20 + 15) beserta kapasitas | `table_id` |
| `menu_cost` | 30 menu, kategori, station dapur, harga jual, biaya bahan per porsi | `menu_id` |
| `orders` | satu baris per transaksi | `order_id` |
| `order_items` | satu baris per menu dalam transaksi | `order_item_id` |
| `inventory` | ringkasan 30 hari per bahan per cabang | `inventory_id` |
| `feedback` | rating dan ulasan, paling banyak satu per transaksi | `feedback_id` |

## Tabel pendukung

Tabel pendukung menghubungkan pemakaian bahan dengan penjualan serta riwayat persediaan.

| Tabel | Isi | Primary key |
|---|---|---|
| `ingredients` | Nama bahan, satuan, dan harga satuan untuk perhitungan biaya menu serta bahan terbuang. | `item_id` |
| `recipes` | Takaran bahan setiap porsi menu untuk menghitung pemakaian bahan dari penjualan. | `menu_id` + `item_id` |
| `inventory_ledger` | Riwayat harian stok awal, pembelian, pemakaian, bahan terbuang, dan stok akhir. | `ledger_id` |

## Relasi (foreign key)

| Tabel anak | Kolom | Tabel induk | Kardinalitas |
|---|---|---|---|
| `tables` | `branch_id` | `branches` | banyak meja ke satu cabang |
| `orders` | `branch_id` | `branches` | banyak transaksi ke satu cabang |
| `orders` | `table_id` | `tables` | banyak transaksi ke satu meja, boleh kosong (bungkus dan antar tidak pakai meja) |
| `order_items` | `order_id` | `orders` | satu transaksi punya satu atau lebih item |
| `order_items` | `menu_id` | `menu_cost` | banyak item ke satu menu |
| `feedback` | `order_id` | `orders` | nol atau satu ulasan per transaksi |
| `recipes` | `menu_id`, `item_id` | `menu_cost`, `ingredients` | tabel penghubung menu dan bahan |
| `inventory` | `branch_id`, `item_id` | `branches`, `ingredients` | satu baris per bahan per cabang |
| `inventory_ledger` | `inventory_id` | `inventory` | 30 baris per baris inventory |

## Aturan konsistensi yang dijaga generator

- `orders.total_amount` sama dengan jumlah `qty x unit_price` dari item-itemnya.
- `order_items.unit_price` sama dengan `menu_cost.selling_price` (tidak ada perubahan harga selama periode).
- `menu_cost.food_cost` dihitung dari `recipes` x `ingredients.unit_cost`, dibulatkan ke Rp50.
- `inventory.used_qty` sama dengan penjualan item x resep, per bahan per cabang.
- Stok akhir hari ini sama dengan stok awal hari berikutnya; stok tidak pernah negatif.
- Setelah pembersihan, pesanan `dine-in` memiliki `table_id` dan `dine_duration_min`; pesanan lain keduanya kosong.
- Satu meja tidak dipakai dua pesanan pada waktu yang bersamaan.

## Catatan struktur

- Karena satu bahan tersedia di tiga cabang, digunakan `inventory_id` sebagai primary key dan `item_id` jadi foreign key ke `ingredients`. Kolom `item_name` dan `unit` tetap ada di `inventory` supaya bisa dibaca langsung; validasi memastikan isinya sama dengan `ingredients`.
- `inventory` ditambah relasi ke `ingredients` dan `inventory_ledger`.
- Kolom `station` dipakai untuk "bagian dapur" pada `menu_cost`.
