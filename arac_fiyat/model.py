"""Özellik seçimi, ön işleme ve modeller (notebook hücre 13 ve 15).

Tüm ön işleme Pipeline içinde tutulur; imputer, scaler ve one-hot encoder
yalnızca ``fit`` sırasında verilen eğitim verisinden öğrenir (veri sızıntısı yok).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

OZELLIKLER = [
    "brand", "model", "model_year", "milage",
    "fuel_type", "transmission", "accident", "clean_title",
]
HEDEF = "price"
SAYISAL = ["model_year", "milage"]
KATEGORIK = [s for s in OZELLIKLER if s not in SAYISAL]

TEST_ORANI = 0.20
RASTGELE_DURUM = 42


def ozellik_hedef_ayir(veri_temiz: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Modelde kullanılan özellikleri (X) ve hedef değişkeni (y) döndürür."""
    X = veri_temiz[OZELLIKLER].copy()
    y = veri_temiz[HEDEF].copy()
    return X, y


def veriyi_bol(X: pd.DataFrame, y: pd.Series):
    """Notebook ile aynı %80/%20 eğitim-test ayrımı (random_state=42)."""
    return train_test_split(X, y, test_size=TEST_ORANI, random_state=RASTGELE_DURUM)


def on_isleme_olustur() -> ColumnTransformer:
    """Sayısal: medyan + StandardScaler; kategorik: en sık değer + OneHotEncoder."""
    sayisal_islem = Pipeline(steps=[
        ("eksik_doldur", SimpleImputer(strategy="median")),
        ("olcekle", StandardScaler()),
    ])
    kategorik_islem = Pipeline(steps=[
        ("eksik_doldur", SimpleImputer(strategy="most_frequent")),
        ("one_hot", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=5)),
    ])
    return ColumnTransformer(transformers=[
        ("sayisal", sayisal_islem, SAYISAL),
        ("kategorik", kategorik_islem, KATEGORIK),
    ])


def linear_regression_olustur() -> TransformedTargetRegressor:
    """log1p hedef dönüşümlü Linear Regression pipeline'ı."""
    return TransformedTargetRegressor(
        regressor=Pipeline(steps=[
            ("on_isleme", on_isleme_olustur()),
            ("model", LinearRegression()),
        ]),
        func=np.log1p,
        inverse_func=np.expm1,
    )


def random_forest_olustur(n_jobs: int = -1) -> TransformedTargetRegressor:
    """log1p hedef dönüşümlü Random Forest (250 ağaç) pipeline'ı."""
    return TransformedTargetRegressor(
        regressor=Pipeline(steps=[
            ("on_isleme", on_isleme_olustur()),
            ("model", RandomForestRegressor(
                n_estimators=250,
                min_samples_leaf=2,
                random_state=RASTGELE_DURUM,
                n_jobs=n_jobs,
            )),
        ]),
        func=np.log1p,
        inverse_func=np.expm1,
    )


def modelleri_olustur() -> dict[str, TransformedTargetRegressor]:
    """Notebook'taki ``modeller`` sözlüğü (eğitilmemiş)."""
    return {
        "Linear Regression": linear_regression_olustur(),
        "Random Forest": random_forest_olustur(),
    }


def modelleri_egit(modeller: dict, X_train: pd.DataFrame, y_train: pd.Series) -> dict:
    """Her modeli yalnızca eğitim verisiyle eğitir."""
    for model in modeller.values():
        model.fit(X_train, y_train)
    return modeller
