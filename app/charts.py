"""Grafik server-side dan tren Plotly yang dapat dijelajahi secara lokal."""
from base64 import b64encode
from io import BytesIO
from threading import Lock

import matplotlib.dates as mdates
import seaborn as sns
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter
import plotly.graph_objects as go

GREEN, GOLD = "#216747", "#b68a32"
RENDER_LOCK = Lock()


def number(value, digits=0):
    if value is None:
        return "—"
    return f"{value:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def rupiah(value):
    return "—" if value is None else "Rp" + number(value)


def percent(value):
    return "—" if value is None else number(value * 100, 2) + "%"


def daily_plot(daily):
    fig = go.Figure(go.Scatter(x=daily.index, y=(daily / 1e6).tolist(), mode="lines+markers",
                               line_color=GREEN, marker_size=4,
                               customdata=[rupiah(v) for v in daily],
                               hovertemplate="%{x|%d/%m/%Y}<br>%{customdata}<extra></extra>"))
    fig.update_layout(height=320, margin=dict(l=63, r=12, b=54, t=20), separators=",.",
                      font_color="#20382d", paper_bgcolor="white", plot_bgcolor="#f3f6f2",
                      xaxis=dict(title="Tanggal", tickformat="%d/%m", nticks=6),
                      yaxis=dict(title="Pendapatan (Rp juta)", rangemode="tozero",
                                 tickformat=",.2~f"))
    return fig


def charts(page, result, terms):
    if not result["count"]:
        return []
    with RENDER_LOCK:
        return render(page, result, terms)


def render(page, result, terms):
    output = []

    def make(title, ylabel=None, xlabel=None, money=False):
        fig = Figure(figsize=(5.5, 2.9), layout="constrained", dpi=125)
        ax = fig.subplots()
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e4ebe4", zorder=0)
        ax.set_axisbelow(True)
        if ylabel:
            ax.set_ylabel(ylabel)
        if xlabel:
            ax.set_xlabel(xlabel)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda n, _: number(n)))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda n, _: number(n / 1e6 if money else n)))
        output.append((title, fig))
        return ax

    if page == "ringkasan":
        branches = result["branch_sales"].sort_values("revenue", ascending=False)
        ax = make("Pendapatan per cabang")
        ax.figure.set_size_inches(5.5, 2.1)
        ax.set_axis_off()
        maximum = max(branches.revenue.max(), 1)
        ax.set(xlim=(0, maximum), ylim=(-.38, len(branches) - .18))
        for i, branch in enumerate(reversed(list(branches.itertuples(index=False)))):
            ax.barh(i - .1, maximum, height=.14, color="#e6eee5")
            ax.barh(i - .1, branch.revenue, height=.14, color=GREEN)
            ax.text(0, i + .14, branch.city, fontsize=10, color="#20382d", va="center")
            ax.text(maximum, i + .14, rupiah(branch.revenue), ha="right", va="center",
                    fontsize=10, weight="bold", color="#20382d")
    elif page == "penjualan":
        categories = result["category_sales"].sort_values()
        ax = make("Pendapatan per kategori", "Kategori menu", "Pendapatan (Rp juta)")
        ax.barh(range(len(categories)), categories.values, color=GREEN)
        ax.set_yticks(range(len(categories)), categories.index)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda n, _: number(n / 1e6)))
    elif page == "operasional":
        orders = result["orders"]
        ax = make("Sebaran waktu persiapan", "Jumlah pesanan", "Waktu persiapan (menit)")
        sns.histplot(data=orders, x="prep_time_min", binwidth=4, color=GREEN, ax=ax)
        ax.axvline(20, color=GOLD, linestyle="--", label="Ambang 20 menit")
        ax.legend(frameon=False)
        ax = make("Waktu persiapan menurut layanan", "Waktu persiapan (menit)", "Jenis layanan")
        services = {"dine-in": "Makan di tempat", "takeaway": "Bungkus", "delivery": "Antar"}
        order = [kind for kind in services if orders.service_type.eq(kind).any()]
        sns.boxplot(data=orders, x="service_type", y="prep_time_min", order=order, color="#85ae8d", ax=ax)
        ax.set_xticks(range(len(order)), [services[kind] for kind in order])
    elif page == "keuangan":
        sales = result["sales"]
        ax = make("Biaya bahan dan pendapatan per menu", "Pendapatan (Rp juta)", "Biaya bahan (Rp juta)", money=True)
        ax.scatter(sales.cogs, sales.revenue, color=GREEN, alpha=.82)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda n, _: number(n / 1e6)))
    elif page == "ulasan" and len(result["reviews"]):
        reviews = result["reviews"]
        ratings = reviews.rating.value_counts().reindex(range(1, 6), fill_value=0)
        ax = make("Penilaian pelanggan", "Jumlah ulasan", "Rating (bintang)")
        ax.bar(ratings.index, ratings, color=GREEN)
        ax.set_xticks(ratings.index)
        if len(terms):
            ax = make("Frekuensi kata dalam ulasan", "Kata", "Jumlah ulasan")
            words = terms.head(8).iloc[::-1]
            ax.barh(range(len(words)), words.ulasan, color=GREEN)
            ax.set_yticks(range(len(words)), words.kata)

    images = []
    for title, figure in output:
        with BytesIO() as buffer:
            figure.savefig(buffer, format="png")
            images.append((title, b64encode(buffer.getvalue()).decode("ascii")))
    return images
