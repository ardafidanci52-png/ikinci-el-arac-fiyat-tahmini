from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ozellikler = [
    "brand", "model", "model_year", "milage",
    "fuel_type", "transmission", "accident", "clean_title"
]
hedef = "price"

X = veri_temiz[ozellikler].copy()
y = veri_temiz[hedef].copy()

sayisal = ["model_year", "milage"]
kategorik = [s for s in ozellikler if s not in sayisal]

sayisal_islem = Pipeline(steps=[
    ("eksik_doldur", SimpleImputer(strategy="median")),
    ("olcekle", StandardScaler())
])

kategorik_islem = Pipeline(steps=[
    ("eksik_doldur", SimpleImputer(strategy="most_frequent")),
    ("one_hot", OneHotEncoder(
        handle_unknown="infrequent_if_exist",
        min_frequency=5
    ))
])

on_isleme = ColumnTransformer(transformers=[
    ("sayisal", sayisal_islem, sayisal),
    ("kategorik", kategorik_islem, kategorik)
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)

print("Eğitim kayıt sayısı:", X_train.shape[0])
print("Test kayıt sayısı:", X_test.shape[0])
