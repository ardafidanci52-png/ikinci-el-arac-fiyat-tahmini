"""2) Eksik ve hatalı değerlerin kontrolü."""
import numpy as np
import pandas as pd
import pytest

from arac_fiyat.veri import BOS_DEGERLER, veri_temizle

# Notebook hücre 7 çıktısı (ham veri)
HAM_EKSIK = {
    "brand": 0, "model": 0, "model_year": 0, "milage": 0, "fuel_type": 170,
    "engine": 0, "transmission": 0, "ext_col": 0, "int_col": 0,
    "accident": 113, "clean_title": 596, "price": 0,
}
# Notebook hücre 9 çıktısı (temizleme sonrası)
TEMIZ_EKSIK = {
    "brand": 0, "model": 0, "model_year": 0, "milage": 0, "fuel_type": 215,
    "engine": 45, "transmission": 4, "ext_col": 15, "int_col": 133,
    "accident": 113, "clean_title": 596, "price": 0,
}


def test_ham_veri_eksik_deger_sayilari(ham_veri):
    assert ham_veri.isna().sum().to_dict() == HAM_EKSIK


def test_temiz_veri_eksik_deger_sayilari(temiz_veri):
    assert temiz_veri.isna().sum().to_dict() == TEMIZ_EKSIK


def test_temiz_veride_bos_gosterim_kalmadi(temiz_veri):
    metin = temiz_veri.select_dtypes(exclude="number")
    for sutun in metin.columns:
        assert not metin[sutun].isin(BOS_DEGERLER).any(), sutun


def test_hedef_degiskende_eksik_yok(temiz_veri):
    assert temiz_veri["price"].notna().all()


def test_fiyat_pozitif_ve_makul(temiz_veri):
    assert (temiz_veri["price"] > 0).all()
    # Notebook hücre 9 describe(): min 2000, max 2_954_083
    assert temiz_veri["price"].min() == 2000
    assert temiz_veri["price"].max() == 2_954_083


def test_kilometre_negatif_degil(temiz_veri):
    assert (temiz_veri["milage"] >= 0).all()
    assert temiz_veri["milage"].notna().all()


def test_model_yili_gecerli_aralikta(temiz_veri):
    assert temiz_veri["model_year"].between(1900, 2026).all()
    assert temiz_veri["model_year"].min() == 1974
    assert temiz_veri["model_year"].max() == 2024


@pytest.mark.parametrize("bos", BOS_DEGERLER)
def test_bos_gosterimler_nan_yapilir(bos):
    df = pd.DataFrame({
        "price": ["$1,000"], "milage": ["10 mi."], "fuel_type": [bos],
    })
    sonuc = veri_temizle(df)
    assert pd.isna(sonuc.loc[0, "fuel_type"])


def test_gecersiz_fiyatli_satir_cikarilir():
    df = pd.DataFrame({
        "price": ["$5,000", "fiyat yok", np.nan],
        "milage": ["1 mi.", "2 mi.", "3 mi."],
        "brand": ["A", "B", "C"],
    })
    sonuc = veri_temizle(df)
    assert sonuc["brand"].tolist() == ["A"]
    assert sonuc["price"].tolist() == [5000]
