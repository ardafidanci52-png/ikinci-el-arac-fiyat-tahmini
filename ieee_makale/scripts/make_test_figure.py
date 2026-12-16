"""Makaledeki PyTest terminal çıktısı şeklini üretir.

Girdi: pytest_cikti.txt (``pytest -v`` senaryo testleri ve ``pytest -q`` tüm paket,
yerel çalıştırmanın değiştirilmemiş çıktısı). Yalnızca uzun dosya yolları kısaltılır.
Çıktı: ieee_makale/figures/pytest_cikti.pdf
"""
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

KOK = Path(__file__).resolve().parent
satirlar = (KOK / "pytest_cikti.txt").read_text(encoding="utf-8").rstrip().splitlines()
satirlar = [re.sub(r"[A-Z]:\\\S*\\Proje", r"...\\Proje", s) for s in satirlar]
satirlar = [s.replace("\\.venv\\Scripts\\python.exe", "\\.venv\\...\\python.exe") for s in satirlar]

YAZI, SATIR = 3.9, 0.071
gen, yuk = 3.5, 0.12 + SATIR * len(satirlar)
fig = plt.figure(figsize=(gen, yuk))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, gen)
ax.set_ylim(0, yuk)
ax.axis("off")
ax.add_patch(plt.Rectangle((0, 0), gen, yuk, fc="#1e1e1e"))
for i, s in enumerate(satirlar):
    renk = "#d4d4d4"
    if s.startswith("$"):
        renk = "#9cdcfe"
    elif "PASSED" in s or re.search(r"\d+ passed", s):
        renk = "#6a9955" if "PASSED" not in s else "#d4d4d4"
    y = yuk - 0.08 - i * SATIR
    if "PASSED" in s:
        on, _, son = s.partition("PASSED")
        ax.text(0.05, y, on, fontsize=YAZI, family="DejaVu Sans Mono", color=renk, va="center")
        karakter = 0.602 * YAZI / 72  # DejaVu Sans Mono karakter genişliği (inç)
        ax.text(0.05 + len(on) * karakter, y, "PASSED" + son, fontsize=YAZI, family="DejaVu Sans Mono",
                color="#4ec94e", va="center")
    else:
        ax.text(0.05, y, s, fontsize=YAZI, family="DejaVu Sans Mono", color=renk, va="center",
                weight="bold" if re.search(r"\d+ passed", s) else "normal")
fig.savefig(KOK.parent / "figures" / "pytest_cikti.pdf")
print("pytest_cikti.pdf üretildi,", len(satirlar), "satır")
