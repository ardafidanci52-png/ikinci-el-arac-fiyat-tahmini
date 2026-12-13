"""1) Veri setinin doğru yüklenmesi."""
import pandas as pd
import pytest

from arac_fiyat.veri import BEKLENEN_SUTUNLAR, veri_yukle


def test_csv_dosyasi_mevcut(csv_yolu):
    assert csv_yolu.exists(), f"{csv_yolu} bulunamadı"


def test_veri_dataframe_olarak_yuklenir(ham_veri):
    assert isinstance(ham_veri, pd.DataFrame)


def test_satir_ve_sutun_sayisi(ham_veri):
    # Notebook hücre 5 çıktısı: (4009, 12)
    assert ham_veri.shape == (4009, 12)


def test_sutun_adlari_ve_sirasi(ham_veri):
    assert ham_veri.columns.tolist() == BEKLENEN_SUTUNLAR


def test_tekrarlanan_satir_yok(ham_veri):
    # Notebook hücre 7: "Tekrarlanan satır sayısı: 0"
    assert ham_veri.duplicated().sum() == 0


def test_ham_veride_fiyat_ve_kilometre_metin(ham_veri):
    """Ham CSV'de price ve milage metin olarak gelir (ör. "$10,300", "51,000 mi.")."""
    assert not pd.api.types.is_numeric_dtype(ham_veri["price"])
    assert not pd.api.types.is_numeric_dtype(ham_veri["milage"])
    assert ham_veri["price"].astype(str).str.startswith("$").all()
    assert ham_veri["milage"].astype(str).str.endswith("mi.").all()


def test_olmayan_dosya_hata_verir(tmp_path):
    with pytest.raises(FileNotFoundError):
        veri_yukle(tmp_path / "yok.csv")


def test_eksik_sutunlu_dosya_hata_verir(tmp_path):
    yol = tmp_path / "eksik.csv"
    pd.DataFrame({"brand": ["Ford"], "price": ["$1"]}).to_csv(yol, index=False)
    with pytest.raises(ValueError, match="eksik sütunlar"):
        veri_yukle(yol)
