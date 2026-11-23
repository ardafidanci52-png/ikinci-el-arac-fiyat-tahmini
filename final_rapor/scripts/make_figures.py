"""Rapor sekillerini uretir (vektorel PDF).

Kullanim (sirasiyla):
  python reproduce.py  ../../used_cars.csv state.pkl
  python additional.py state.pkl .
  python make_figures.py ../../used_cars.csv state.pkl results.json ../figures

Sekil 3.1-3.3 yalnizca ham CSV'den uretilir. Sekil 5.x, reproduce.py ile
yeniden kurulan modellerden uretilir (ek analiz).
"""
import sys, json, pickle
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

csv_path, state_path, results_path, out = sys.argv[1:5]

NAVY, BLUE, LIGHT, GRAY, GRID = "#1B2A47", "#3E6FA8", "#A9C1DE", "#6B7280", "#E5E7EB"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5, "axes.titlesize": 9,
    "axes.labelsize": 8.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "legend.fontsize": 7.5, "axes.edgecolor": GRAY, "axes.linewidth": 0.6,
    "axes.labelcolor": "#1F2937", "xtick.color": "#374151", "ytick.color": "#374151",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.5, "axes.axisbelow": True,
    "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
})
W = 6.3  # inch, ~16 cm metin genisligi


def tr_int(x, _=None):
    """Turkce binlik ayraci: 1.950.995"""
    return f"{x:,.0f}".replace(",", ".")


def usd_short(x, _=None):
    if x >= 1e6:
        return f"{x/1e6:g} mn".replace(".", ",")
    if x >= 1e3:
        return f"{x/1e3:g} bin".replace(".", ",")
    return f"{x:g}"


def log_axis(ax, which="y", subs=(1.0, 3.0)):
    axis = ax.yaxis if which == "y" else ax.xaxis
    axis.set_major_locator(LogLocator(base=10, subs=subs))
    axis.set_major_formatter(FuncFormatter(usd_short))
    axis.set_minor_formatter(NullFormatter())


# ---------- ham veri (notebook hucre 9 ile ayni temizlik) ----------
ham = pd.read_csv(csv_path)
veri = ham.copy()
veri["price"] = pd.to_numeric(veri["price"].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")
veri["milage"] = pd.to_numeric(veri["milage"].astype(str).str.replace(r"[^0-9.]", "", regex=True), errors="coerce")
bos = ["", "–", "-", "N/A", "na", "None"]
obj_cols = [c for c in veri.columns if veri[c].dtype == object or str(veri[c].dtype) in ("str", "string")]
for c in obj_cols:
    veri[c] = veri[c].replace(bos, np.nan)

# Sekil 3.1 - fiyat dagilimi (log)
fig, ax = plt.subplots(figsize=(W, 2.5))
bins = np.logspace(np.log10(veri.price.min()), np.log10(veri.price.max()), 60)
ax.hist(veri.price, bins=bins, color=NAVY, edgecolor="white", linewidth=0.3)
ax.set_xscale("log"); log_axis(ax, "x")
med = veri.price.median()
ax.axvline(med, color=BLUE, lw=1.1, ls="--")
ax.text(med * 1.18, ax.get_ylim()[1] * 0.97, f"Medyan: {tr_int(med)} USD", color=BLUE, fontsize=7.5, va="top")
for p in veri.price[veri.price > 1e6]:
    ax.annotate("", xy=(p, 2), xytext=(p, 40), arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=0.7))
ax.text(1.55e6, 48, "1 mn USD üzeri\n3 kayıt", color=GRAY, fontsize=7, ha="center", va="bottom")
ax.set_xlabel("Fiyat (USD, logaritmik ölçek)"); ax.set_ylabel("İlan sayısı")
ax.grid(axis="x", visible=False)
fig.savefig(f"{out}/fiyat_dagilimi.pdf"); plt.close(fig)

# Sekil 3.2 - model yili ve kilometre ile fiyat
fig, axes = plt.subplots(1, 2, figsize=(W, 2.6), sharey=True)
kw = dict(s=5, alpha=0.35, color=NAVY, linewidths=0)
axes[0].scatter(veri.model_year, veri.price, **kw)
axes[0].set_xlabel("Model yılı"); axes[0].set_ylabel("Fiyat (USD, log)")
axes[1].scatter(veri.milage, veri.price, **kw)
axes[1].set_xlabel("Kilometre (mil)")
axes[1].xaxis.set_major_formatter(FuncFormatter(tr_int))
for ax in axes:
    ax.set_yscale("log"); log_axis(ax, "y")
fig.tight_layout(w_pad=1.5)
fig.savefig(f"{out}/yil_km_fiyat.pdf"); plt.close(fig)

# Sekil 3.3 - eksik degerler (ham NaN + temizlikte eksik sayilan gosterimler)
cols = ["fuel_type", "engine", "transmission", "ext_col", "int_col", "accident", "clean_title"]
raw_nan = ham[cols].isna().sum()
after = veri[cols].isna().sum()
conv = after - raw_nan
order = after.sort_values().index
fig, ax = plt.subplots(figsize=(W, 2.3))
y = np.arange(len(order))
ax.barh(y, raw_nan[order], color=NAVY, height=0.6, label="CSV'de boş hücre")
ax.barh(y, conv[order], left=raw_nan[order], color=LIGHT, height=0.6,
        label="Temizlikte eksik sayılan gösterim (ör. “–”)")
