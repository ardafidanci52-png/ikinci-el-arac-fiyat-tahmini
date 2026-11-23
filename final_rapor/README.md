# İkinci El Araç Fiyat Tahmin Sistemi — Final Proje Raporu (LaTeX)

Marmara Üniversitesi · Teknik Bilimler MYO · Bilgisayar Programcılığı
Ders: Yazılım Temellerine Giriş · Öğretim Elemanı: Sezen BAL

Bu klasör, final raporunun Overleaf ile derlenebilen LaTeX kaynaklarını ve rapordaki
şekil/analizleri yeniden üreten Python betiklerini içerir.

> **Derleme durumu:** Kaynaklar henüz hiçbir ortamda derlenmedi (yerel bilgisayarda LaTeX
> kurulu değil). Yalnızca statik kontrol yapıldı (`scripts/check_latex.py`: dosya yolları,
> `\ref`/`\label`, `\cite` anahtarları, parantez ve ortam dengesi, Unicode karakterler).
> İlk derleme Overleaf'te yapılacak.

---

## 1. Overleaf'te derleme

1. Bu klasörün **içeriğini** (klasörün kendisini değil) ZIP olarak sıkıştırın.
   `main.tex` ZIP'in en üst düzeyinde olmalıdır.
   `scripts/` klasörünü eklemek zorunlu değildir; derlemeye etkisi yoktur.
2. Overleaf → **New Project → Upload Project** → ZIP dosyasını seçin.
3. Sol üstteki **Menu** penceresinde şu ayarları yapın:
   - **Compiler:** `pdfLaTeX`
   - **TeX Live version:** mevcut en yeni sürüm (2023 veya üzeri önerilir)
   - **Main document:** `main.tex`
4. **Recompile** düğmesine basın. Overleaf, `biblatex` (backend=biber) kullanıldığını
   algılar ve `biber`'i kendiliğinden çalıştırır; ayrıca bir ayar gerekmez.
5. İçindekiler, şekil/tablo listeleri ve kapaktaki TikZ şeritleri için birden fazla
   derleme turu gerekir. Overleaf bunu kendisi yapar. Kaynakça veya atıflar `?` olarak
   görünürse bir kez daha **Recompile** yapın.
6. Hata ya da uyarı olursa **Logs and output files** panelini açın. Günlüğün (log) ilk
   hata satırlarını bize iletin.

### Yerel derleme (isteğe bağlı, TeX Live / MiKTeX kuruluysa)

```
pdflatex main
biber main
pdflatex main
pdflatex main
```

veya `latexmk -pdf main.tex`.

---

## 2. Teslimden önce yapılacaklar

Teyit bekleyen her bilgi PDF'te **kırmızı köşeli parantez** içinde görünür ve kaynakta
`\eksik{...}` komutuyla işaretlenmiştir. Overleaf'te `\eksik` araması ile hepsi bulunabilir.

| Dosya | Eksik bilgi |
|---|---|
| `frontmatter/kapak.tex` | Öğrenci numaraları (3), akademik dönem, teslim tarihi |
| `appendices/d-ekip.tex` | Görev dağılımının teyidi; sorumlusu belirtilmemiş görevler |
| `appendices/c-baglantilar.tex` | GitHub / Colab / Kanban / video bağlantılarının güncelliği |
| `chapters/04-yontem.tex` | Colab'daki scikit-learn sürümü (`import sklearn; sklearn.__version__`) |

Ek olarak:
- `references.bib` içindeki Kaggle veri seti kaydında yayın yılı yoktur (kaynakçada "t.y."
  görünür). Yıl Kaggle sayfasından teyit edilirse `year = {....}` alanı eklenebilir.
- Tüm `\eksik{...}` işaretleri doldurulduktan sonra PDF'te kırmızı metin kalmamalıdır.

---

## 3. Klasör yapısı

```
final_rapor/
├─ main.tex                 Ana dosya (yalnızca bunu derleyin)
├─ references.bib           Kaynakça (biblatex/biber)
├─ setup/
│  ├─ preamble.tex          Paketler
│  ├─ style.tex             Renkler, başlıklar, üst/alt bilgi, yardımcı komutlar
│  └─ listings.tex          Python kod listesi biçimi (Türkçe karakter eşlemesi)
├─ frontmatter/             Kapak, Özet, Abstract, Kısaltmalar
├─ chapters/                01-giris … 07-sonuc
├─ appendices/              A kod · B UML · C bağlantılar · D ekip katkıları
├─ figures/                 Grafikler (vektörel PDF) ve uml/ (PNG)
├─ code/                    Notebook'tan değiştirilmeden alınmış kod parçaları
└─ scripts/                 Ek analiz ve şekil betikleri (derlemeye dahil değil)
```

### Kullanılan başlıca paketler
`babel` (turkish, `shorthands=off`), `libertinus`, `sourcesanspro`, `zi4`, `microtype`,
`geometry`, `titlesec`/`titletoc`, `fancyhdr`, `booktabs`, `tabularx`, `siunitx`, `caption`,
`tikz`, `tcolorbox`, `listings`, `biblatex` (biber, authoryear), `xurl`, `hyperref`.
Hepsi Overleaf'in standart TeX Live dağıtımında bulunur.

### Tasarım notları
- Renkler: lacivert `#1B2A47` (birincil), çelik mavi `#3E6FA8` (ikincil), gri tonlar.
  Kırmızı yalnızca `\eksik{}` işaretleri içindir.
- Sayılar Türkçe biçimdedir (`siunitx`): `19.967,905`.
- Özgün notebook sonuçları ile final raporu için yapılan ek analizler ayrılmıştır: ek
  analiz şekil/tablolarının açıklaması **"Ek analiz:"** ile başlar.

---

## 4. Şekilleri ve ek analizleri yeniden üretme (isteğe bağlı)

Gereken: Python 3.11+ ve `scripts/requirements.txt` içindeki kütüphaneler (sistem
Python'unu değiştirmemek için sanal ortam önerilir). `used_cars.csv` dosyası bir üst
klasördedir (`../used_cars.csv`).

```
cd scripts
python -m venv .venv
.venv\Scripts\activate            (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python reproduce.py   ../../used_cars.csv state.pkl
python additional.py  state.pkl .
python make_figures.py ../../used_cars.csv state.pkl results.json ../figures
python check_latex.py
```

- `reproduce.py`: notebook kodunu aynı ayarlarla yeniden çalıştırır (yalnızca veri okuma
  Colab yerine dosya yolundan yapılır). Linear Regression metrikleri notebook ile 1 sentten
  küçük farkla, Random Forest metrikleri %0,02'nin altında farkla eşleşir (kütüphane sürümü
  farkı).
- `additional.py`: uç değer duyarlılığı, artık istatistikleri ve permütasyon önemi →
  `results.json`.
- `make_figures.py`: `figures/` içindeki tüm PDF grafikler.
- `check_latex.py`: LaTeX kaynakları için statik kontrol.

Veri seti: Taeef Najib, *Used Car Price Prediction Dataset*, Kaggle, CC BY 4.0.
