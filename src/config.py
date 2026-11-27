"""Parameter simulasi dan master data SARANAH."""
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "clean"
DOCS_DIR = BASE_DIR / "docs"

SEED = 20261005
START_DATE = date(2026, 10, 5)      # Senin
N_DAYS = 30
ORDER_SCALE = 1.0                   # turunkan (mis. 0.4) kalau mau transaksi lebih sedikit
LATE_LIMIT_MIN = 20                 # pesanan dianggap terlambat jika prep_time_min > 20
OPEN_HOUR, CLOSE_HOUR = 10, 22

# ---------------------------------------------------------------- cabang
BRANCHES = [
    {"branch_id": "BR-01", "branch_name": "SARANAH Padang", "city": "Padang",
     "address": "Jl. Khatib Sulaiman No. 15 (alamat simulasi)",
     "latitude": -0.9215, "longitude": 100.3605, "n_tables": 25},
    {"branch_id": "BR-02", "branch_name": "SARANAH Bukittinggi", "city": "Bukittinggi",
     "address": "Jl. Ahmad Yani No. 21 (alamat simulasi)",
     "latitude": -0.3053, "longitude": 100.3692, "n_tables": 20},
    {"branch_id": "BR-03", "branch_name": "SARANAH Payakumbuh", "city": "Payakumbuh",
     "address": "Jl. Soekarno-Hatta No. 8 (alamat simulasi)",
     "latitude": -0.2297, "longitude": 100.6329, "n_tables": 15},
]

# komposisi kapasitas meja: {kapasitas: jumlah meja}
TABLE_LAYOUT = {
    "BR-01": {2: 6, 4: 12, 6: 5, 8: 2},
    "BR-02": {2: 4, 4: 9, 6: 5, 8: 2},
    "BR-03": {2: 4, 4: 7, 6: 3, 8: 1},
}

# karakter tiap cabang
BRANCH_PROFILE = {
    "BR-01": {   # kota besar, ramai makan siang pekerja kantor, banyak pesan antar
        "base_orders": 100, "weekend_mult": 1.60, "hour_shape": "urban",
        "service_mix": {"dine-in": 0.55, "takeaway": 0.18, "delivery": 0.27},
        "party_probs": [0.17, 0.30, 0.18, 0.20, 0.07, 0.06, 0.01, 0.01],
        "kitchen_capacity": 34, "prep_extra": 0.0, "service_bias": 0.0,
        "waste_mult": 1.00,
        "menu_bias": {"Ayam Pop": 1.25, "Gulai Kepala Ikan Kakap": 1.4, "Soto Padang": 1.3,
                      "Teh Talua": 1.2, "Es Teh Manis": 1.2},
    },
    "BR-02": {   # kota wisata, akhir pekan sangat ramai, rombongan keluarga
        "base_orders": 56, "weekend_mult": 2.10, "hour_shape": "tourist",
        "service_mix": {"dine-in": 0.74, "takeaway": 0.12, "delivery": 0.14},
        "party_probs": [0.06, 0.16, 0.16, 0.24, 0.12, 0.14, 0.06, 0.06],
        "kitchen_capacity": 25, "prep_extra": 0.8, "service_bias": -0.10,
        "waste_mult": 1.15,
        "menu_bias": {"Dendeng Batokok": 1.45, "Sate Padang": 1.4, "Gulai Tunjang": 1.5,
                      "Itik Lado Mudo": 1.6, "Kopi Kawa Daun": 1.5, "Es Durian": 1.4},
    },
    "BR-03": {   # kota kecil, pelanggan lokal, makan siang dan bungkus
        "base_orders": 48, "weekend_mult": 1.30, "hour_shape": "local",
        "service_mix": {"dine-in": 0.50, "takeaway": 0.33, "delivery": 0.17},
        "party_probs": [0.18, 0.28, 0.20, 0.20, 0.06, 0.05, 0.02, 0.01],
        "kitchen_capacity": 17, "prep_extra": 0.3, "service_bias": 0.10,
        "waste_mult": 1.30,
        "menu_bias": {"Rendang Daging": 1.35, "Ayam Pop": 1.2, "Paket Hemat Ayam Pop": 1.5,
                      "Ayam Balado": 1.3},
    },
}

