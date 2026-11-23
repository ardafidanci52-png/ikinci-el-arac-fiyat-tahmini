"""IEEE makalesi icin tek sutun genisliginde (3,5 in ~ 8,9 cm) vektorel PDF sekiller.

Veriler ve tasarim final_rapor/scripts/make_figures.py ile aynidir; yalnizca
boyut, yazi tipi (Times benzeri STIX) ve punto IEEEtran'a uyarlanmistir.

Kullanim:
  python reproduce.py  ../../used_cars.csv state.pkl
  python additional.py state.pkl .
  python make_figures_ieee.py ../../used_cars.csv state.pkl results.json ../figures
"""
import sys, json, pickle
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

csv_path, state_path, results_path, out = sys.argv[1:5]

NAVY, BLUE, GRAY, GRID = "#1B2A47", "#3E6FA8", "#6B7280", "#E5E7EB"
plt.rcParams.update({
    "font.family": "STIXGeneral", "mathtext.fontset": "stix",
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.edgecolor": GRAY, "axes.linewidth": 0.5,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.4, "axes.axisbelow": True,
    "pdf.fonttype": 42, "savefig.bbox": "standard",  # sabit 3,5 in sayfa: tum sekillerde ayni punto
})
W = 3.5  # inch: IEEEtran conference sutun genisligi


def tr_int(x, _=None):
    return f"{x:,.0f}".replace(",", ".")


def usd_short(x, _=None):
    if x >= 1e6:
        return f"{x/1e6:g} mn".replace(".", ",")
    if x >= 1e3:
        return f"{x/1e3:g} bin".replace(".", ",")
    return f"{x:g}"


def log_axis(ax, which="y", subs=(1.0,)):
    axis = ax.yaxis if which == "y" else ax.xaxis
    axis.set_major_locator(LogLocator(base=10, subs=subs))
    axis.set_major_formatter(FuncFormatter(usd_short))
    axis.set_minor_formatter(NullFormatter())


# --- ham veri (notebook hucre 9 ile ayni temizlik) ---
veri = pd.read_csv(csv_path)
veri["price"] = pd.to_numeric(veri["price"].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")

# Sekil 1 - fiyat dagilimi
fig, ax = plt.subplots(figsize=(W, 1.75))
bins = np.logspace(np.log10(veri.price.min()), np.log10(veri.price.max()), 55)
ax.hist(veri.price, bins=bins, color=NAVY, edgecolor="white", linewidth=0.25)
ax.set_xscale("log"); log_axis(ax, "x", (1.0, 3.0))
med = veri.price.median()
ax.axvline(med, color=BLUE, lw=0.9, ls="--")
ax.text(med * 1.35, ax.get_ylim()[1] * 0.93, f"Medyan: {tr_int(med)} USD", color=BLUE, fontsize=7, va="top")
for p in veri.price[veri.price > 1e6]:
    ax.annotate("", xy=(p, 2), xytext=(p, 45), arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=0.6))
ax.text(1.6e6, 52, "> 1 mn USD\n3 kayıt", color=GRAY, fontsize=6.5, ha="center", va="bottom")
ax.set_xlabel("Fiyat (USD, logaritmik ölçek)"); ax.set_ylabel("İlan sayısı")
ax.grid(axis="x", visible=False)
fig.tight_layout(pad=0.25)
fig.savefig(f"{out}/fiyat_dagilimi.pdf"); plt.close(fig)

# --- ek analiz sekilleri (yeniden kurulan modeller) ---
st = pickle.load(open(state_path, "rb"))
res = json.load(open(results_path))
y_test = st["y_test"].values
tahmin = st["tahminler"]
big = y_test > 1e6
renk = {"Linear Regression": NAVY, "Random Forest": BLUE}
ad_tr = {"Linear Regression": "(a) Doğrusal Regresyon", "Random Forest": "(b) Rastgele Orman"}

# Sekil 2 - gercek vs tahmin (iki panel yan yana)
fig, axes = plt.subplots(1, 2, figsize=(W, 1.95), sharex=True, sharey=True)
lo, hi = 1.5e3, 4e6
for ax, (ad, t) in zip(axes, tahmin.items()):
    ax.plot([lo, hi], [lo, hi], color=GRAY, lw=0.6, ls="--", zorder=1)
    ax.scatter(y_test[~big], t[~big], s=3, alpha=0.45, color=renk[ad], linewidths=0, zorder=2)
    ax.scatter(y_test[big], t[big], s=14, facecolors="none", edgecolors=renk[ad], linewidths=0.8, zorder=3)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    log_axis(ax, "x"); log_axis(ax, "y")
    ax.set_aspect("equal")
    ax.set_title(ad_tr[ad], loc="left", fontsize=7.5)
    ax.set_xlabel("Gerçek fiyat (USD)")
axes[0].set_ylabel("Tahmin (USD)")
fig.tight_layout(pad=0.25, w_pad=0.6)
fig.savefig(f"{out}/gercek_tahmin.pdf"); plt.close(fig)

# Sekil 3 - permutasyon onemi (RF, log olcekte MAE artisi)
pm = pd.DataFrame(res["perm"]["neg_log_mae"]).iloc[::-1]
fig, ax = plt.subplots(figsize=(W, 1.85))
ax.barh(pm.feature, pm["mean"], xerr=pm["std"], color=NAVY, height=0.6,
        error_kw=dict(ecolor=GRAY, lw=0.6, capsize=1.5))
for i, (m, s) in enumerate(zip(pm["mean"], pm["std"])):
    ax.text(max(m, 0) + s + 0.005, i, f"{max(m, 0):.3f}".replace(".", ","), va="center", fontsize=6.5)
ax.set_yticks(range(len(pm)), pm.feature, family="DejaVu Sans Mono", fontsize=6.5)
ax.set_xlabel("Log ölçekte MAE artışı (10 tekrar, ort. ± std)")
ax.set_xlim(0, 0.34); ax.grid(axis="y", visible=False)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ",")))
fig.subplots_adjust(left=0.25, right=0.98, bottom=0.22, top=0.97)  # es-aralikli etiketler tight_layout ile kirpiliyordu
fig.savefig(f"{out}/permutasyon_onemi.pdf"); plt.close(fig)
print("ok")
