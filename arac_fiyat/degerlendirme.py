"""Tahmin ve metrik hesaplama (notebook hücre 17)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def tahmin_et(model, X: pd.DataFrame) -> np.ndarray:
    """Model tahminini üretir; notebook'taki gibi negatif fiyatlar 0'a kırpılır."""
    return np.maximum(model.predict(X), 0)


def metrikleri_hesapla(y_gercek, y_tahmin) -> dict[str, float]:
    """MAE, RMSE ve R² değerlerini döndürür."""
    return {
        "MAE (USD)": float(mean_absolute_error(y_gercek, y_tahmin)),
        "RMSE (USD)": float(np.sqrt(mean_squared_error(y_gercek, y_tahmin))),
        "R2": float(r2_score(y_gercek, y_tahmin)),
    }


def modelleri_degerlendir(modeller: dict, X_test: pd.DataFrame, y_test: pd.Series):
    """Notebook'taki ``sonuc_tablosu`` ve ``tahminler`` çıktısını üretir."""
    sonuclar, tahminler = [], {}
    for ad, model in modeller.items():
        tahmin = tahmin_et(model, X_test)
        tahminler[ad] = tahmin
        sonuclar.append({"Model": ad, **metrikleri_hesapla(y_test, tahmin)})
    sonuc_tablosu = pd.DataFrame(sonuclar).sort_values("MAE (USD)")
    return sonuc_tablosu, tahminler
