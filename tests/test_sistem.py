"""7) Sistem testi: komut satırı uygulamasının uçtan uca (kara kutu) çalışması.

Uygulama, kullanıcının çalıştıracağı biçimde (``python -m arac_fiyat``) ayrı bir
süreçte başlatılır; yalnızca çıkış kodu, ekran çıktısı ve üretilen dosyalar
kontrol edilir.
"""
import os
import subprocess
import sys

import pandas as pd

from conftest import PROJE_KOKU


def _calistir(*argumanlar):
    return subprocess.run(
        [sys.executable, "-m", "arac_fiyat", *argumanlar],
        cwd=PROJE_KOKU, capture_output=True, text=True, encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=300,
    )


def test_uctan_uca_calisma_ve_ciktilar(tmp_path):
    sonuc = _calistir("--cikti", str(tmp_path))
    assert sonuc.returncode == 0, sonuc.stderr
    assert "Linear Regression" in sonuc.stdout and "Random Forest" in sonuc.stdout

    tablo = pd.read_csv(tmp_path / "model_karsilastirma_sonuclari.csv")
    assert list(tablo.columns) == ["Model", "MAE (USD)", "RMSE (USD)", "R2"]
    assert len(tablo) == 2
    assert (tablo["MAE (USD)"] > 0).all()

    ornek = pd.read_csv(tmp_path / "ornek_tahminler.csv")
    assert len(ornek) == 20
    assert (ornek[["tahmin_Linear_Regression", "tahmin_Random_Forest"]] >= 0).all().all()


def test_olmayan_csv_anlasilir_hata_verir(tmp_path):
    sonuc = _calistir("--csv", str(tmp_path / "yok.csv"), "--cikti", str(tmp_path))
    assert sonuc.returncode == 1
    assert "Veri seti bulunamadı" in sonuc.stderr
    assert not (tmp_path / "model_karsilastirma_sonuclari.csv").exists()
