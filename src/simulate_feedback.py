"""Rating dan ulasan pelanggan. Rating dipengaruhi waktu persiapan dan antrean meja."""
import numpy as np
import pandas as pd

from . import config as cfg

SIGNATURE = {
    "Rendang Daging": (
        ["Rendangnya empuk dan bumbunya meresap sampai dalam", "Rendang dagingnya lembut, santannya pas",
         "Rendangnya mantap, pedasnya pas dan tidak enek"],
        ["Rendangnya agak alot dan bumbunya kurang meresap", "Rendangnya kurang hangat waktu disajikan",
         "Rendang terasa hambar, tidak seperti biasanya"]),
    "Dendeng Batokok": (
        ["Dendeng batokoknya renyah dan sambal lado mudanya segar", "Dendengnya gurih dan tidak terlalu keras"],
        ["Dendengnya terlalu keras dan agak asin", "Dendeng kurang garing, sambalnya biasa saja"]),
    "Ayam Pop": (
        ["Ayam popnya lembut dengan sambal yang pas", "Ayam popnya gurih dan tidak berminyak"],
        ["Ayam pop agak dingin dan sambalnya kurang", "Ayam popnya kurang berbumbu"]),
    "Gulai Tunjang": (
        ["Gulai tunjangnya lembut dan kuahnya kental", "Tunjangnya empuk, kuah gulainya gurih"],
        ["Tunjangnya kurang empuk dan kuahnya berminyak", "Gulai tunjang agak amis"]),
    "Sate Padang": (
        ["Sate Padangnya gurih, kuahnya kental dan pedasnya pas", "Satenya empuk dengan kuah yang mantap"],
        ["Kuah sate kurang kental dan dagingnya alot", "Satenya agak dingin waktu sampai"]),
}
GENERIC_POS = ["{m} enak, porsinya pas", "Rasa {m} khas dan konsisten", "{m} bumbunya terasa dan segar"]
GENERIC_MID = ["Rasa {m} lumayan, tapi tidak terlalu istimewa", "{m} biasa saja untuk harga segitu",
               "Makanannya standar, tidak ada yang istimewa"]
GENERIC_NEG = ["{m} kurang enak dan agak asin", "Rasa {m} hambar, tidak seperti biasanya",
               "{m} datang dalam keadaan kurang panas"]

LATE_LOW = ["Nunggu pesanan sampai {t} menit, kelamaan", "Pesanan datang lama sekali, hampir {t} menit",
            "Lama banget disajikan, sekitar {t} menit, makanan sudah tidak panas lagi"]
LATE_MID = ["Pesanan agak lama datangnya, sekitar {t} menit", "Sempat nunggu sekitar {t} menit, lumayan lama",
            "Pelayanan agak lambat di jam ramai"]
LATE_HIGH = ["Walaupun agak lama (sekitar {t} menit), rasanya sepadan", "Nunggunya agak lama tapi rasanya enak"]
FAST = ["Pesanan cepat sekali datangnya", "Cepat disajikan, tidak perlu nunggu lama", "Pelayanannya cepat dan ramah"]
OK_HIGH = ["Pelayanannya ramah", "Pelayannya sopan dan tanggap", "Pesanan datang tepat waktu"]
OK_MID = ["Pelayanan biasa saja", "Pelayanannya standar"]
OK_LOW = ["Pelayannya kurang tanggap", "Pesanan sempat kurang lengkap dan harus diantar ulang"]
WAIT_SEAT = ["Sempat antre meja sekitar {w} menit", "Harus nunggu meja dulu, lumayan lama"]
PRICE = ["Harganya agak mahal untuk porsinya", "Menurut saya harganya kurang sebanding"]
PLACE_POS = ["Tempatnya bersih dan nyaman", "Suasananya enak buat makan bareng keluarga"]
PLACE_NEG = ["Mejanya kurang bersih", "Tempatnya berisik dan penuh"]
DELIVERY_POS = ["Paket delivery rapi dan makanannya masih hangat"]
DELIVERY_NEG = ["Makanan sampai sudah dingin"]
TAKEAWAY_POS = ["Bungkusnya rapi dan tidak tumpah"]
CLOSING = ["Pasti balik lagi", "Cocok buat makan bareng keluarga", "Recommended buat yang mau coba masakan Minang"]


