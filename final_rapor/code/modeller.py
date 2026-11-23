linear_regression = TransformedTargetRegressor(
    regressor=Pipeline(steps=[
        ("on_isleme", on_isleme),
        ("model", LinearRegression())
    ]),
    func=np.log1p,
    inverse_func=np.expm1
)

random_forest = TransformedTargetRegressor(
    regressor=Pipeline(steps=[
        ("on_isleme", on_isleme),
        ("model", RandomForestRegressor(
            n_estimators=250,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        ))
    ]),
    func=np.log1p,
    inverse_func=np.expm1
)

modeller = {
    "Linear Regression": linear_regression,
    "Random Forest": random_forest
}

for ad, model in modeller.items():
    print(ad, "eğitiliyor...")
    model.fit(X_train, y_train)

print("Model eğitimi tamamlandı.")
