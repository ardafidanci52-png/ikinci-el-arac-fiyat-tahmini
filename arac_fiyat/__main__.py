"""Komut satırı giriş noktası: uçtan uca işlem hattını çalıştırır.

Kullanım::

    python -m arac_fiyat                      # varsayılan used_cars.csv
    python -m arac_fiyat --csv veri.csv --cikti ornek_ciktilar

Adımlar: veri yükleme -> temizleme -> %80/%20 bölme -> LR ve RF eğitimi ->
test kümesinde MAE/RMSE/R² -> sonuçların CSV olarak kaydedilmesi.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

from arac_fiyat.degerlendirme import modelleri_degerlendir
from arac_fiyat.model import modelleri_egit, modelleri_olustur, ozellik_hedef_ayir, veriyi_bol
from arac_fiyat.veri import VARSAYILAN_CSV, veri_temizle, veri_yukle


def arguman_ayristir(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="python -m arac_fiyat",
        description="İkinci el araç fiyat tahmini: LR ve RF modellerini eğitir ve karşılaştırır.",
    )
    p.add_argument("--csv", type=Path, default=VARSAYILAN_CSV, help="Veri seti (CSV) yolu")
    p.add_argument("--cikti", type=Path, default=Path("ornek_ciktilar"),
                   help="Sonuç dosyalarının yazılacağı klasör")
    return p.parse_args(argv)


def calistir(csv: Path, cikti: Path) -> pd.DataFrame:
    baslangic = time.perf_counter()
    ham = veri_yukle(csv)
    temiz = veri_temizle(ham)
    print(f"[1/4] Veri yüklendi ve temizlendi: {len(ham)} satır -> {len(temiz)} satır")

    X, y = ozellik_hedef_ayir(temiz)
    X_train, X_test, y_train, y_test = veriyi_bol(X, y)
    print(f"[2/4] Eğitim/test ayrımı: {len(X_train)} / {len(X_test)} kayıt")

    modeller = modelleri_egit(modelleri_olustur(), X_train, y_train)
    print(f"[3/4] Modeller eğitildi: {', '.join(modeller)}")

    tablo, tahminler = modelleri_degerlendir(modeller, X_test, y_test)
    print("[4/4] Test kümesi sonuçları (MAE'ye göre sıralı):\n")
    with pd.option_context("display.float_format", "{:,.3f}".format, "display.width", 120):
        print(tablo.to_string(index=False))

    cikti.mkdir(parents=True, exist_ok=True)
    tablo.to_csv(cikti / "model_karsilastirma_sonuclari.csv", index=False)
    ornek = X_test.copy()
    ornek["gercek_fiyat"] = y_test
    for ad, t in tahminler.items():
        ornek[f"tahmin_{ad.replace(' ', '_')}"] = t.round(2)
    ornek.head(20).to_csv(cikti / "ornek_tahminler.csv", index=False)

    print(f"\nÇıktılar kaydedildi: {cikti.resolve()}")
    print(f"Toplam süre: {time.perf_counter() - baslangic:.1f} sn")
    return tablo


def main(argv=None) -> int:
    args = arguman_ayristir(argv)
    try:
        calistir(args.csv, args.cikti)
    except (FileNotFoundError, ValueError) as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
