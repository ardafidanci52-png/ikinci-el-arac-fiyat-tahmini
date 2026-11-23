"""Additional analyses for the final report (NOT part of the original notebook).
Uses the models fitted by reproduce.py on the identical 80/20 split."""
import sys, json, pickle
import numpy as np, pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, median_absolute_error
from sklearn.inspection import permutation_importance

st = pickle.load(open(sys.argv[1], "rb"))
X_train, X_test, y_train, y_test = st["X_train"], st["X_test"], st["y_train"], st["y_test"]
modeller, tahminler, veri = st["modeller"], st["tahminler"], st["veri_temiz"]
out = {}

def metrics(y, t):
    return dict(MAE=mean_absolute_error(y, t), RMSE=float(np.sqrt(mean_squared_error(y, t))),
                R2=r2_score(y, t), MdAE=median_absolute_error(y, t), n=int(len(y)))

# --- 0. sanity: where are the >1M records? ---
big = veri[veri.price > 1_000_000][["brand", "model", "model_year", "milage", "price"]]
big = big.assign(in_test=big.index.isin(X_test.index))
print(big.to_string()); out["over_1M"] = big.reset_index().to_dict("records")

# --- 1. metrics with / without the three >1M test records ---
mask = (y_test <= 1_000_000).values
out["metrics"] = {}
for ad, t in tahminler.items():
    out["metrics"][ad] = {"all": metrics(y_test, t), "excl_over_1M": metrics(y_test[mask], t[mask])}
    print(ad, "\n  all :", {k: round(v, 3) for k, v in out["metrics"][ad]["all"].items()},
          "\n  excl:", {k: round(v, 3) for k, v in out["metrics"][ad]["excl_over_1M"].items()})
for ad, t in tahminler.items():
    print(ad, "predictions for the 3 records:", np.round(t[~mask]).tolist(), "actual", y_test[~mask].tolist())

# share of squared error from the 3 records
for ad, t in tahminler.items():
    se = (y_test.values - t) ** 2
    out["metrics"][ad]["sse_share_top3"] = float(se[~mask].sum() / se.sum())
    print(ad, "share of SSE from 3 records:", round(se[~mask].sum() / se.sum(), 4))

# --- 2. residuals (log scale, the scale the models were trained on) ---
out["residuals"] = {}
for ad, t in tahminler.items():
    r_log = np.log1p(t) - np.log1p(y_test.values)
    r_usd = t - y_test.values
    d = dict(log_mean=r_log.mean(), log_median=float(np.median(r_log)), log_std=r_log.std(),
             usd_mean=r_usd.mean(), usd_median=float(np.median(r_usd)),
             within_10pct=float(np.mean(np.abs(t / y_test.values - 1) <= 0.10)),
             within_25pct=float(np.mean(np.abs(t / y_test.values - 1) <= 0.25)))
    out["residuals"][ad] = d
    print(ad, {k: round(v, 4) for k, v in d.items()})
    np.save(sys.argv[2] + f"/resid_{ad.split()[0]}.npy", np.c_[y_test.values, t])

# --- 3. permutation importance, Random Forest, original 8 columns, test set ---
rf = modeller["Random Forest"]
out["perm"] = {}
for scoring in ["neg_mean_absolute_error", "r2"]:
    pi = permutation_importance(rf, X_test, y_test, scoring=scoring, n_repeats=10,
                                random_state=42, n_jobs=-1)
    s = pd.DataFrame({"mean": pi.importances_mean, "std": pi.importances_std},
                     index=X_test.columns).sort_values("mean", ascending=False)
    out["perm"][scoring] = s.reset_index(names="feature").to_dict("records")
    print("\nPermutation importance (", scoring, ")\n", s.round(4).to_string())
# same on log scale (target as trained), via custom scorer on log1p MAE
from sklearn.metrics import make_scorer
log_mae = make_scorer(lambda yt, yp: mean_absolute_error(np.log1p(yt), np.log1p(np.maximum(yp, 0))),
                      greater_is_better=False)
pi = permutation_importance(rf, X_test, y_test, scoring=log_mae, n_repeats=10, random_state=42, n_jobs=-1)
s = pd.DataFrame({"mean": pi.importances_mean, "std": pi.importances_std},
                 index=X_test.columns).sort_values("mean", ascending=False)
out["perm"]["neg_log_mae"] = s.reset_index(names="feature").to_dict("records")
print("\nPermutation importance (log-MAE)\n", s.round(4).to_string())

# --- 4. preprocessing facts ---
pre = modeller["Random Forest"].regressor_.named_steps["on_isleme"]
imp = pre.named_transformers_["kategorik"].named_steps["eksik_doldur"]
ohe = pre.named_transformers_["kategorik"].named_steps["one_hot"]
kat = ["brand", "model", "fuel_type", "transmission", "accident", "clean_title"]
out["imputed_values"] = dict(zip(kat, map(str, imp.statistics_)))
out["ohe_columns"] = {c: len(cat) for c, cat in zip(kat, ohe.categories_)}
out["n_features_after_pre"] = int(pre.transform(X_train.iloc[:1]).shape[1])
out["infrequent"] = {c: (len(v) if v is not None else 0) for c, v in zip(kat, ohe.infrequent_categories_)}
print("\nimputed:", out["imputed_values"]); print("categories seen:", out["ohe_columns"])
print("infrequent grouped:", out["infrequent"]); print("n features:", out["n_features_after_pre"])
ct = X_train["clean_title"].fillna(imp.statistics_[-1])
print("clean_title after impute unique:", ct.unique())
ev = veri.loc[X_train.index]
print("train rows with missing fuel_type:", ev.fuel_type.isna().sum(),
      "of which electric-engine text:", ev[ev.fuel_type.isna()].engine.fillna("").str.contains("Electric|Battery").sum())
print("test set price range", y_test.min(), y_test.max(), "median", y_test.median())

json.dump(out, open(sys.argv[2] + "/results.json", "w"), indent=1, default=float)
