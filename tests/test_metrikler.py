"""7) MAE, RMSE ve R² metriklerinin hesaplanması ve notebook sonuçlarının korunması."""
import math

import numpy as np
import pytest

from arac_fiyat.degerlendirme import metrikleri_hesapla

# Notebook hücre 17 çıktısı (Colab), sonuc_tablosu.round(3)
NOTEBOOK_SONUCLARI = {
    "Linear Regression": {"MAE (USD)": 19967.905, "RMSE (USD)": 138204.826, "R2": 0.066},
    "Random Forest": {"MAE (USD)": 20349.449, "RMSE (USD)": 135226.566, "R2": 0.105},
}
# Kütüphane sürümü farkları için tolerans (MAE/RMSE göreli, R² mutlak)
GORELI_TOL = 1e-3
R2_TOL = 0.005


# --- Elle hesaplanmış küçük örnek -----------------------------------------

def test_metrikler_bilinen_degerlerle():
    y = np.array([100.0, 200.0, 300.0, 400.0])
    t = np.array([110.0, 190.0, 330.0, 370.0])
    m = metrikleri_hesapla(y, t)
    # hatalar: 10, -10, 30, -30
    assert m["MAE (USD)"] == pytest.approx(20.0)
    assert m["RMSE (USD)"] == pytest.approx(math.sqrt((100 + 100 + 900 + 900) / 4))
    ss_res = 2000.0
    ss_tot = ((y - y.mean()) ** 2).sum()
    assert m["R2"] == pytest.approx(1 - ss_res / ss_tot)


def test_kusursuz_tahmin():
    y = np.array([1.0, 2.0, 3.0])
    assert metrikleri_hesapla(y, y) == {"MAE (USD)": 0.0, "RMSE (USD)": 0.0, "R2": 1.0}


def test_ortalama_tahmini_r2_sifir():
    y = np.array([1.0, 2.0, 3.0, 4.0])
    assert metrikleri_hesapla(y, np.full(4, y.mean()))["R2"] == pytest.approx(0.0)


def test_metrik_turleri_float():
    m = metrikleri_hesapla([1, 2, 3], [1, 2, 4])
    assert set(m) == {"MAE (USD)", "RMSE (USD)", "R2"}
    assert all(isinstance(v, float) for v in m.values())


# --- Gerçek modeller ---------------------------------------------------------

def test_sonuc_tablosu_yapisi(degerlendirme):
    tablo = degerlendirme["tablo"]
    assert list(tablo.columns) == ["Model", "MAE (USD)", "RMSE (USD)", "R2"]
    assert set(tablo["Model"]) == set(NOTEBOOK_SONUCLARI)
    assert tablo["MAE (USD)"].is_monotonic_increasing  # MAE'ye göre sıralı
    assert tablo[["MAE (USD)", "RMSE (USD)", "R2"]].notna().all().all()


def test_metrik_iliskileri(degerlendirme):
    for _, satir in degerlendirme["tablo"].iterrows():
        assert satir["MAE (USD)"] >= 0
        assert satir["RMSE (USD)"] >= satir["MAE (USD)"]  # her zaman RMSE >= MAE
        assert satir["R2"] <= 1


@pytest.mark.parametrize("ad", list(NOTEBOOK_SONUCLARI))
def test_notebook_performansi_korunuyor(degerlendirme, ad):
    """Modül, notebook'taki MAE/RMSE/R² sonuçlarını yeniden üretmeli."""
    tablo = degerlendirme["tablo"].set_index("Model")
    beklenen = NOTEBOOK_SONUCLARI[ad]
    assert tablo.loc[ad, "MAE (USD)"] == pytest.approx(beklenen["MAE (USD)"], rel=GORELI_TOL)
    assert tablo.loc[ad, "RMSE (USD)"] == pytest.approx(beklenen["RMSE (USD)"], rel=GORELI_TOL)
    assert tablo.loc[ad, "R2"] == pytest.approx(beklenen["R2"], abs=R2_TOL)


def test_en_iyi_model_mae_gore(degerlendirme):
    # Notebook hücre 19: "MAE değerine göre en iyi model: Linear Regression"
    assert degerlendirme["tablo"].iloc[0]["Model"] == "Linear Regression"
