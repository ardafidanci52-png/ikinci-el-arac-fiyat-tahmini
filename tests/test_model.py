"""4-6) Modelin eğitilmesi, tahmin üretmesi ve tahminlerin geçerliliği.

Modeller ``conftest.egitilmis_modeller`` fixture'ı ile oturumda tek kez eğitilir.
"""
import numpy as np
import pytest
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.exceptions import NotFittedError
from sklearn.linear_model import LinearRegression
from sklearn.utils.validation import check_is_fitted

from arac_fiyat.degerlendirme import tahmin_et
from arac_fiyat.model import modelleri_olustur

MODEL_ADLARI = ["Linear Regression", "Random Forest"]


# --- Model yapılandırması (eğitim gerektirmez) -----------------------------

def test_model_sozlugu():
    modeller = modelleri_olustur()
    assert list(modeller) == MODEL_ADLARI
    for model in modeller.values():
        assert isinstance(model, TransformedTargetRegressor)
        assert model.func is np.log1p
        assert model.inverse_func is np.expm1


def test_random_forest_hiperparametreleri():
    rf = modelleri_olustur()["Random Forest"].regressor.named_steps["model"]
    assert isinstance(rf, RandomForestRegressor)
    assert rf.n_estimators == 250
    assert rf.min_samples_leaf == 2
    assert rf.random_state == 42


def test_linear_regression_tipi():
    lr = modelleri_olustur()["Linear Regression"].regressor.named_steps["model"]
    assert isinstance(lr, LinearRegression)


def test_egitilmemis_model_tahmin_yapamaz(bolunmus_veri):
    model = modelleri_olustur()["Linear Regression"]
    with pytest.raises(NotFittedError):
        model.predict(bolunmus_veri["X_test"].head(1))


# --- Eğitim -----------------------------------------------------------------

@pytest.mark.parametrize("ad", MODEL_ADLARI)
def test_model_basariyla_egitilir(egitilmis_modeller, ad):
    model = egitilmis_modeller[ad]
    check_is_fitted(model)
    check_is_fitted(model.regressor_.named_steps["model"])


def test_random_forest_250_agac_egitti(egitilmis_modeller):
    rf = egitilmis_modeller["Random Forest"].regressor_.named_steps["model"]
    assert len(rf.estimators_) == 250


def test_modeller_ayri_on_isleme_nesnesi_kullanir(egitilmis_modeller):
    lr = egitilmis_modeller["Linear Regression"].regressor_.named_steps["on_isleme"]
    rf = egitilmis_modeller["Random Forest"].regressor_.named_steps["on_isleme"]
    assert lr is not rf


# --- Tahmin -----------------------------------------------------------------

@pytest.mark.parametrize("ad", MODEL_ADLARI)
def test_model_tahmin_uretir(egitilmis_modeller, bolunmus_veri, ad):
    X_test = bolunmus_veri["X_test"]
    tahmin = tahmin_et(egitilmis_modeller[ad], X_test)
    assert isinstance(tahmin, np.ndarray)
    assert tahmin.shape == (len(X_test),)


@pytest.mark.parametrize("ad", MODEL_ADLARI)
def test_tek_kayit_icin_tahmin(egitilmis_modeller, bolunmus_veri, ad):
    tahmin = tahmin_et(egitilmis_modeller[ad], bolunmus_veri["X_test"].head(1))
    assert tahmin.shape == (1,)


@pytest.mark.parametrize("ad", MODEL_ADLARI)
def test_tahmin_deterministik(egitilmis_modeller, bolunmus_veri, ad):
    # n_jobs=-1 ile ağaç çıktıları paralel toplandığından toplama sırası değişebilir;
    # bu ~1e-15 düzeyinde kayan nokta farkı yaratır, bu yüzden sıkı tolerans kullanılır.
    X = bolunmus_veri["X_test"].head(20)
    np.testing.assert_allclose(
        tahmin_et(egitilmis_modeller[ad], X), tahmin_et(egitilmis_modeller[ad], X),
        rtol=1e-9,
    )


# --- Tahminlerin geçerliliği ------------------------------------------------

@pytest.mark.parametrize("ad", MODEL_ADLARI)
def test_tahminler_sonlu_ve_negatif_degil(degerlendirme, ad):
    tahmin = degerlendirme["tahminler"][ad]
    assert np.isfinite(tahmin).all()
    assert (tahmin >= 0).all()


@pytest.mark.parametrize("ad", MODEL_ADLARI)
def test_tahminler_makul_fiyat_araliginda(degerlendirme, bolunmus_veri, ad):
    """Tahmin ortancası, eğitim fiyatlarının aralığı içinde ve aynı mertebede olmalı."""
    tahmin = degerlendirme["tahminler"][ad]
    y_train = bolunmus_veri["y_train"]
    assert y_train.min() / 10 <= np.median(tahmin) <= y_train.max()
    assert 0.5 <= np.median(tahmin) / y_train.median() <= 2.0


def test_random_forest_tahmini_egitim_araligini_asmaz(degerlendirme, bolunmus_veri):
    tahmin = degerlendirme["tahminler"]["Random Forest"]
    y_train = bolunmus_veri["y_train"]
    assert tahmin.min() >= y_train.min() * 0.999
    assert tahmin.max() <= y_train.max() * 1.001


def test_negatif_tahmin_sifira_kirpilir():
    class SahteModel:
        def predict(self, X):
            return np.array([-5.0, 0.0, 12.5])

    np.testing.assert_array_equal(tahmin_et(SahteModel(), None), [0.0, 0.0, 12.5])