# bobot per jam 10.00 sampai 21.00
HOUR_SHAPES = {
    "urban":   [0.25, 0.8, 2.4, 2.1, 0.7, 0.3, 0.35, 0.7, 1.7, 2.0, 1.0, 0.25],
    "tourist": [0.2, 0.7, 1.9, 2.0, 1.1, 0.6, 0.6, 1.0, 2.0, 2.2, 1.2, 0.3],
    "local":   [0.4, 1.2, 2.6, 1.8, 0.5, 0.25, 0.25, 0.5, 1.4, 1.5, 0.7, 0.2],
}
DOW_MULT = [0.92, 0.90, 0.95, 1.00, 1.12]   # Senin sampai Jumat; Sabtu Minggu pakai weekend_mult
DAILY_TREND = 0.003                         # kenaikan ringan per hari
PAYDAY_RANGE = (date(2026, 10, 25), date(2026, 11, 1))
PAYDAY_MULT = 1.10
RAIN_DAYS = {date(2026, 10, 14), date(2026, 10, 21), date(2026, 10, 29)}
RAIN_DINEIN_MULT, RAIN_DELIVERY_MULT = 0.82, 1.35

PAYMENT_MIX = {
    "dine-in":  {"Tunai": 0.30, "QRIS": 0.38, "Kartu Debit": 0.17, "Dompet Digital": 0.15},
    "takeaway": {"Tunai": 0.32, "QRIS": 0.40, "Kartu Debit": 0.10, "Dompet Digital": 0.18},
    "delivery": {"Tunai": 0.20, "QRIS": 0.25, "Kartu Debit": 0.00, "Dompet Digital": 0.55},
}

# waktu masak per station (rata-rata, simpangan baku) dalam menit
STATION_PREP = {
    "Cold Station": (2.5, 0.8),
    "Bar": (3.5, 1.1),
    "Gulai": (5.0, 1.6),
    "Wok": (6.5, 2.0),
    "Goreng": (8.5, 2.4),
    "Grill": (11.0, 3.0),
}
# urutan station penentu (paling lambat dulu), dipakai notebook untuk analisis per station
STATION_PRIORITY = ["Grill", "Goreng", "Wok", "Gulai", "Bar", "Cold Station"]

FEEDBACK_PROB = {"dine-in": 0.34, "takeaway": 0.20, "delivery": 0.30}

