veri_temiz = veri.copy()

veri_temiz["price"] = pd.to_numeric(
    veri_temiz["price"].astype(str).str.replace(r"[$,]", "", regex=True),
    errors="coerce"
)

veri_temiz["milage"] = pd.to_numeric(
    veri_temiz["milage"].astype(str).str.replace(r"[^0-9.]", "", regex=True),
    errors="coerce"
)

# Yaygın boş gösterimleri eksik değer olarak ele al
bos_degerler = ["", "–", "-", "N/A", "na", "None"]
for sutun in veri_temiz.select_dtypes(include="object").columns:
    veri_temiz[sutun] = veri_temiz[sutun].replace(bos_degerler, np.nan)

# Fiyatı olmayan kayıtlar hedef değişken olmadığı için çıkarılır
veri_temiz = veri_temiz.dropna(subset=["price"]).copy()

print("Temizleme sonrası boyut:", veri_temiz.shape)
print("\nSayısal sütunların özeti:")
display(veri_temiz[["model_year", "milage", "price"]].describe())
print("\nEksik değerler:")
display(veri_temiz.isna().sum().to_frame("Eksik değer"))
