"""Simulasi pesanan: jadwal kedatangan, isi pesanan, penggunaan meja, dan waktu persiapan."""
from collections import Counter
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from . import config as cfg

MEAL_INCLUDED = {"Paket Hemat Ayam Pop", "Paket Rendang Komplit"}
STATION_OF = {m[0]: m[2] for m in cfg.MENU}
PRICE_OF = {m[0]: m[3] for m in cfg.MENU}
KITCHEN_STATIONS_SKIP = {"Bar", "Cold Station"}


def _pools(bias):
    pools = {}
    for role in ("main", "side", "veg", "drink", "dessert"):
        items = [m for m in cfg.MENU if m[5] == role]
        w = np.array([m[4] * bias.get(m[0], 1.0) for m in items])
        pools[role] = ([m[0] for m in items], w / w.sum())
    return pools


POOLS = {b: _pools(p["menu_bias"]) for b, p in cfg.BRANCH_PROFILE.items()}


def _hour_weights(profile, weekend):
    w = np.array(cfg.HOUR_SHAPES[profile["hour_shape"]], dtype=float)
    return 0.8 * w + 0.2 * w.mean() if weekend else w


def _expected_orders(profile, day, day_index):
    wd = day.weekday()
    if wd < 5:
        mult = cfg.DOW_MULT[wd]
    else:
        mult = profile["weekend_mult"] * (1.0 if wd == 5 else 0.95)
    trend = 1 + cfg.DAILY_TREND * day_index
    payday = cfg.PAYDAY_MULT if cfg.PAYDAY_RANGE[0] <= day <= cfg.PAYDAY_RANGE[1] else 1.0
    return profile["base_orders"] * mult * trend * payday * cfg.ORDER_SCALE


def _pick_service(rng, profile, hour, weekend, rainy):
    mix = dict(profile["service_mix"])
    if not weekend and 11 <= hour <= 13:
        mix["takeaway"] *= 1.25
        mix["delivery"] *= 1.25
    if 18 <= hour <= 20:
        mix["dine-in"] *= 1.10
    names = list(mix)
    p = np.array([mix[n] for n in names])
    service = names[rng.choice(len(names), p=p / p.sum())]
    if rainy and service == "dine-in" and rng.random() < 0.18:
        service = "delivery"
    elif rainy and service == "takeaway" and rng.random() < 0.30:
        service = "delivery"
    return service


def make_arrivals(rng, branch_id, day, day_index):
    profile = cfg.BRANCH_PROFILE[branch_id]
    weekend = day.weekday() >= 5
    rainy = day in cfg.RAIN_DAYS
    lam = _expected_orders(profile, day, day_index) * rng.lognormal(0, 0.08)
    w = _hour_weights(profile, weekend)
    counts = rng.poisson(lam * w / w.sum())
    arrivals = []
    for hour, n in zip(range(cfg.OPEN_HOUR, cfg.CLOSE_HOUR), counts):
        for _ in range(n):
            minute = int(rng.integers(0, 30 if hour == cfg.CLOSE_HOUR - 1 else 60))
            ts = datetime(day.year, day.month, day.day, hour, minute, int(rng.integers(0, 60)))
            service = _pick_service(rng, profile, hour, weekend, rainy)
            if service == "dine-in":
                party = int(rng.choice(8, p=profile["party_probs"])) + 1
                if weekend and branch_id == "BR-02" and rng.random() < 0.25:
                    party = min(8, party + 1)
            else:
                party = int(rng.choice(5, p=[0.38, 0.30, 0.16, 0.10, 0.06])) + 1
            arrivals.append({"ts": ts, "service": service, "persons": party})
    return sorted(arrivals, key=lambda a: a["ts"])


def make_basket(rng, branch_id, service, persons):
    pools = POOLS[branch_id]
    drink_p = {"dine-in": 0.80, "takeaway": 0.40, "delivery": 0.50}[service]
    dessert_p = {"dine-in": 0.18, "takeaway": 0.06, "delivery": 0.10}[service]
    basket = Counter()
    for _ in range(persons):
        names, p = pools["main"]
        main = names[rng.choice(len(names), p=p)]
        basket[main] += 1
        if main in MEAL_INCLUDED:
            continue
        nasi_p = 0.40 if main == "Soto Padang" else 0.90
        if rng.random() < nasi_p:
            basket["Nasi Putih"] += 1
        if rng.random() < drink_p:
            names, p = pools["drink"]
            basket[names[rng.choice(len(names), p=p)]] += 1
    for role, prob in (("side", 0.30), ("veg", 0.35), ("dessert", dessert_p)):
        names, p = pools[role]
        for _ in range(rng.binomial(persons, prob)):
            basket[names[rng.choice(len(names), p=p)]] += 1
    return basket


class TableBook:
    """Catatan kapan tiap meja kosong, supaya tidak ada dua pesanan di meja yang sama pada waktu bersamaan."""

    def __init__(self, tables):
        self.tables = sorted(tables, key=lambda t: t[1])        # (table_id, capacity) urut kapasitas
        self.free_at = {tid: datetime.min for tid, _ in tables}

    def seat(self, ts, party, max_wait_min=15):
        fits = [(tid, cap) for tid, cap in self.tables if cap >= party]
        for tid, _cap in fits:
            if self.free_at[tid] <= ts:
                return tid, ts
        tid = min(fits, key=lambda t: self.free_at[t[0]])[0]
        wait = (self.free_at[tid] - ts).total_seconds() / 60
        if wait <= max_wait_min:
            return tid, self.free_at[tid]
        return None

    def occupy(self, table_id, until):
        self.free_at[table_id] = until


