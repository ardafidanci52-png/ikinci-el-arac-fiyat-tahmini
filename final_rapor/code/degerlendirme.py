sonuclar = []
tahminler = {}

for ad, model in modeller.items():
    tahmin = model.predict(X_test)
    tahmin = np.maximum(tahmin, 0)
    tahminler[ad] = tahmin

    mae = mean_absolute_error(y_test, tahmin)
    rmse = np.sqrt(mean_squared_error(y_test, tahmin))
    r2 = r2_score(y_test, tahmin)

    sonuclar.append({
        "Model": ad,
        "MAE (USD)": mae,
        "RMSE (USD)": rmse,
        "R2": r2
    })

sonuc_tablosu = pd.DataFrame(sonuclar).sort_values("MAE (USD)")
display(sonuc_tablosu.round(3))
