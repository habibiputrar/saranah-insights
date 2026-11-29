# Desain Dashboard SARANAH

Revisi 1 setelah pengujian prototype, 29 November 2026. Revisi ini menjadi acuan implementasi dashboard.

- `wireframe/`: 13 layar struktur antarmuka, dengan placeholder untuk logo, grafik, peta, dan isi tabel.
- `mockup/`: 13 layar visual dalam format SVG yang dapat diedit.
- `preview/`: pratinjau PNG untuk masing-masing layar.
- `mockup/Saranah Mockup.pdf` dan `wireframe/Saranah Wireframe.pdf`: kumpulan 13 layar revisi.
- `revise_design.py`: pembentukan desain dan pratinjau dari CSV bersih proyek. Memerlukan Python 3, Inkscape, dan `pdfunite` (Poppler).

## Perubahan setelah pengujian

Ringkasan didasarkan pada 16 baris respons: 8 menggunakan laptop/komputer dan 8 menggunakan ponsel. Data respons tidak diubah dan tidak dimasukkan ke folder desain.

| Masukan pengguna | Perubahan desain |
| --- | --- |
| Pemilihan tanggal awal dan akhir membingungkan | Dua kolom tanggal yang jelas, kalender Oktober–November, tanggal di luar periode dibuat redup, dan pilihan rentang cepat. |
| Reset filter kurang terlihat | Tombol berbingkai dengan ukuran dan posisi konsisten pada seluruh halaman. |
| Cabang yang dipilih kurang menonjol | Tombol cabang aktif berwarna hijau, penanda pilihan, pin yang disorot, dan panel informasi cabang. |
| Urutan menu terlaris kurang jelas | Nomor peringkat, penjelasan dasar pengurutan, dan penekanan pada baris teratas. |
| Pesanan terlambat dan stok menipis sulit ditemukan | Tautan langsung dari Ringkasan serta tabel khusus pada Operasional dan Inventaris. |
| Peta terlalu kecil dan informasi cabang kurang lengkap | Area peta diperbesar dan dilengkapi alamat ilustrasi, jam buka, kapasitas, pendapatan, dan jumlah pesanan. |
| Peringatan dan saran kurang jelas | Status faktual, satu kalimat tindakan, dan tombol menuju daftar terkait. |

Peta dan alamat cabang sengaja dibuat sebagai ilustrasi. Desain tidak memakai lokasi restoran nyata, tile peta, atau koordinat geografis sebagai bukti lokasi.

Angka transaksi, menu, dan persediaan pada mockup mengikuti `data/clean/`. Contoh seluruh periode mencakup 7.715 pesanan, pendapatan Rp1.269.330.000, 1.158 pesanan terlambat (15,01%), dan 13 pasangan bahan–cabang dengan stok kritis. Angka contoh lama yang berbeda sudah diganti.

## Pratinjau revisi

![Ringkasan dashboard](preview/mockup_01_Ringkasan.png)

![Pemilihan periode](preview/mockup_09_Filter_Periode.png)

![Peta ilustrasi cabang](preview/mockup_06_Cabang.png)

![Peringatan dan tindakan](preview/mockup_08_Peringatan.png)

## Cakupan skenario pengujian

| Skenario | Layar acuan |
| --- | --- |
| Melihat pendapatan dan jumlah pesanan | `01_Ringkasan.svg` |
| Memilih rentang tanggal | `09_Filter_Periode.svg` |
| Memilih satu cabang | `10_Filter_Cabang.svg` |
| Memilih kategori menu | `11_Filter_Kategori.svg` |
| Menemukan menu paling banyak terjual | `02_Penjualan.svg` |
| Menemukan pesanan terlambat | `03_Operasional.svg` |
| Menemukan bahan yang stoknya menipis | `04_Inventaris.svg` |
| Melihat peta dan informasi tiga cabang | `06_Cabang.svg`, `12_Cabang_Bukittinggi.svg`, `13_Cabang_Payakumbuh.svg` |
| Membaca peringatan dan tindakan | `08_Peringatan.svg` |
| Mengembalikan filter awal | Tombol Reset filter pada seluruh halaman |

## Perilaku untuk implementasi

1. Filter tanggal dibatasi pada periode data tersedia. Tanggal akhir tidak boleh mendahului tanggal mulai.
2. Penerapan filter memperbarui KPI, grafik, tabel, dan peringatan sesuai cakupannya. Jika hasilnya kosong, tampilkan kondisi tanpa data.
3. Reset filter mengembalikan seluruh periode, semua cabang, dan semua kategori, tanpa memerlukan muat ulang halaman.
4. Pemilihan pin atau tombol cabang memperbarui penanda aktif dan informasi cabang yang sama.
5. Peringatan dibentuk dari kondisi data, bukan teks tetap. Tombol Lihat pesanan dan Lihat stok membuka daftar terkait.
6. Pada ponsel, navigasi menjadi menu buka-tutup, kartu dan grafik disusun vertikal, serta tabel bergulir di dalam area tabel.

SVG adalah rancangan statis. Interaksi di atas belum menjadi bukti fungsi aplikasi; pengujian berikutnya dilakukan setelah implementasi. Tidak ada siklus revisi desain tambahan yang direncanakan sebelum coding.

## Figma

[File Figma](https://www.figma.com/design/QMLEpsoLWbjcSplc2qkjXc/Saranah-Desain-Konsep?node-id=25-2587)

Perubahan SVG dalam repositori tidak otomatis mengubah file atau koneksi prototype Figma. Impor berkas revisi dan sambungkan interaksinya bila file Figma juga diperbarui.