def prep_time(rng, basket, profile, load_ratio):
    stations = Counter()
    for name, qty in basket.items():
        stations[STATION_OF[name]] += qty
    samples = []
    for st in stations:
        mean, sd = cfg.STATION_PREP[st]
        samples.append(rng.gamma((mean / sd) ** 2, sd ** 2 / mean))
    kitchen_portions = sum(q for st, q in stations.items() if st not in KITCHEN_STATIONS_SKIP)
    base = max(samples)
    multi_station = 0.3 * (len(stations) - 1)
    size_effect = 0.25 * max(0, kitchen_portions - 4)
    congestion = 14 * max(0.0, min(load_ratio, 2.2) - 0.6) ** 1.2 * rng.uniform(0.6, 1.4)
    total = base + multi_station + size_effect + congestion + profile["prep_extra"] + rng.normal(0, 0.8)
    return max(2.0, round(total, 1)), kitchen_portions


def dine_duration(rng, party, prep_min, ts, branch_id):
    eat = rng.normal(26 + 4.5 * np.sqrt(party), 7)
    factor = 1.0
    if ts.weekday() >= 5:
        factor = 1.15 if branch_id == "BR-02" else 1.08
    elif 11 <= ts.hour <= 13:
        factor = 0.85
    minutes = (prep_min + eat + 4) * factor
    latest = (datetime(ts.year, ts.month, ts.day, 23, 0) - ts).total_seconds() / 60
    return int(min(max(25, round(minutes)), 150, latest))


def simulate(rng, tables_df):
    days = [cfg.START_DATE + timedelta(days=i) for i in range(cfg.N_DAYS)]
    tables_by_branch = {b: list(zip(g.table_id, g.capacity)) for b, g in tables_df.groupby("branch_id")}
    records, lost = [], Counter()

    for idx, day in enumerate(days):
        for branch in cfg.BRANCHES:
            bid = branch["branch_id"]
            profile = cfg.BRANCH_PROFILE[bid]
            book = TableBook(tables_by_branch[bid])
            recent = []
            for arr in make_arrivals(rng, bid, day, idx):
                ts, service, persons = arr["ts"], arr["service"], arr["persons"]
                table_id, wait_min = None, 0.0
                if service == "dine-in":
                    seat = book.seat(ts, persons)
                    if seat is None:
                        lost[(bid, day)] += 1
                        continue
                    table_id, seated = seat
                    wait_min = (seated - ts).total_seconds() / 60
                    ts = seated
                basket = make_basket(rng, bid, service, persons)
                own = sum(q for n, q in basket.items() if STATION_OF[n] not in KITCHEN_STATIONS_SKIP)
                window = [p for t, p in recent if 0 <= (ts - t).total_seconds() <= 900]
                load_ratio = (sum(window) + own) / profile["kitchen_capacity"]
                prep, portions = prep_time(rng, basket, profile, load_ratio)
                recent = [(t, p) for t, p in recent if (ts - t).total_seconds() <= 900] + [(ts, portions)]
                duration = None
                if service == "dine-in":
                    duration = dine_duration(rng, persons, prep, ts, bid)
                    book.occupy(table_id, ts + timedelta(minutes=duration))
                mix = cfg.PAYMENT_MIX[service]
                pay = rng.choice(list(mix), p=np.array(list(mix.values())) / sum(mix.values()))
                records.append({
                    "branch_id": bid, "table_id": table_id, "order_datetime": ts,
                    "service_type": service, "payment_method": str(pay),
                    "prep_time_min": prep, "dine_duration_min": duration,
                    "_wait_seat_min": wait_min, "_persons": persons, "_basket": basket,
                })
    return records, lost


def build_order_tables(records, menu_cost):
    df = pd.DataFrame(records).sort_values(["order_datetime", "branch_id"], kind="stable").reset_index(drop=True)
    df.insert(0, "order_id", [f"ORD-{i:05d}" for i in range(1, len(df) + 1)])
    menu_ids = dict(zip(menu_cost.menu_name, menu_cost.menu_id))
    prices = dict(zip(menu_cost.menu_name, menu_cost.selling_price))
    item_rows, totals = [], []
    n = 0
    for order_id, basket in zip(df.order_id, df["_basket"]):
        total = 0
        for name, qty in basket.items():
            n += 1
            item_rows.append({"order_item_id": f"OI-{n:06d}", "order_id": order_id,
                              "menu_id": menu_ids[name], "qty": int(qty), "unit_price": int(prices[name])})
            total += qty * prices[name]
        totals.append(int(total))
    df["total_amount"] = totals
    cols = ["order_id", "branch_id", "table_id", "order_datetime", "service_type", "payment_method",
            "total_amount", "prep_time_min", "dine_duration_min"]
    orders = df[cols].copy()
    context = df[["order_id", "_wait_seat_min", "_persons", "_basket"]].copy()
    return orders, pd.DataFrame(item_rows), context
