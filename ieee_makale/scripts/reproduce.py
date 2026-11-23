"""Faithful reproduction of Proje_Tam_Surum_A_F.ipynb (cells 9, 13, 15, 17).
Only change: the CSV is read from a path instead of google.colab files.upload().
Saves fitted models + split to a pickle for the additional analyses."""
import sys, pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

csv_path, out_path = sys.argv[1], sys.argv[2]
veri = pd.read_csv(csv_path)

# --- cell 9 ---
veri_temiz = veri.copy()
veri_temiz["price"] = pd.to_numeric(
    veri_temiz["price"].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")
veri_temiz["milage"] = pd.to_numeric(
    veri_temiz["milage"].astype(str).str.replace(r"[^0-9.]", "", regex=True), errors="coerce")
bos_degerler = ["", "–", "-", "N/A", "na", "None"]
for sutun in veri_temiz.select_dtypes(include="object").columns:
    veri_temiz[sutun] = veri_temiz[sutun].replace(bos_degerler, np.nan)
veri_temiz = veri_temiz.dropna(subset=["price"]).copy()
print("shape", veri_temiz.shape)
print(veri_temiz[["model_year", "milage", "price"]].describe().round(2))
print(veri_temiz.isna().sum())

# --- cell 13 ---
ozellikler = ["brand", "model", "model_year", "milage",
              "fuel_type", "transmission", "accident", "clean_title"]
X = veri_temiz[ozellikler].copy(); y = veri_temiz["price"].copy()
sayisal = ["model_year", "milage"]
kategorik = [s for s in ozellikler if s not in sayisal]
sayisal_islem = Pipeline([("eksik_doldur", SimpleImputer(strategy="median")),
                          ("olcekle", StandardScaler())])
kategorik_islem = Pipeline([("eksik_doldur", SimpleImputer(strategy="most_frequent")),
                            ("one_hot", OneHotEncoder(handle_unknown="infrequent_if_exist",
                                                      min_frequency=5))])
on_isleme = ColumnTransformer([("sayisal", sayisal_islem, sayisal),
                               ("kategorik", kategorik_islem, kategorik)])
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
print("train/test", X_train.shape[0], X_test.shape[0])

# --- cell 15 ---
lr = TransformedTargetRegressor(regressor=Pipeline([("on_isleme", on_isleme),
        ("model", LinearRegression())]), func=np.log1p, inverse_func=np.expm1)
rf = TransformedTargetRegressor(regressor=Pipeline([("on_isleme", on_isleme),
        ("model", RandomForestRegressor(n_estimators=250, min_samples_leaf=2,
                                        random_state=42, n_jobs=-1))]),
        func=np.log1p, inverse_func=np.expm1)
modeller = {"Linear Regression": lr, "Random Forest": rf}
for m in modeller.values():
    m.fit(X_train, y_train)

# --- cell 17 ---
sonuclar, tahminler = [], {}
for ad, m in modeller.items():
    t = np.maximum(m.predict(X_test), 0); tahminler[ad] = t
    sonuclar.append({"Model": ad, "MAE (USD)": mean_absolute_error(y_test, t),
                     "RMSE (USD)": np.sqrt(mean_squared_error(y_test, t)),
                     "R2": r2_score(y_test, t)})
print(pd.DataFrame(sonuclar).sort_values("MAE (USD)").round(3).to_string())

pickle.dump(dict(veri_temiz=veri_temiz, X_train=X_train, X_test=X_test, y_train=y_train,
                 y_test=y_test, modeller=modeller, tahminler=tahminler,
                 ozellikler=ozellikler), open(out_path, "wb"))
