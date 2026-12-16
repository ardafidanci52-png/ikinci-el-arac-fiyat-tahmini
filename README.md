# İkinci El Araç Fiyat Tahmini

[![Testler](https://github.com/ardafidanci52-png/ikinci-el-arac-fiyat-tahmini/actions/workflows/tests.yml/badge.svg)](https://github.com/ardafidanci52-png/ikinci-el-arac-fiyat-tahmini/actions/workflows/tests.yml)

Bu depo, ikinci el araç ilanlarının özelliklerinden ilan fiyatını tahmin eden bir makine öğrenmesi projesini içerir. Projede Doğrusal Regresyon ve Rastgele Orman modelleri karşılaştırılır.

## Proje hakkında ve amacı

İkinci el araç piyasasında fiyatlar; aracın markası, modeli, üretim yılı, kilometresi ve teknik özellikleri gibi birçok etkene bağlı olarak değişir. Projenin amacı bu değişkenleri kullanarak araç fiyatlarını tahmin eden bir makine öğrenmesi sistemi geliştirmek ve farklı algoritmaların performansını karşılaştırmaktır.

- **Linear Regression:** araç özellikleri ile fiyat arasındaki doğrusal ilişkiyi modeller.
- **Random Forest Regressor:** çok sayıda karar ağacının tahminlerini birleştirir.

Marmara Üniversitesi, Teknik Bilimler MYO, Bilgisayar Programcılığı — *Yazılım Temellerine Giriş* dersi final projesi.
**Ekip:** Arda FİDANCI, Görkem YILMAZ, Burak Kerem ÇAKUBAY

| | |
|---|---|
| Veri seti | Kaggle *Used Car Price Prediction Dataset* (Cars.com, 4.009 ilan, CC BY 4.0) — `used_cars.csv` |
| Öznitelikler | `brand`, `model`, `model_year`, `milage`, `fuel_type`, `transmission`, `accident`, `clean_title` |
| Hedef | `price` (USD, ilan fiyatı) |
| Modeller | `LinearRegression`, `RandomForestRegressor` (250 ağaç); ikisi de `log1p` dönüştürülmüş hedefle eğitilir |
| Değerlendirme | %80 eğitim / %20 test (`random_state=42`); MAE, RMSE, R² |
| Google Colab | <https://colab.research.google.com/drive/1oTqcRKEZ5hn6aVj46uhckYfOBISLegoZ> |
| Makale (IEEE) | [`ieee_makale/`](ieee_makale/) |

---

## 1. Depo yapısı

```
├─ arac_fiyat/                  Uygulamanın Python paketi
│  ├─ __main__.py               Komut satırı giriş noktası (python -m arac_fiyat)
│  ├─ veri.py                   CSV yükleme, sütun doğrulama, temizleme
│  ├─ model.py                  Öznitelik seçimi, bölme, ön işleme hattı, modeller
│  └─ degerlendirme.py          Tahmin ve MAE / RMSE / R² hesaplama
├─ tests/                       PyTest test paketi (68 test)
├─ .github/workflows/tests.yml  Her push / PR'da testleri çalıştıran GitHub Actions
├─ Proje_Tam_Surum_A_F.ipynb    Google Colab notebook'u (açıklamalı, çıktılarıyla)
├─ used_cars.csv                Veri seti
├─ ornek_ciktilar/              Uygulamanın ürettiği örnek çıktılar
├─ ieee_makale/                 IEEE formatındaki makale (LaTeX, Overleaf'e hazır)
├─ final_rapor/                 Uzun rapor sürümü (LaTeX)
├─ requirements.txt             Uygulama ve test bağımlılıkları
└─ pytest.ini                   PyTest ayarları
```

`arac_fiyat` paketi, Colab notebook'undaki işlem hattının test edilebilir hâlidir. Model mantığı notebook ile aynıdır, yalnızca Colab'daki `files.upload()` yerine CSV bir dosya yolundan okunur.

## 2. Kurulum

Gereksinim: **Python 3.13** (3.11 ve üzeri de çalışır) ve `pip`.

```bash
git clone https://github.com/ardafidanci52-png/ikinci-el-arac-fiyat-tahmini.git
cd ikinci-el-arac-fiyat-tahmini

python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### Kullanılan kütüphaneler

| Kütüphane | Sürüm | Kullanım amacı |
|---|---|---|
| pandas | 3.1.1 | CSV okuma, veri temizleme, tablo işlemleri |
| NumPy | 2.5.5 | Sayısal işlemler, `log1p` / `expm1` hedef dönüşümü |
| scikit-learn | 1.9.1 | `Pipeline`, `ColumnTransformer`, `SimpleImputer`, `StandardScaler`, `OneHotEncoder`, `LinearRegression`, `RandomForestRegressor`, metrikler |
| SciPy | 1.18.1 | scikit-learn bağımlılığı (seyrek matrisler) |
| pytest | ≥ 8.0 | Birim, entegrasyon ve sistem testleri |
| Matplotlib | 3.11.2 | Grafikler (yalnızca notebook ve makale şekilleri için; `ieee_makale/scripts/requirements.txt`) |

## 3. Çalıştırma

```bash
python -m arac_fiyat
```

Komut sırasıyla veriyi yükler ve temizler, veriyi %80/%20 oranında böler, iki modeli eğitir, test kümesindeki metrikleri yazdırır ve sonuçları `ornek_ciktilar/` klasörüne kaydeder. Seçenekler:

```bash
python -m arac_fiyat --csv baska_veri.csv --cikti sonuclar/
python -m arac_fiyat --help
```

### Örnek çıktı

```
[1/4] Veri yüklendi ve temizlendi: 4009 satır -> 4009 satır
[2/4] Eğitim/test ayrımı: 3207 / 802 kayıt
[3/4] Modeller eğitildi: Linear Regression, Random Forest
[4/4] Test kümesi sonuçları (MAE'ye göre sıralı):

            Model  MAE (USD)  RMSE (USD)    R2
Linear Regression 19,967.915 138,204.832 0.066
    Random Forest 20,352.878 135,231.022 0.105

Çıktılar kaydedildi: .../ornek_ciktilar
```

Üretilen dosyalar:

- [`ornek_ciktilar/model_karsilastirma_sonuclari.csv`](ornek_ciktilar/model_karsilastirma_sonuclari.csv): iki modelin MAE, RMSE ve R² değerleri.
- [`ornek_ciktilar/ornek_tahminler.csv`](ornek_ciktilar/ornek_tahminler.csv): ilk 20 test kaydı için gerçek fiyat ile iki modelin tahmini.

> Düşük R² değerleri, test kümesinde fiyatı 1 milyon USD'yi aşan üç ilandan kaynaklanır. Bu kayıtlar toplam kare hatanın yaklaşık %95'ini oluşturur; ayrıntılı analiz makalededir.

### Google Colab

Notebook'u [Colab bağlantısından](https://colab.research.google.com/drive/1oTqcRKEZ5hn6aVj46uhckYfOBISLegoZ) açın. **Çalışma zamanı → Tümünü çalıştır** komutunu verin ve dosya yükleme hücresi çalıştığında `used_cars.csv` dosyasını seçin. Notebook'un çıktılı kopyası depoda da bulunur: `Proje_Tam_Surum_A_F.ipynb`.

## 4. Testler

```bash
pytest            # 68 test
pytest -v         # test adlarıyla
```

| Dosya | Test türü | Kapsam |
|---|---|---|
| `test_veri_yukleme.py` | Birim, kara kutu | CSV okuma, sütun doğrulama, eksik dosya veya eksik sütun hataları |
| `test_on_isleme.py` | Birim, beyaz kutu | Fiyat ve kilometre dönüşümü, bölme oranları, **veri sızıntısı olmaması**, bilinmeyen kategori |
| `test_veri_kalitesi.py` | Birim, veri doğrulama | Eksik değer sayıları, değer aralıkları, boş gösterimlerin NaN'a çevrilmesi |
| `test_model.py` | Birim ve entegrasyon | Hiperparametreler, eğitim, tahminlerin geçerliliği ve belirlenimciliği |
| `test_metrikler.py` | Birim ve regresyon | Bilinen değerlerle metrikler, notebook sonuçlarının korunması |
| `test_sistem.py` | Sistem, kara kutu | `python -m arac_fiyat` komutunun uçtan uca çalışması ve hata durumu |

Testler her `push` ve `pull request` işleminde [GitHub Actions](https://github.com/ardafidanci52-png/ikinci-el-arac-fiyat-tahmini/actions) tarafından otomatik çalıştırılır. JUnit XML raporu iş akışı çıktısı (artifact) olarak indirilebilir.

## 5. Makale

IEEE konferans şablonundaki (IEEEtran) makale `ieee_makale/` klasöründedir. Derleme talimatları [`ieee_makale/README.md`](ieee_makale/README.md) dosyasındadır. Overleaf'e yüklemek için `ieee_makale_overleaf.zip` dosyasını kullanın.

## 6. Proje aşamaları

1. Veri setinin temin edilmesi ve incelenmesi
2. Eksik verilerin kontrol edilmesi
3. Veri temizleme ve ön işleme
4. Keşifsel veri analizi ve görselleştirme (`fiyat_dagilimi.png`, `kilometre_fiyat.png`, `yil_fiyat.png`)
5. Eğitim ve test verilerinin ayrılması
6. Makine öğrenmesi modellerinin eğitilmesi
7. Tahmin sonuçlarının elde edilmesi
8. Model performanslarının MAE, RMSE ve R² ile karşılaştırılması
9. Kodun test edilebilir pakete dönüştürülmesi ve PyTest ile otomatik testler (final)

Veri setindeki 12 sütun: `brand`, `model`, `model_year`, `milage`, `fuel_type`, `engine`, `transmission`, `ext_col`, `int_col`, `accident`, `clean_title`, `price`. Modelde bunlardan 8'i kullanılır (bkz. tablo, başta).

## 7. Proje yönetimi

Geliştirme süreci GitHub Projects üzerinde Kanban yöntemiyle takip edilmektedir: [Kanban Panosu](https://github.com/users/ardafidanci52-png/projects/2/views/1)

## 8. Proje ekibi

- Arda Fidancı
- Görkem Yılmaz
- Burak Kerem Çakubay

## 9. Lisans ve kaynak

Veri seti: Taeef Najib, *Used Car Price Prediction Dataset*, Kaggle, CC BY 4.0.