# ---------------------------------------------------------------- bahan baku
# (nama, satuan, harga per satuan Rp, laju terbuang rata-rata, hari cakupan stok minimum)
INGREDIENTS = [
    ("Daging Sapi", "kg", 140000, 0.035, 2.0),
    ("Tunjang Sapi", "kg", 75000, 0.040, 2.0),
    ("Ayam Potong", "kg", 42000, 0.045, 2.0),
    ("Daging Itik", "kg", 78000, 0.050, 2.0),
    ("Ikan Kakap", "kg", 78000, 0.090, 1.5),
    ("Paru Sapi", "kg", 58000, 0.050, 2.0),
    ("Telur Ayam", "butir", 2500, 0.030, 3.0),
    ("Santan Kelapa", "liter", 28000, 0.080, 1.5),
    ("Cabai Merah", "kg", 48000, 0.070, 2.0),
    ("Cabai Hijau", "kg", 42000, 0.070, 2.0),
    ("Bawang Merah", "kg", 38000, 0.040, 4.0),
    ("Bawang Putih", "kg", 36000, 0.030, 4.0),
    ("Rempah Bumbu Dasar", "kg", 90000, 0.020, 5.0),
    ("Beras", "kg", 15500, 0.025, 5.0),
    ("Kentang", "kg", 17000, 0.040, 4.0),
    ("Daun Singkong", "kg", 9000, 0.120, 1.0),
    ("Terong", "kg", 13000, 0.080, 2.0),
    ("Nangka Muda", "kg", 11000, 0.070, 2.0),
    ("Minyak Goreng", "liter", 19500, 0.020, 4.0),
    ("Arang", "kg", 9500, 0.020, 4.0),
    ("Tepung", "kg", 14000, 0.030, 5.0),
    ("Gula Pasir", "kg", 18000, 0.015, 5.0),
    ("Teh", "kg", 85000, 0.010, 6.0),
    ("Kopi Daun Kawa", "kg", 60000, 0.020, 6.0),
    ("Jeruk Peras", "kg", 26000, 0.100, 2.0),
    ("Alpukat", "kg", 32000, 0.110, 1.5),
    ("Susu Kental Manis", "kaleng", 14500, 0.010, 6.0),
    ("Pasta Durian", "kg", 95000, 0.030, 5.0),
    ("Pisang", "kg", 16000, 0.090, 2.0),
    ("Air Mineral", "botol", 2600, 0.005, 6.0),
    ("Es Batu", "kg", 3000, 0.100, 1.0),
]
ING_ID = {name: f"ING-{i:02d}" for i, (name, *_rest) in enumerate(INGREDIENTS, start=1)}
INT_UNITS = {"butir", "kaleng", "botol"}

# ---------------------------------------------------------------- menu
# (nama, kategori, station, harga jual, bobot populer, peran dalam pesanan)
MENU = [
    ("Rendang Daging", "Lauk Utama", "Gulai", 35000, 0.17, "main"),
    ("Dendeng Batokok", "Lauk Utama", "Grill", 38000, 0.12, "main"),
    ("Ayam Pop", "Lauk Utama", "Goreng", 32000, 0.15, "main"),
    ("Gulai Tunjang", "Lauk Utama", "Gulai", 31000, 0.08, "main"),
    ("Sate Padang", "Sate dan Sup", "Grill", 28000, 0.11, "main"),
    ("Gulai Ayam", "Lauk Utama", "Gulai", 30000, 0.07, "main"),
    ("Gulai Kepala Ikan Kakap", "Lauk Utama", "Gulai", 58000, 0.04, "main"),
    ("Ayam Balado", "Lauk Utama", "Goreng", 32000, 0.06, "main"),
    ("Ikan Bakar Lado Mudo", "Lauk Utama", "Grill", 45000, 0.05, "main"),
    ("Itik Lado Mudo", "Lauk Utama", "Wok", 42000, 0.04, "main"),
    ("Soto Padang", "Sate dan Sup", "Gulai", 28000, 0.05, "main"),
    ("Paket Hemat Ayam Pop", "Paket", "Goreng", 36000, 0.05, "main"),
    ("Paket Rendang Komplit", "Paket", "Gulai", 45000, 0.04, "main"),
    ("Paru Goreng", "Lauk Pendamping", "Goreng", 18000, 0.30, "side"),
    ("Telur Dadar Barandam", "Lauk Pendamping", "Goreng", 15000, 0.35, "side"),
    ("Perkedel Kentang", "Lauk Pendamping", "Goreng", 10000, 0.35, "side"),
    ("Gulai Cubadak Nangka", "Sayur", "Wok", 14000, 0.30, "veg"),
    ("Daun Singkong Rebus", "Sayur", "Wok", 8000, 0.40, "veg"),
    ("Terong Balado", "Sayur", "Wok", 12000, 0.30, "veg"),
    ("Nasi Putih", "Nasi", "Cold Station", 6000, 1.00, "staple"),
    ("Teh Talua", "Minuman", "Bar", 15000, 0.16, "drink"),
    ("Es Teh Manis", "Minuman", "Bar", 6000, 0.30, "drink"),
    ("Es Jeruk", "Minuman", "Bar", 14000, 0.14, "drink"),
    ("Kopi Kawa Daun", "Minuman", "Bar", 10000, 0.08, "drink"),
    ("Jus Alpukat", "Minuman", "Bar", 19000, 0.10, "drink"),
    ("Es Kopi Susu Minang", "Minuman", "Bar", 18000, 0.07, "drink"),
    ("Air Mineral", "Minuman", "Bar", 5000, 0.15, "drink"),
    ("Es Cendol", "Dessert", "Cold Station", 14000, 0.50, "dessert"),
    ("Es Durian", "Dessert", "Cold Station", 21000, 0.25, "dessert"),
    ("Pisang Goreng Madu", "Dessert", "Goreng", 13000, 0.25, "dessert"),
]
MENU_ID = {m[0]: f"M-{i:02d}" for i, m in enumerate(MENU, start=1)}