for i, c in enumerate(order):
    ax.text(after[c] + 8, i, f"{after[c]}  (%{after[c]/len(veri)*100:.1f})".replace(".", ","),
            va="center", fontsize=7.2, color="#1F2937")
ax.set_yticks(y, [f"{c}" for c in order], family="DejaVu Sans Mono", fontsize=7.5)
ax.set_xlabel("Eksik değer sayısı (n = 4.009)"); ax.set_xlim(0, 720)
ax.grid(axis="y", visible=False)
ax.legend(loc="lower right", frameon=False)
fig.savefig(f"{out}/eksik_degerler.pdf"); plt.close(fig)

# ---------- ek analiz sekilleri ----------
st = pickle.load(open(state_path, "rb"))
res = json.load(open(results_path))
y_test = st["y_test"].values
tahmin = st["tahminler"]
big = y_test > 1e6
renk = {"Linear Regression": NAVY, "Random Forest": BLUE}
ad_tr = {"Linear Regression": "Doğrusal Regresyon (LR)", "Random Forest": "Rastgele Orman (RF)"}

# Sekil 5.1 - gercek vs tahmin
fig, axes = plt.subplots(1, 2, figsize=(W, 3.05), sharex=True, sharey=True)
lo, hi = 1.5e3, 4e6
for ax, (ad, t) in zip(axes, tahmin.items()):
    ax.plot([lo, hi], [lo, hi], color=GRAY, lw=0.8, ls="--", zorder=1)
    ax.scatter(y_test[~big], t[~big], s=7, alpha=0.45, color=renk[ad], linewidths=0, zorder=2)
    ax.scatter(y_test[big], t[big], s=26, facecolors="none", edgecolors=renk[ad], linewidths=1.0, zorder=3)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    log_axis(ax, "x", (1.0,)); log_axis(ax, "y", (1.0,))
    ax.set_title(ad_tr[ad], color="#1F2937", loc="left")
    ax.set_xlabel("Gerçek fiyat (USD)")
    ax.set_aspect("equal")
axes[0].set_ylabel("Tahmin edilen fiyat (USD)")
axes[1].annotate("1 mn USD üzeri\n3 test kaydı", xy=(1.75e6, 1.0e5), xytext=(1.2e5, 3.5e3),
                 fontsize=7, color=GRAY, arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=0.6))
fig.tight_layout(w_pad=1.2)
fig.savefig(f"{out}/gercek_tahmin.pdf"); plt.close(fig)

# Sekil 5.2 - artik dagilimi (log olcek)
fig, axes = plt.subplots(1, 2, figsize=(W, 2.4), sharex=True, sharey=True)
b = np.linspace(-2.5, 2.5, 51)
for ax, (ad, t) in zip(axes, tahmin.items()):
    r = np.log1p(t) - np.log1p(y_test)
    ax.hist(np.clip(r, -2.5, 2.5), bins=b, color=renk[ad], edgecolor="white", linewidth=0.3)
    ax.axvline(0, color=GRAY, lw=0.8, ls="--")
    rr = res["residuals"][ad]
    ax.text(0.03, 0.95, f"ort. = {rr['log_mean']:.3f}\nstd = {rr['log_std']:.3f}".replace(".", ","),
            transform=ax.transAxes, va="top", fontsize=7.2, color="#1F2937")
    ax.set_title(ad_tr[ad], color="#1F2937", loc="left")
    ax.set_xlabel("log(1+tahmin) − log(1+gerçek)")
    ax.grid(axis="x", visible=False)
axes[0].set_ylabel("Test kaydı sayısı")
fig.tight_layout(w_pad=1.2)
fig.savefig(f"{out}/artik_dagilimi.pdf"); plt.close(fig)

# Sekil 5.3 - permutasyon onemi (RF, log-MAE)
pm = pd.DataFrame(res["perm"]["neg_log_mae"]).iloc[::-1]
fig, ax = plt.subplots(figsize=(W, 2.5))
ax.barh(pm.feature, pm["mean"], xerr=pm["std"], color=NAVY, height=0.6,
        error_kw=dict(ecolor=GRAY, lw=0.7, capsize=2))
for i, (m, s) in enumerate(zip(pm["mean"], pm["std"])):
    ax.text(max(m, 0) + s + 0.004, i, f"{m:.3f}".replace(".", ",").replace("-0,000", "0,000"),
            va="center", fontsize=7.2)
ax.set_yticks(range(len(pm)), pm.feature, family="DejaVu Sans Mono", fontsize=7.5)
ax.set_xlabel("log ölçeğinde MAE artışı (10 tekrar ortalaması ± std)")
ax.set_xlim(0, 0.33); ax.grid(axis="y", visible=False)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ",")))
fig.savefig(f"{out}/permutasyon_onemi.pdf"); plt.close(fig)

# tablo icin ek sayilar
print("raw_nan", raw_nan.to_dict()); print("converted", conv.to_dict())
print("over 500k:", int((veri.price > 5e5).sum()), " >1M:", int((veri.price > 1e6).sum()))
print("brands", veri.brand.nunique(), "models", veri.model.nunique())
print(veri[["model_year", "milage", "price"]].describe().round(2).to_string())
print("fuel counts", veri.fuel_type.value_counts(dropna=False).to_dict())
print("accident", veri.accident.value_counts(dropna=False).to_dict())
print("top brands", veri.brand.value_counts().head(5).to_dict())
