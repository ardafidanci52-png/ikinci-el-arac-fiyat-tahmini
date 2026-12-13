"""Ortak fixture'lar.

Veri yükleme, bölme ve model eğitimi ``session`` kapsamındadır: tüm test
oturumu boyunca modeller yalnızca bir kez eğitilir.
"""
import sys
from pathlib import Path

import pytest

PROJE_KOKU = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJE_KOKU))

from arac_fiyat.degerlendirme import modelleri_degerlendir  # noqa: E402
from arac_fiyat.model import (  # noqa: E402
    modelleri_egit,
    modelleri_olustur,
    ozellik_hedef_ayir,
    veriyi_bol,
)
from arac_fiyat.veri import VARSAYILAN_CSV, veri_temizle, veri_yukle  # noqa: E402


@pytest.fixture(scope="session")
def csv_yolu():
    return VARSAYILAN_CSV


@pytest.fixture(scope="session")
def ham_veri(csv_yolu):
    return veri_yukle(csv_yolu)


@pytest.fixture(scope="session")
def temiz_veri(ham_veri):
    return veri_temizle(ham_veri)


@pytest.fixture(scope="session")
def bolunmus_veri(temiz_veri):
    X, y = ozellik_hedef_ayir(temiz_veri)
    X_train, X_test, y_train, y_test = veriyi_bol(X, y)
    return {"X_train": X_train, "X_test": X_test, "y_train": y_train, "y_test": y_test}


@pytest.fixture(scope="session")
def egitilmis_modeller(bolunmus_veri):
    """İki model, oturum başına tek sefer eğitilir."""
    return modelleri_egit(
        modelleri_olustur(), bolunmus_veri["X_train"], bolunmus_veri["y_train"]
    )


@pytest.fixture(scope="session")
def degerlendirme(egitilmis_modeller, bolunmus_veri):
    sonuc_tablosu, tahminler = modelleri_degerlendir(
        egitilmis_modeller, bolunmus_veri["X_test"], bolunmus_veri["y_test"]
    )
    return {"tablo": sonuc_tablosu, "tahminler": tahminler}
