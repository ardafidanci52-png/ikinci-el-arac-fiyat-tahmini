# İkinci El Araç Fiyat Tahmini — IEEE Conference Makalesi

IEEEtran `conference` sınıfıyla hazırlanmış, iki sütunlu Türkçe makale (Türkçe Özet +
İngilizce Abstract). Klasik rapor sürümü `../final_rapor/` klasöründe değiştirilmeden durmaktadır.

> **Derleme durumu:** Makale **henüz hiçbir ortamda derlenmedi**; bu bilgisayarda LaTeX
> kurulu değil. Yalnızca statik kontrol yapıldı (`scripts/check_ieee.py`). İlk derleme
> Overleaf'te yapılacak. Sayfa sayısı derlemeden bilinemez; metin hacmine göre tahmin
> yaklaşık 5 sayfadır.

---

## 1. Overleaf'te derleme (pdfLaTeX + BibTeX)

1. `../ieee_makale_overleaf.zip` dosyasını kullanın (veya bu klasörün **içeriğini** ZIP'leyin;
   `main.tex` ZIP'in en üst düzeyinde olmalı).
2. Overleaf → **New Project → Upload Project** → ZIP'i seçin.
3. **Menu** penceresinde:
   - **Compiler:** `pdfLaTeX`
   - **TeX Live version:** mevcut en yeni sürüm
   - **Main document:** `main.tex`
4. **Recompile**. Overleaf `\bibliography{references}` komutunu görüp BibTeX'i kendisi
   çalıştırır. `IEEEtran.cls` ve `IEEEtran.bst` Overleaf'in TeX Live dağıtımında bulunur;
   ayrıca yüklemeye gerek yoktur.
5. Atıflar `[?]` görünürse bir kez daha **Recompile** yapın.
6. Hata/uyarı olursa **Logs and output files** panelindeki ilk hata satırlarını iletin.

Yerel derleme (TeX Live/MiKTeX varsa):
```
pdflatex main
bibtex main
pdflatex main
pdflatex main
```

## 2. İlk derlemede özellikle kontrol edilecekler

| Konu | Ne yapıldı | Kontrol |
|---|---|---|
| Türkçe "i/İ" ve small caps | IEEEtran bölüm başlıklarını küçük büyük harfle basar; T1 yazı tipinde noktalı küçük-büyük "i" olmadığından başlıklar kaynakta **BÜYÜK HARFLE** yazıldı (GİRİŞ, YÖNTEM…). Tablo açıklamalarındaki `\scshape` bir yama (`\patchcmd`) ile kaldırıldı. | Başlıklarda ve tablo açıklamalarında "İ/i" doğru mu? Log'da `UYARI: tablo aciklamasi yamasi uygulanamadi` var mı? |
| Kaynakça dili | IEEEtran.bst sabit ifadeleri İngilizce basar ("vol.", "pp.", "et al."). IEEE için standarttır. | — |
| DOI'ler | IEEEtran.bst `doi` alanını basmadığı için DOI'ler `note` alanında. | Kaynakçada "doi: …" görünüyor mu? |
| Sayfa sayısı | Hedef 5–6 sayfa. | PDF sayfa sayısı |
| Float yerleşimi | Tüm şekil/tablolar tek sütun, `[!t]`. | Şekil/tablolar ilgili metne yakın mı? |

Teslim öncesi teyit:
- Kaggle veri seti kaydı otomatik doğrulanamadı (sayfa JavaScript ile yükleniyor):
  sahip, lisans (CC BY 4.0) ve erişim tarihi notebook kaydına dayanıyor; yayın yılı yok.
- GitHub deposu bağlantısı (dipnot) vize raporundan alındı; erişilebilirliğini kontrol edin.

## 3. Dosya yapısı

```
ieee_makale/
├─ main.tex                Makale (tek dosya)
├─ references.bib          Doğrulanmış kaynakça (BibTeX, IEEEtran.bst)
├─ figures/                3 vektörel PDF şekil (3,5 in sütun genişliği)
├─ scripts/
│  ├─ reproduce.py         Notebook kodunu aynı ayarlarla yeniden çalıştırır
│  ├─ additional.py        Ek analizler → results.json
│  ├─ results.json         Analiz sonuçları (final_rapor ile aynı dosya)
│  ├─ compare_results.py   İki results.json'ı toleransla karşılaştırır
│  ├─ make_figures_ieee.py IEEE şekilleri
│  ├─ check_ieee.py        Statik kontrol (yollar, ref/cite, Unicode, sayıların doğruluğu)
│  ├─ make_uml.py          Final UML diyagramları (Use Case, Class, Activity)
│  ├─ make_test_figure.py  PyTest terminal çıktısı şekli
│  ├─ pytest_cikti.txt     Şekildeki pytest çıktısının ham hâli
│  └─ requirements.txt     Kütüphane sürümleri
└─ README.md
```

## 4. Özgün sonuçlar ve ek analizler

- **Tablo II** özgün Google Colab notebook çıktısıdır; değerler değiştirilmemiştir.
- **Bölüm III-B**, **Tablo III–IV** ve **Şekil 5–6** bu makale için yapılan ek analizlerdir;
  açıklamaları "Ek analiz" ile başlar.

- **Bölüm II-F** (Yazılım Tasarımı): final UML diyagramları, Şekil 2–4 (tam sayfa genişliğinde).
- **Bölüm IV** (Yazılım Testi): PyTest, Tablo V–VII ve terminal çıktısı şekli.
  Şekildeki çıktı `scripts/pytest_cikti.txt` dosyasından üretilir; testler depo kökünde
  `pytest -v` ile yeniden çalıştırılabilir.

## 5. Yeniden üretme

`used_cars.csv` iki üst klasördedir (`../../used_cars.csv`, `scripts/` klasörüne göre).

```
cd scripts
python -m venv .venv
.venv\Scripts\activate            (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python reproduce.py ../../used_cars.csv state.pkl
python additional.py state.pkl .            (results.json'ın üzerine yazar)
python compare_results.py results.json ../../final_rapor/scripts/results.json
python make_figures_ieee.py ../../used_cars.csv state.pkl results.json ../figures
python make_uml.py
python make_test_figure.py
python check_ieee.py
```

`additional.py`, `results.json` dosyasını yeniden yazar. Rastgele Orman paralel
çalıştığından kayan nokta düzeyinde (~1e-13) farklar oluşabilir; `compare_results.py`
bunların tolerans içinde olduğunu doğrular. Kanonik sonuçlar git geçmişindeki
`results.json` dosyasıdır (`git checkout -- scripts/results.json` ile geri alınabilir).

Veri seti: T. Najib, *Used Car Price Prediction Dataset*, Kaggle, CC BY 4.0.