def _pick(rng, options):
    return options[int(rng.integers(len(options)))]


def _main_item(basket):
    mains = [n for n in basket if n in MAIN_NAMES]
    return max(mains, key=lambda n: (basket[n], PRICE_OF[n])) if mains else None


MAIN_NAMES = {m[0] for m in cfg.MENU if m[5] == "main"}
PRICE_OF = {m[0]: m[3] for m in cfg.MENU}


def _rating(rng, prep, wait, service, bias):
    score = 4.45 + bias
    if prep > cfg.LATE_LIMIT_MIN:
        score -= 0.9 + min(0.04 * (prep - cfg.LATE_LIMIT_MIN), 1.1)
        if service == "delivery":
            score -= 0.2
    elif prep <= 10:
        score += 0.15
    if wait >= 5:
        score -= 0.6
    return int(np.clip(round(score + rng.normal(0, 0.55)), 1, 5))


def _review(rng, rating, prep, wait, service, menu, per_person):
    late = prep > cfg.LATE_LIMIT_MIN
    t = int(round(prep))
    parts = []

    if rng.random() < 0.85 and menu:
        if menu in SIGNATURE and rating != 3:
            pos, neg = SIGNATURE[menu]
            parts.append(_pick(rng, pos if rating >= 4 else neg))
        elif rating >= 4:
            parts.append(_pick(rng, GENERIC_POS).format(m=menu))
        elif rating == 3:
            parts.append(_pick(rng, GENERIC_MID).format(m=menu))
        else:
            parts.append(_pick(rng, GENERIC_NEG).format(m=menu))

    if late:
        pool = LATE_LOW if rating <= 2 else LATE_MID if rating == 3 else LATE_HIGH
        parts.append(_pick(rng, pool).format(t=t))
    elif prep <= 10 and rating >= 4:
        parts.append(_pick(rng, FAST))
    elif rng.random() < 0.6:
        pool = OK_HIGH if rating >= 4 else OK_MID if rating == 3 else OK_LOW
        parts.append(_pick(rng, pool))

    if wait >= 5 and rng.random() < 0.7:
        parts.append(_pick(rng, WAIT_SEAT).format(w=int(round(wait))))
    if rating <= 3 and per_person > 60000 and rng.random() < 0.3:
        parts.append(_pick(rng, PRICE))
    if service == "dine-in" and rng.random() < 0.25:
        parts.append(_pick(rng, PLACE_POS if rating >= 4 else PLACE_NEG if rating <= 2 else PLACE_POS))
    if service == "delivery" and rng.random() < 0.4:
        parts.append(_pick(rng, DELIVERY_POS if rating >= 4 else DELIVERY_NEG))
    if service == "takeaway" and rating >= 4 and rng.random() < 0.3:
        parts.append(_pick(rng, TAKEAWAY_POS))
    if rating == 5 and rng.random() < 0.3:
        parts.append(_pick(rng, CLOSING))

    if not parts:
        parts.append("Biasa saja" if rating == 3 else "Lumayan" if rating == 4 else "Sudah enak")
    return ". ".join(parts) + "."


def simulate(rng, orders, context):
    ctx = context.set_index("order_id")
    rows = []
    for o in orders.itertuples(index=False):
        c = ctx.loc[o.order_id]
        bias = cfg.BRANCH_PROFILE[o.branch_id]["service_bias"]
        rating = _rating(rng, o.prep_time_min, c["_wait_seat_min"], o.service_type, bias)
        p = cfg.FEEDBACK_PROB[o.service_type] * (1.5 if rating <= 2 else 1.0)
        if rng.random() >= p:
            continue
        per_person = o.total_amount / max(1, c["_persons"])
        text = _review(rng, rating, o.prep_time_min, c["_wait_seat_min"], o.service_type,
                       _main_item(c["_basket"]), per_person)
        rows.append({"order_id": o.order_id, "rating": rating, "review_text": text})
    df = pd.DataFrame(rows)
    df.insert(0, "feedback_id", [f"FB-{i:05d}" for i in range(1, len(df) + 1)])
    return df