# resep per porsi: nama menu -> [(nama bahan, jumlah)]
RECIPES = {
    "Rendang Daging": [("Daging Sapi", 0.14), ("Santan Kelapa", 0.08), ("Rempah Bumbu Dasar", 0.025),
                       ("Cabai Merah", 0.03), ("Bawang Merah", 0.02), ("Bawang Putih", 0.01),
                       ("Minyak Goreng", 0.01)],
    "Dendeng Batokok": [("Daging Sapi", 0.12), ("Cabai Hijau", 0.05), ("Bawang Merah", 0.02),
                        ("Minyak Goreng", 0.02), ("Arang", 0.05), ("Rempah Bumbu Dasar", 0.01)],
    "Ayam Pop": [("Ayam Potong", 0.25), ("Santan Kelapa", 0.05), ("Rempah Bumbu Dasar", 0.01),
                 ("Bawang Putih", 0.01), ("Minyak Goreng", 0.04), ("Cabai Merah", 0.03)],
    "Gulai Tunjang": [("Tunjang Sapi", 0.20), ("Santan Kelapa", 0.12), ("Rempah Bumbu Dasar", 0.03),
                      ("Cabai Merah", 0.03), ("Bawang Merah", 0.03)],
    "Sate Padang": [("Daging Sapi", 0.09), ("Rempah Bumbu Dasar", 0.02), ("Arang", 0.10),
                    ("Cabai Merah", 0.02), ("Beras", 0.08), ("Minyak Goreng", 0.01)],
    "Gulai Ayam": [("Ayam Potong", 0.22), ("Santan Kelapa", 0.10), ("Rempah Bumbu Dasar", 0.025),
                   ("Cabai Merah", 0.02), ("Bawang Merah", 0.02)],
    "Gulai Kepala Ikan Kakap": [("Ikan Kakap", 0.45), ("Santan Kelapa", 0.15), ("Rempah Bumbu Dasar", 0.04),
                                ("Cabai Merah", 0.04), ("Bawang Merah", 0.03)],
    "Ayam Balado": [("Ayam Potong", 0.25), ("Cabai Merah", 0.06), ("Bawang Merah", 0.03),
                    ("Minyak Goreng", 0.05), ("Rempah Bumbu Dasar", 0.01)],
    "Ikan Bakar Lado Mudo": [("Ikan Kakap", 0.30), ("Cabai Hijau", 0.06), ("Bawang Merah", 0.03),
                             ("Arang", 0.15), ("Minyak Goreng", 0.02), ("Rempah Bumbu Dasar", 0.01)],
    "Itik Lado Mudo": [("Daging Itik", 0.25), ("Cabai Hijau", 0.08), ("Bawang Merah", 0.03),
                       ("Rempah Bumbu Dasar", 0.02), ("Minyak Goreng", 0.03), ("Santan Kelapa", 0.05)],
    "Soto Padang": [("Daging Sapi", 0.07), ("Kentang", 0.03), ("Rempah Bumbu Dasar", 0.02),
                    ("Minyak Goreng", 0.03), ("Bawang Merah", 0.02), ("Beras", 0.05)],
    "Paket Hemat Ayam Pop": [("Ayam Potong", 0.25), ("Santan Kelapa", 0.05), ("Rempah Bumbu Dasar", 0.01),
                             ("Bawang Putih", 0.01), ("Minyak Goreng", 0.04), ("Cabai Merah", 0.03),
                             ("Beras", 0.12), ("Teh", 0.004), ("Gula Pasir", 0.025), ("Es Batu", 0.12)],
    "Paket Rendang Komplit": [("Daging Sapi", 0.14), ("Santan Kelapa", 0.11), ("Rempah Bumbu Dasar", 0.025),
                              ("Cabai Merah", 0.03), ("Bawang Merah", 0.02), ("Bawang Putih", 0.01),
                              ("Minyak Goreng", 0.01), ("Beras", 0.12), ("Daun Singkong", 0.10),
                              ("Teh", 0.004), ("Gula Pasir", 0.025), ("Es Batu", 0.12)],
    "Paru Goreng": [("Paru Sapi", 0.10), ("Tepung", 0.02), ("Minyak Goreng", 0.05),
                    ("Rempah Bumbu Dasar", 0.01), ("Cabai Merah", 0.01)],
    "Telur Dadar Barandam": [("Telur Ayam", 2), ("Bawang Merah", 0.02), ("Cabai Merah", 0.01),
                             ("Minyak Goreng", 0.04), ("Tepung", 0.02)],
    "Perkedel Kentang": [("Kentang", 0.10), ("Telur Ayam", 0.5), ("Bawang Merah", 0.01),
                         ("Minyak Goreng", 0.04), ("Daging Sapi", 0.02)],
    "Gulai Cubadak Nangka": [("Nangka Muda", 0.15), ("Santan Kelapa", 0.10), ("Rempah Bumbu Dasar", 0.02),
                             ("Cabai Merah", 0.02), ("Bawang Merah", 0.01)],
    "Daun Singkong Rebus": [("Daun Singkong", 0.10), ("Santan Kelapa", 0.03), ("Rempah Bumbu Dasar", 0.005)],
    "Terong Balado": [("Terong", 0.15), ("Cabai Merah", 0.04), ("Bawang Merah", 0.02), ("Minyak Goreng", 0.03)],
    "Nasi Putih": [("Beras", 0.12)],
    "Teh Talua": [("Telur Ayam", 1), ("Teh", 0.005), ("Gula Pasir", 0.03)],
    "Es Teh Manis": [("Teh", 0.004), ("Gula Pasir", 0.025), ("Es Batu", 0.12)],
    "Es Jeruk": [("Jeruk Peras", 0.25), ("Gula Pasir", 0.02), ("Es Batu", 0.10)],
    "Kopi Kawa Daun": [("Kopi Daun Kawa", 0.01), ("Gula Pasir", 0.02)],
    "Jus Alpukat": [("Alpukat", 0.32), ("Susu Kental Manis", 0.25), ("Gula Pasir", 0.02), ("Es Batu", 0.15)],
    "Es Kopi Susu Minang": [("Kopi Daun Kawa", 0.015), ("Susu Kental Manis", 0.25), ("Gula Pasir", 0.01),
                            ("Es Batu", 0.12)],
    "Air Mineral": [("Air Mineral", 1)],
    "Es Cendol": [("Tepung", 0.05), ("Santan Kelapa", 0.06), ("Gula Pasir", 0.04), ("Es Batu", 0.15)],
    "Es Durian": [("Pasta Durian", 0.12), ("Susu Kental Manis", 0.30), ("Gula Pasir", 0.01), ("Es Batu", 0.15)],
    "Pisang Goreng Madu": [("Pisang", 0.15), ("Tepung", 0.05), ("Minyak Goreng", 0.06), ("Gula Pasir", 0.01)],
}

N_CRITICAL_PAIRS = 8         # pasangan bahan-cabang yang sengaja dibuat menipis di akhir periode
DIRTY_RATE = 0.006           # proporsi baris yang diberi masalah kualitas data (raw)
