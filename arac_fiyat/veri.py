"""Veri yükleme ve temizleme (Proje_Tam_Surum_A_F.ipynb, hücre 5 ve 9).

Colab'daki ``files.upload()`` yerine CSV bir dosya yolundan okunur;
temizleme adımları notebook ile birebir aynıdır.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

BEKLENEN_SUTUNLAR = [
    "brand", "model", "model_year", "milage", "fuel_type", "engine",
    "transmission", "ext_col", "int_col", "accident", "clean_title", "price",
]

# Notebook hücre 9: yaygın boş gösterimler ("–" = en dash)
BOS_DEGERLER = ["", "–", "-", "N/A", "na", "None"]

# Varsayılan: proje kökündeki used_cars.csv. Veri seti başka bir yerdeyse
# ARAC_FIYAT_CSV ortam değişkeniyle yolu verilebilir (ör. CI'da indirilen dosya).
VARSAYILAN_CSV = Path(
    os.environ.get("ARAC_FIYAT_CSV")
    or Path(__file__).resolve().parent.parent / "used_cars.csv"
)


def veri_yukle(csv_yolu: str | Path = VARSAYILAN_CSV) -> pd.DataFrame:
    """CSV dosyasını okur ve beklenen sütunların varlığını doğrular."""
    csv_yolu = Path(csv_yolu)
    if not csv_yolu.exists():
        raise FileNotFoundError(f"Veri seti bulunamadı: {csv_yolu}")
    veri = pd.read_csv(csv_yolu)
    eksik = [s for s in BEKLENEN_SUTUNLAR if s not in veri.columns]
    if eksik:
        raise ValueError(f"Veri setinde eksik sütunlar var: {eksik}")
    return veri


def veri_temizle(veri: pd.DataFrame) -> pd.DataFrame:
    """Notebook hücre 9'daki temizleme adımları.

    - ``price``: "$" ve "," kaldırılıp sayıya çevrilir.
    - ``milage``: rakam ve nokta dışındaki karakterler kaldırılıp sayıya çevrilir.
    - Metin sütunlarındaki boş gösterimler NaN yapılır.
    - Fiyatı olmayan satırlar çıkarılır.

    Girdi DataFrame değiştirilmez.
    """
    veri_temiz = veri.copy()

    veri_temiz["price"] = pd.to_numeric(
        veri_temiz["price"].astype(str).str.replace(r"[$,]", "", regex=True),
        errors="coerce",
    )

    veri_temiz["milage"] = pd.to_numeric(
        veri_temiz["milage"].astype(str).str.replace(r"[^0-9.]", "", regex=True),
        errors="coerce",
    )

    for sutun in veri_temiz.select_dtypes(include=["object", "string"]).columns:
        veri_temiz[sutun] = veri_temiz[sutun].replace(BOS_DEGERLER, np.nan)

    veri_temiz = veri_temiz.dropna(subset=["price"]).copy()
    return veri_temiz
