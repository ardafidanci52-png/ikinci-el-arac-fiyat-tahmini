"""IEEE makalesindeki güncel UML diyagramlarını üretir (Use Case, Class, Activity).

Diyagramlar, deponun final sürümündeki gerçek yapıyı gösterir: ``arac_fiyat``
paketi, ``python -m arac_fiyat`` komut satırı uygulaması, PyTest test paketi ve
GitHub Actions iş akışı.

Çalıştırma (proje kökünden):
    python ieee_makale/scripts/make_uml.py
Çıktı: ieee_makale/figures/uml_use_case.pdf, uml_class.pdf, uml_activity.pdf
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

CIKTI = Path(__file__).resolve().parent.parent / "figures"
YAZI = "DejaVu Sans"
MONO = "DejaVu Sans Mono"
KOYU = "#1f2a44"
MAVI = "#2b5f9e"
ACIK = "#eef3fa"
plt.rcParams.update({"font.family": YAZI, "pdf.fonttype": 42})


def tuval(gen, yuk):
    fig = plt.figure(figsize=(gen, yuk))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, gen)
    ax.set_ylim(0, yuk)
    ax.axis("off")
    return fig, ax


def ok(ax, p1, p2, stil="-|>", kesikli=False, renk=KOYU, lw=0.8, etiket=None,
       etiket_konum=0.5, etiket_kayma=(0, 0.06), yazi=5.6):
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(
        arrowstyle=stil, lw=lw, color=renk, linestyle=(0, (3, 2)) if kesikli else "-",
        shrinkA=0, shrinkB=0, mutation_scale=7))
    if etiket:
        x = p1[0] + (p2[0] - p1[0]) * etiket_konum + etiket_kayma[0]
        y = p1[1] + (p2[1] - p1[1]) * etiket_konum + etiket_kayma[1]
        ax.text(x, y, etiket, fontsize=yazi, ha="center", va="center", color=renk,
                bbox=dict(fc="white", ec="none", pad=0.4))


def cizgi(ax, noktalar, kesikli=False, renk=KOYU, lw=0.8):
    xs, ys = zip(*noktalar)
    ax.plot(xs, ys, color=renk, lw=lw, linestyle=(0, (3, 2)) if kesikli else "-",
            solid_capstyle="butt")


def elmas(ax, uc, yon):
    """Kompozisyon için dolu elmas; ``uc`` bütün tarafındaki uç, ``yon`` parçaya doğru birim vektör."""
    dx, dy = yon
    L, W = 0.13, 0.045
    px, py = -dy, dx
    pts = [uc, (uc[0] + dx * L / 2 + px * W, uc[1] + dy * L / 2 + py * W),
           (uc[0] + dx * L, uc[1] + dy * L), (uc[0] + dx * L / 2 - px * W, uc[1] + dy * L / 2 - py * W)]
    ax.add_patch(Polygon(pts, closed=True, fc=KOYU, ec=KOYU, lw=0.6, zorder=5))
    return (uc[0] + dx * L, uc[1] + dy * L)


# ---------------------------------------------------------------------------
#  Sınıf diyagramı
# ---------------------------------------------------------------------------
SATIR = 0.115


def sinif(ax, x, y_ust, gen, ad, stereotip, nitelikler, islemler, renk=MAVI, yazi=5.6):
    baslik_h = 0.34 if stereotip else 0.22
    nit_h = max(len(nitelikler), 0) * SATIR + 0.08
    isl_h = max(len(islemler), 0) * SATIR + 0.08
    toplam = baslik_h + nit_h + isl_h
    y0 = y_ust - toplam
    ax.add_patch(Rectangle((x, y_ust - baslik_h), gen, baslik_h, fc=renk, ec=KOYU, lw=0.8))
    ax.add_patch(Rectangle((x, y0), gen, nit_h + isl_h, fc="white", ec=KOYU, lw=0.8))
    ax.plot([x, x + gen], [y0 + isl_h] * 2, color=KOYU, lw=0.8)
    if stereotip:
        ax.text(x + gen / 2, y_ust - 0.1, f"«{stereotip}»", fontsize=yazi - 0.6, color="white",
                ha="center", va="center", style="italic")
        ax.text(x + gen / 2, y_ust - 0.24, ad, fontsize=yazi + 1, color="white",
                ha="center", va="center", weight="bold")
    else:
        ax.text(x + gen / 2, y_ust - baslik_h / 2, ad, fontsize=yazi + 1, color="white",
                ha="center", va="center", weight="bold")
    for i, s in enumerate(nitelikler):
        ax.text(x + 0.05, y0 + isl_h + nit_h - 0.04 - (i + 0.5) * SATIR, s,
                fontsize=yazi - 0.4, family=MONO, va="center", color=KOYU)
    for i, s in enumerate(islemler):
        ax.text(x + 0.05, y0 + isl_h - 0.04 - (i + 0.5) * SATIR, s,
                fontsize=yazi - 0.4, family=MONO, va="center", color=KOYU)
    return {"x0": x, "x1": x + gen, "y0": y0, "y1": y_ust, "xm": x + gen / 2,
            "ym": (y0 + y_ust) / 2}


def sinif_diyagrami():
    fig, ax = tuval(7.16, 6.2)
    yesil, mor, gri, turuncu = "#2e7d4f", "#5b3e96", "#5c6b7a", "#a2562a"

    main = sinif(ax, 2.55, 6.1, 2.1, "__main__", "modül", [],
                 ["+ arguman_ayristir(argv): Namespace", "+ calistir(csv: Path, cikti: Path)",
                  "      : DataFrame", "+ main(argv): int  {0: başarılı, 1: hata}"], renk=turuncu)

    veri = sinif(ax, 0.05, 5.05, 2.3, "veri", "modül",
                 ["+ BEKLENEN_SUTUNLAR: list[str]", "+ BOS_DEGERLER: list[str]",
                  "+ VARSAYILAN_CSV: Path"],
                 ["+ veri_yukle(csv_yolu): DataFrame", "+ veri_temizle(veri): DataFrame"])

    model = sinif(ax, 2.45, 5.05, 2.35, "model", "modül",
                  ["+ OZELLIKLER: list[str]  (8 öznitelik)", "+ HEDEF = 'price'",
                   "+ SAYISAL, KATEGORIK: list[str]", "+ TEST_ORANI = 0.20",
                   "+ RASTGELE_DURUM = 42"],
                  ["+ ozellik_hedef_ayir(veri): (X, y)", "+ veriyi_bol(X, y): tuple",
                   "+ on_isleme_olustur(): ColumnTransformer",
                   "+ linear_regression_olustur(): TTR", "+ random_forest_olustur(n_jobs): TTR",
                   "+ modelleri_olustur(): dict[str, TTR]", "+ modelleri_egit(modeller, X, y): dict"])

    deg = sinif(ax, 4.9, 5.05, 2.2, "degerlendirme", "modül", [],
                ["+ tahmin_et(model, X): ndarray", "      (negatif tahmin -> 0)",
                 "+ metrikleri_hesapla(y, ŷ): dict", "      {MAE, RMSE, R2}",
                 "+ modelleri_degerlendir(modeller,", "      X_test, y_test): (DataFrame, dict)"])

    ttr = sinif(ax, 2.6, 2.75, 2.05, "TransformedTargetRegressor", "scikit-learn",
                ["- func = np.log1p", "- inverse_func = np.expm1"],
                ["+ fit(X, y)", "+ predict(X): ndarray"], renk=yesil)

    pipe = sinif(ax, 2.75, 1.55, 1.75, "Pipeline", "scikit-learn",
                 ["- steps: on_isleme, model"], ["+ fit(X, y)", "+ predict(X)"], renk=yesil)

    ct = sinif(ax, 0.05, 1.6, 2.35, "ColumnTransformer", "scikit-learn",
               ["sayısal: SimpleImputer(median)", "        + StandardScaler",
                "kategorik: SimpleImputer(most_freq.)", "        + OneHotEncoder(min_freq=5)"],
               ["+ fit_transform(X)", "+ transform(X)"], renk=yesil)

    reg = sinif(ax, 4.95, 1.6, 2.15, "Regresör", "soyut",
                [], ["+ fit(X, z)", "+ predict(X): ẑ"], renk=gri)
    lr = sinif(ax, 4.7, 0.62, 1.0, "LinearRegression", None, [], [], renk=yesil, yazi=5.0)
    rf = sinif(ax, 5.8, 0.62, 1.32, "RandomForestRegressor", None,
               ["n_estimators=250", "min_samples_leaf=2"], [], renk=yesil, yazi=5.0)

    testler = sinif(ax, 4.95, 6.1, 2.15, "tests", "PyTest paketi",
                    ["conftest: oturum fixture'ları", "6 test modülü, 68 test"],
                    ["+ test_*(): None"], renk=mor)

    # __main__ kullanır
    ok(ax, (main["xm"] - 0.6, main["y0"]), (veri["xm"] + 0.5, veri["y1"]), stil="->", kesikli=True,
       etiket="«kullanır»", yazi=5)
    ok(ax, (main["xm"], main["y0"]), (model["xm"], model["y1"]), stil="->", kesikli=True)
    ok(ax, (main["xm"] + 0.6, main["y0"]), (deg["xm"] - 0.4, deg["y1"]), stil="->", kesikli=True)
    # testler bağımlılığı
    ok(ax, (testler["x0"], testler["ym"] + 0.05), (main["x1"], testler["ym"] + 0.05), stil="->",
       kesikli=True, etiket="«test eder»", yazi=5)
    ok(ax, (testler["xm"] + 0.5, testler["y0"]), (deg["xm"] + 0.5, deg["y1"]), stil="->", kesikli=True)
    # model oluşturur
    ok(ax, (model["xm"], model["y0"]), (ttr["xm"], ttr["y1"]), stil="->", kesikli=True,
       etiket="«oluşturur» 2", yazi=5)
    # degerlendirme kullanır TTR
    cizgi(ax, [(deg["xm"], deg["y0"]), (deg["xm"], ttr["y1"] - 0.3)], kesikli=True)
    ok(ax, (deg["xm"], ttr["y1"] - 0.3), (ttr["x1"], ttr["y1"] - 0.3), stil="->", kesikli=True,
       etiket="«tahmin ister»", etiket_konum=0.45, etiket_kayma=(0, 0.07), yazi=5)
    # Kompozisyonlar: TTR ◆— Pipeline
    a = elmas(ax, (ttr["xm"], ttr["y0"]), (0, -1))
    cizgi(ax, [a, (pipe["xm"], pipe["y1"])])
    ax.text(pipe["xm"] + 0.08, pipe["y1"] + 0.07, "1", fontsize=5.5)
    # Pipeline ◆— ColumnTransformer
    a = elmas(ax, (pipe["x0"], pipe["ym"]), (-1, 0))
    cizgi(ax, [a, (ct["x1"], pipe["ym"])])
    ax.text(ct["x1"] + 0.05, pipe["ym"] + 0.07, "1", fontsize=5.5)
    # Pipeline ◆— Regresör
    a = elmas(ax, (pipe["x1"], pipe["ym"]), (1, 0))
    cizgi(ax, [a, (reg["x0"], pipe["ym"])])
    ax.text(reg["x0"] - 0.1, pipe["ym"] + 0.07, "1", fontsize=5.5)
    # Kalıtım: LR, RF -> Regresör
    ust = reg["y0"] - 0.12
    cizgi(ax, [(lr["xm"], lr["y1"]), (lr["xm"], ust), (rf["xm"], ust), (rf["xm"], rf["y1"])])
    ax.annotate("", xy=(reg["xm"], reg["y0"]), xytext=(reg["xm"], ust), arrowprops=dict(
        arrowstyle="-|>", lw=0.8, color=KOYU, fc="white", mutation_scale=10, shrinkA=0, shrinkB=0))
    # model, ColumnTransformer oluşturur
    cizgi(ax, [(model["x0"] + 0.07, model["y0"]), (model["x0"] + 0.07, 2.0), (ct["xm"], 2.0)],
          kesikli=True)
    ok(ax, (ct["xm"], 2.0), (ct["xm"], ct["y1"]), stil="->", kesikli=True)
    ax.text(model["x0"] - 0.38, 2.08, "«oluşturur»", fontsize=5, ha="center", color=KOYU)
    # veri -> model aktarım
    ok(ax, (veri["x1"], veri["y1"] - 0.55), (model["x0"], veri["y1"] - 0.55), stil="->")

    fig.savefig(CIKTI / "uml_class.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
#  Kullanım durumu diyagramı
# ---------------------------------------------------------------------------
def aktor(ax, x, y, ad, alt=None):
    ax.add_patch(Ellipse((x, y + 0.36), 0.13, 0.13, fc=ACIK, ec=KOYU, lw=0.8))
    cizgi(ax, [(x, y + 0.295), (x, y + 0.12)])
    cizgi(ax, [(x - 0.11, y + 0.23), (x + 0.11, y + 0.23)])
    cizgi(ax, [(x - 0.08, y - 0.02), (x, y + 0.12), (x + 0.08, y - 0.02)])
    ax.text(x, y - 0.1, ad, fontsize=6, ha="center", va="top", weight="bold", color=KOYU)
    if alt:
        ax.text(x, y - 0.24, alt, fontsize=5, ha="center", va="top", color="#4a5568")
    return (x, y + 0.18)


def durum(ax, x, y, metin, gen=1.55, yuk=0.36, renk="white"):
    ax.add_patch(Ellipse((x, y), gen, yuk, fc=renk, ec=MAVI, lw=0.9))
    ax.text(x, y, metin, fontsize=5.7, ha="center", va="center", color=KOYU, linespacing=1.15)
    return {"x": x, "y": y, "w": gen / 2, "h": yuk / 2}


def kenar(d, yon):
    """Elips kenarında yaklaşık bağlantı noktası (yon: 'l','r','t','b')."""
    return {"l": (d["x"] - d["w"], d["y"]), "r": (d["x"] + d["w"], d["y"]),
            "t": (d["x"], d["y"] + d["h"]), "b": (d["x"], d["y"] - d["h"])}[yon]


def kullanim_durumu_diyagrami():
    fig, ax = tuval(7.16, 4.3)
    ax.add_patch(FancyBboxPatch((1.15, 0.12), 4.75, 4.05, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#f7f9fc", ec=MAVI, lw=1.0))
    ax.text(3.52, 4.03, "İkinci El Araç Fiyat Tahmin Sistemi (arac_fiyat + Colab notebook)",
            fontsize=6.6, ha="center", color=MAVI, weight="bold")

    kul = aktor(ax, 0.5, 2.55, "Kullanıcı", "(veri analisti)")
    gel = aktor(ax, 0.5, 0.75, "Geliştirici", "(proje ekibi)")
    colab = aktor(ax, 6.6, 2.31, "Google Colab", "(bulut ortamı)")
    ci = aktor(ax, 6.6, 0.85, "GitHub Actions", "(CI sistemi)")

    calis = durum(ax, 2.25, 3.3, "Tahmin hattını çalıştır\n(python -m arac_fiyat)", gen=1.75)
    nb = durum(ax, 2.25, 2.49, "Notebook'u çalıştır\n(EDA ve grafikler)", gen=1.6)
    sonuc = durum(ax, 2.25, 1.8, "Sonuçları incele\n(MAE, RMSE, R², CSV)", gen=1.6)
    test = durum(ax, 2.25, 0.95, "Testleri çalıştır\n(pytest, 68 test)", gen=1.6)
    oto = durum(ax, 2.25, 0.42, "Push / PR ile\notomatik test", gen=1.45, yuk=0.32)

    yukle = durum(ax, 4.55, 3.7, "Veri setini yükle\nve doğrula", gen=1.45, yuk=0.32)
    temiz = durum(ax, 4.55, 3.22, "Veriyi temizle", gen=1.45, yuk=0.28)
    egit = durum(ax, 4.55, 2.74, "Modelleri eğit\n(LR ve RF)", gen=1.45, yuk=0.32)
    deg = durum(ax, 4.55, 2.26, "Modelleri değerlendir", gen=1.45, yuk=0.28)
    kaydet = durum(ax, 4.55, 1.8, "Sonuçları CSV'ye\nkaydet", gen=1.45, yuk=0.32)
    hata = durum(ax, 4.55, 1.12, "Geçersiz veri\nhatası bildir", gen=1.45, yuk=0.32, renk="#fdecec")
    rapor = durum(ax, 4.55, 0.45, "Test raporu üret\n(JUnit XML)", gen=1.45, yuk=0.32)

    for d in (calis, nb, sonuc):
        cizgi(ax, [kul, kenar(d, "l")])
    cizgi(ax, [gel, kenar(test, "l")])
    cizgi(ax, [gel, kenar(oto, "l")])
    cizgi(ax, [colab, kenar(nb, "r")])
    cizgi(ax, [ci, kenar(oto, "r")])

    for hedef in (yukle, temiz, egit, deg, kaydet):
        ok(ax, kenar(calis, "r"), kenar(hedef, "l"), stil="->", kesikli=True, renk=MAVI, lw=0.6)
    ax.text(3.3, 3.78, "«include»", fontsize=5.2, color=MAVI, style="italic")
    kirmizi = "#b03a3a"
    cizgi(ax, [kenar(hata, "r"), (5.6, hata["y"]), (5.6, yukle["y"])], kesikli=True, renk=kirmizi, lw=0.6)
    ok(ax, (5.6, yukle["y"]), kenar(yukle, "r"), stil="->", kesikli=True, renk=kirmizi, lw=0.6)
    ax.text(4.55, 1.45, "«extend» [CSV yok veya sütun eksik]", fontsize=4.9,
            color=kirmizi, style="italic", ha="center", va="center")
    ok(ax, kenar(oto, "t"), kenar(test, "b"), stil="->", kesikli=True, renk=MAVI, lw=0.6)
    ax.text(oto["x"] + 0.08, 0.7, "«include»", fontsize=5.2, color=MAVI, style="italic")
    ok(ax, kenar(oto, "r"), kenar(rapor, "l"), stil="->", kesikli=True, renk=MAVI, lw=0.6)
    ok(ax, kenar(sonuc, "r"), kenar(kaydet, "l"), stil="->", kesikli=True, renk=MAVI, lw=0.6)
    ax.text(3.12, 1.86, "«include»", fontsize=5.2, color=MAVI, style="italic")

    fig.savefig(CIKTI / "uml_use_case.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
#  Aktivite diyagramı
# ---------------------------------------------------------------------------
def eylem(ax, x, y, metin, gen=1.55, yuk=0.32, renk="white", kenar_renk=KOYU):
    ax.add_patch(FancyBboxPatch((x - gen / 2, y - yuk / 2), gen, yuk,
                                boxstyle="round,pad=0,rounding_size=0.07", fc=renk, ec=kenar_renk, lw=0.8))
    ax.text(x, y, metin, fontsize=5.6, ha="center", va="center", color=KOYU, linespacing=1.15)
    return {"x": x, "y": y, "t": (x, y + yuk / 2), "b": (x, y - yuk / 2),
            "l": (x - gen / 2, y), "r": (x + gen / 2, y)}


def karar(ax, x, y, metin, s=0.25):
    ax.add_patch(Polygon([(x, y + s), (x + s * 1.3, y), (x, y - s), (x - s * 1.3, y)],
                         closed=True, fc="#fff7d6", ec="#a07a12", lw=0.8))
    ax.text(x, y, metin, fontsize=4.5, ha="center", va="center", color=KOYU, linespacing=1.05)
    return {"x": x, "y": y, "t": (x, y + s), "b": (x, y - s), "l": (x - s * 1.3, y), "r": (x + s * 1.3, y)}


def aktivite_diyagrami():
    fig, ax = tuval(7.16, 6.35)
    ax.set_ylim(-0.75, 5.6)
    seritler = [("Kullanıcı", 0.05, 1.75), ("Uygulama: __main__", 1.75, 3.35),
                ("veri ve model modülleri", 3.35, 5.25), ("degerlendirme modülü", 5.25, 7.11)]
    for i, (ad, x0, x1) in enumerate(seritler):
        ax.add_patch(Rectangle((x0, 0.55), x1 - x0, 4.75, fc="#f3f6fb" if i % 2 == 0 else "#fafbfd",
                               ec="#c3ccd9", lw=0.6))
        ax.add_patch(Rectangle((x0, 5.3), x1 - x0, 0.25, fc=MAVI, ec="#c3ccd9", lw=0.6))
        ax.text((x0 + x1) / 2, 5.425, ad, fontsize=6.2, color="white", ha="center", va="center",
                weight="bold")

    def bas(x, y):
        ax.add_patch(Ellipse((x, y), 0.17, 0.17, fc=KOYU, ec=KOYU))
        return (x, y - 0.085)

    def son(x, y, renk=KOYU):
        ax.add_patch(Ellipse((x, y), 0.2, 0.2, fc="white", ec=renk, lw=1))
        ax.add_patch(Ellipse((x, y), 0.12, 0.12, fc=renk, ec=renk))
        return (x, y + 0.1)

    def cubuk(x0, x1, y):
        ax.add_patch(Rectangle((x0, y - 0.025), x1 - x0, 0.05, fc=KOYU, ec=KOYU))

    # Kullanıcı
    b = bas(0.9, 5.05)
    komut = eylem(ax, 0.9, 4.6, "python -m arac_fiyat\n--csv --cikti", gen=1.4)
    ok(ax, b, komut["t"])
    # __main__
    arg = eylem(ax, 2.55, 4.6, "Argümanları ayrıştır", gen=1.4)
    ok(ax, komut["r"], arg["l"])
    # veri
    yukle = eylem(ax, 4.3, 4.6, "veri_yukle(): CSV'yi oku", gen=1.6)
    ok(ax, arg["r"], yukle["l"])
    k = karar(ax, 4.3, 4.0, "dosya var ve\nsütunlar tam?")
    ok(ax, yukle["b"], k["t"])
    hata = eylem(ax, 2.55, 4.0, "HATA mesajı yaz\n(stderr), çıkış kodu 1", gen=1.4, renk="#fdecec",
                 kenar_renk="#b03a3a")
    ok(ax, k["l"], hata["r"], etiket="[hayır]", etiket_kayma=(0, 0.08), yazi=5)
    s1 = son(0.9, 4.0, "#b03a3a")
    ok(ax, hata["l"], (s1[0] + 0.1, 4.0))
    temiz = eylem(ax, 4.3, 3.35, "veri_temizle(): fiyat ve km'yi\nsayıya çevir, boşlukları NaN yap",
                  gen=1.8, yuk=0.36)
    ok(ax, k["b"], temiz["t"], etiket="[evet]", etiket_kayma=(0.25, 0), yazi=5)
    bol = eylem(ax, 4.3, 2.75, "8 özniteliği seç, %80/%20 böl\n(random_state = 42)", gen=1.8, yuk=0.36)
    ok(ax, temiz["b"], bol["t"])
    cubuk(3.55, 5.05, 2.38)
    ok(ax, bol["b"], (4.3, 2.405))
    lr = eylem(ax, 3.85, 1.95, "LR eğit\n(log1p hedef)", gen=0.85, yuk=0.34)
    rf = eylem(ax, 4.75, 1.95, "RF eğit\n(250 ağaç)", gen=0.85, yuk=0.34)
    ok(ax, (3.85, 2.355), lr["t"])
    ok(ax, (4.75, 2.355), rf["t"])
    cubuk(3.55, 5.05, 1.52)
    ok(ax, lr["b"], (3.85, 1.545))
    ok(ax, rf["b"], (4.75, 1.545))
    # degerlendirme
    tah = eylem(ax, 6.18, 1.52, "Test kümesinde tahmin\n(expm1, negatif -> 0)", gen=1.65, yuk=0.36)
    ok(ax, (5.05, 1.52), tah["l"])
    met = eylem(ax, 6.18, 0.95, "MAE, RMSE, R² hesapla;\nMAE'ye göre sırala", gen=1.65, yuk=0.36)
    ok(ax, tah["b"], met["t"])
    # __main__ kaydet
    kay = eylem(ax, 2.55, 0.95, "Tabloyu yazdır;\nCSV çıktılarını kaydet", gen=1.45, yuk=0.36)
    ok(ax, met["l"], kay["r"])
    s2 = son(0.9, 0.95)
    ok(ax, kay["l"], (s2[0] + 0.1, 0.95), etiket="çıkış kodu 0", etiket_kayma=(0, 0.09), yazi=5)

    # Sürekli entegrasyon: ayrı bir alt etkinlik (GitHub Actions)
    ax.add_patch(Rectangle((0.05, -0.7), 7.06, 1.15, fc="#f6f2fb", ec="#c3ccd9", lw=0.6))
    ax.add_patch(Rectangle((0.05, 0.2), 7.06, 0.25, fc="#5b3e96", ec="#c3ccd9", lw=0.6))
    ax.text(3.58, 0.325, "Geliştirici ve GitHub Actions: sürekli entegrasyon (her push / pull request)",
            fontsize=6.2, color="white", ha="center", va="center", weight="bold")
    yc = -0.2
    b3 = bas(0.25, yc)
    adimlar = [("git push /\npull request", 1.05), ("Depoyu al; Python 3.13\nve bağımlılıkları kur", 2.45),
               ("pytest -v\n(68 test)", 3.75), ("Özet tablo ve JUnit XML\nraporunu yayımla", 5.05)]
    onceki = (0.335, yc)
    for metin, x in adimlar:
        e = eylem(ax, x, yc, metin, gen=1.15 if x != 3.75 else 0.95, yuk=0.36)
        ok(ax, onceki, e["l"])
        onceki = e["r"]
    k2 = karar(ax, 6.15, yc, "tümü\ngeçti mi?", s=0.22)
    ok(ax, onceki, k2["l"])
    s4 = son(6.85, yc + 0.2)
    s5 = son(6.85, yc - 0.25, "#b03a3a")
    ok(ax, (k2["x"] + 0.18, yc + 0.08), (s4[0] - 0.1, yc + 0.2), etiket="[evet]",
       etiket_kayma=(0, 0.07), yazi=4.8)
    ok(ax, (k2["x"] + 0.18, yc - 0.08), (s5[0] - 0.1, yc - 0.25), etiket="[hayır]",
       etiket_kayma=(0, -0.08), yazi=4.8)
    del b3

    fig.savefig(CIKTI / "uml_activity.pdf")
    plt.close(fig)


if __name__ == "__main__":
    CIKTI.mkdir(exist_ok=True)
    sinif_diyagrami()
    kullanim_durumu_diyagrami()
    aktivite_diyagrami()
    print("UML diyagramları üretildi:", CIKTI)
