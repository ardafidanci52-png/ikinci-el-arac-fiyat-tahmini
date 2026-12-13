"""3) Veri ön işleme işlemlerinin doğruluğu ve veri sızıntısı kontrolü."""
import numpy as np
import pandas as pd
import pytest
from sklearn.base import clone

from arac_fiyat.model import (
    HEDEF,
    KATEGORIK,
    OZELLIKLER,
    SAYISAL,
    on_isleme_olustur,
    ozellik_hedef_ayir,
)
from arac_fiyat.veri import veri_temizle


# --- Temizleme dönüşümleri -------------------------------------------------

def test_fiyat_metinden_sayiya_cevrilir():
    df = pd.DataFrame({"price": ["$10,300", "$2,954,083"], "milage": ["1 mi.", "1 mi."]})
    assert veri_temizle(df)["price"].tolist() == [10300, 2954083]


def test_kilometre_metinden_sayiya_cevrilir():
    df = pd.DataFrame({"price": ["$1", "$1"], "milage": ["51,000 mi.", "9,835 mi."]})
    assert veri_temizle(df)["milage"].tolist() == [51000.0, 9835.0]


def test_temizleme_girdiyi_degistirmez(ham_veri):
    once = ham_veri.copy()
    veri_temizle(ham_veri)
    pd.testing.assert_frame_equal(ham_veri, once)


def test_temiz_veri_boyutu_ve_tipleri(temiz_veri):
    assert temiz_veri.shape == (4009, 12)
    for sutun in ("price", "milage", "model_year"):
        assert pd.api.types.is_numeric_dtype(temiz_veri[sutun]), sutun


def test_temiz_veri_ozet_istatistikleri(temiz_veri):
    # Notebook hücre 9 / 11 çıktıları
    assert temiz_veri["price"].mean() == pytest.approx(44553.19, abs=0.01)
    assert temiz_veri["price"].median() == 31000.0
    assert temiz_veri["milage"].mean() == pytest.approx(64717.55, abs=0.01)


# --- Özellikler ve bölme ---------------------------------------------------

def test_ozellik_listesi():
    assert OZELLIKLER == ["brand", "model", "model_year", "milage",
                          "fuel_type", "transmission", "accident", "clean_title"]
    assert SAYISAL == ["model_year", "milage"]
    assert set(SAYISAL) | set(KATEGORIK) == set(OZELLIKLER)
    assert not set(SAYISAL) & set(KATEGORIK)


def test_hedef_ozelliklerde_yok(temiz_veri):
    X, y = ozellik_hedef_ayir(temiz_veri)
    assert HEDEF not in X.columns
    assert list(X.columns) == OZELLIKLER
    assert y.name == HEDEF


def test_egitim_test_bolme_oranlari(bolunmus_veri):
    # Notebook hücre 13: 3207 eğitim / 802 test
    assert len(bolunmus_veri["X_train"]) == 3207
    assert len(bolunmus_veri["X_test"]) == 802


def test_egitim_ve_test_kumeleri_ayrik(bolunmus_veri):
    egitim = set(bolunmus_veri["X_train"].index)
    test = set(bolunmus_veri["X_test"].index)
    assert egitim.isdisjoint(test)
    assert bolunmus_veri["X_train"].index.equals(bolunmus_veri["y_train"].index)
    assert bolunmus_veri["X_test"].index.equals(bolunmus_veri["y_test"].index)


# --- ColumnTransformer -----------------------------------------------------

@pytest.fixture(scope="module")
def egitilmis_on_isleme(bolunmus_veri):
    return on_isleme_olustur().fit(bolunmus_veri["X_train"])


def test_on_isleme_ciktisinda_eksik_yok(egitilmis_on_isleme, bolunmus_veri):
    Xt = egitilmis_on_isleme.transform(bolunmus_veri["X_test"])
    Xt = Xt.toarray() if hasattr(Xt, "toarray") else np.asarray(Xt)
    assert not np.isnan(Xt).any()
    assert Xt.shape[0] == len(bolunmus_veri["X_test"])


def test_sayisal_ozellikler_olceklenir(egitilmis_on_isleme, bolunmus_veri):
    Xt = egitilmis_on_isleme.transform(bolunmus_veri["X_train"])
    Xt = Xt.toarray() if hasattr(Xt, "toarray") else np.asarray(Xt)
    sayisal_kisim = Xt[:, : len(SAYISAL)]
    np.testing.assert_allclose(sayisal_kisim.mean(axis=0), 0, atol=1e-8)
    np.testing.assert_allclose(sayisal_kisim.std(axis=0), 1, atol=1e-8)


def test_bilinmeyen_kategori_hata_vermez(egitilmis_on_isleme, bolunmus_veri):
    ornek = bolunmus_veri["X_test"].head(1).copy()
    ornek["brand"] = "HiçGörülmemişMarka"
    ornek["fuel_type"] = np.nan
    Xt = egitilmis_on_isleme.transform(ornek)
    assert Xt.shape[0] == 1


def test_veri_sizintisi_yok_imputer_egitimden_ogrenir(egitilmis_on_isleme, bolunmus_veri):
    """Eksik değer doldurma istatistikleri yalnızca eğitim kümesinden gelir."""
    X_train = bolunmus_veri["X_train"]
    sayisal_imputer = egitilmis_on_isleme.named_transformers_["sayisal"].named_steps["eksik_doldur"]
    np.testing.assert_allclose(sayisal_imputer.statistics_, X_train[SAYISAL].median().values)

    scaler = egitilmis_on_isleme.named_transformers_["sayisal"].named_steps["olcekle"]
    np.testing.assert_allclose(scaler.mean_, X_train[SAYISAL].mean().values)


def test_veri_sizintisi_yok_test_kategorileri_ogrenilmez(bolunmus_veri):
    """Yalnızca testte görülen bir kategori encoder'a girmemeli."""
    X_train = bolunmus_veri["X_train"].copy()
    X_test = bolunmus_veri["X_test"].copy()
    X_test["brand"] = "SadeceTestteVar"
    on_isleme = on_isleme_olustur().fit(X_train)
    encoder = on_isleme.named_transformers_["kategorik"].named_steps["one_hot"]
    marka_kategorileri = encoder.categories_[KATEGORIK.index("brand")]
    assert "SadeceTestteVar" not in marka_kategorileri
    # Aynı nesne test verisiyle yeniden fit edilmeden kullanılabilmeli
    on_isleme.transform(X_test)


def test_on_isleme_fabrikasi_bagimsiz_nesne_uretir():
    assert on_isleme_olustur() is not on_isleme_olustur()
    clone(on_isleme_olustur())  # sklearn uyumlu
