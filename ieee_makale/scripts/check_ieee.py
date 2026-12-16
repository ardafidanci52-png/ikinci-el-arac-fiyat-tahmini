"""IEEE makalesi icin statik kontrol (derlemenin yerine gecmez).

Kontroller:
  1. Dosya yollari (\\includegraphics, \\bibliography)
  2. \\label / \\ref eslesmesi, \\cite anahtarlari, atif almayan kaynaklar
  3. Parantez ve ortam dengesi
  4. pdfLaTeX (T1 + utf8) icin riskli Unicode karakterler (main.tex ve .bib)
  5. IEEEtran ile uyumsuz paketler; small caps basliklarinda kucuk "i" riski
  6. Metindeki sayilarin kaynaklarla eslesmesi:
     - ozgun sonuclar: notebook ciktisi (sabit degerler)
     - ek analizler: results.json
  7. Yaklasik kelime sayisi
Kullanim: python check_ieee.py   (ieee_makale/scripts klasorunden)
"""
import re, json, pathlib, collections, sys

root = pathlib.Path(__file__).resolve().parent.parent
tex = (root / "main.tex").read_text(encoding="utf-8")
bib = (root / "references.bib").read_text(encoding="utf-8")
res = json.loads((root / "scripts" / "results.json").read_text())
body = re.sub(r"(?<!\\)%.*", "", tex)
P = []

# 1. dosya yollari
for g in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", body):
    if not (root / "figures" / g).exists(): P.append(f"eksik sekil: {g}")
for b in re.findall(r"\\bibliography\{([^}]+)\}", body):
    if not (root / f"{b}.bib").exists(): P.append(f"eksik bib: {b}")

# 2. label/ref/cite
labels = re.findall(r"\\label\{([^}]+)\}", body)
for k, v in collections.Counter(labels).items():
    if v > 1: P.append(f"tekrarlanan label: {k}")
refs = set(re.findall(r"\\(?:ref|eqref)\{([^}]+)\}", body))
for r in sorted(refs - set(labels)): P.append(f"tanimsiz ref: {r}")
keys = set(re.findall(r"@(?!IEEEtranBSTCTL)\w+\{([^,]+),", bib))
cites = set()
for m in re.finditer(r"\\cite\{([^}]+)\}", body):
    cites.update(c.strip() for c in m.group(1).split(","))
for c in sorted(cites - keys): P.append(f"tanimsiz atif: {c}")
uncited = sorted(keys - cites)
if "\\bstctlcite{IEEEexample:BSTcontrol}" not in body: P.append("bstctlcite eksik")

# 2b. tablo/sekil numaralari (kaynaktaki sira) ile metindeki ilk atif sirasi ayni olmali
for kind, prefix in [("table", "tab:"), ("figure", "fig:")]:
    float_order = [re.search(r"\\label\{([^}]+)\}", body[m.start():]).group(1)
                   for m in re.finditer(r"\\begin\{" + kind + r"\*?\}", body)]
    first = []
    for m in re.finditer(r"\\ref\{(" + prefix + r"[^}]+)\}", body):
        if m.group(1) not in first: first.append(m.group(1))
    if first != float_order:
        P.append(f"{kind} atif sirasi numaralarla uyusmuyor: ilk atif {first} / kaynak sirasi {float_order}")
    for lab in float_order:
        pos_ref = body.find("\\ref{" + lab + "}")
        pos_float = body.find("\\label{" + lab + "}")
        if pos_ref == -1: P.append(f"{lab}: metinde atif yok")
        elif pos_ref > pos_float + 2000: P.append(f"{lab}: ilk atif float'tan cok sonra")
# 2c. R^2 tek gosterim
if "R\\textsuperscript{2}" in body: P.append("R\\textsuperscript{2} kaldi; \\Rkare kullanin")

# 3. denge
t = re.sub(r"\\[{}%$&#_]", "", body)
if t.count("{") != t.count("}"): P.append(f"parantez dengesiz: {t.count('{')} / {t.count('}')}")
stack = []
for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", body):
    if m.group(1) == "begin": stack.append(m.group(2))
    elif not stack or stack.pop() != m.group(2): P.append(f"ortam uyumsuz: {m.group(2)}")
if stack: P.append(f"kapanmamis ortam: {stack}")

# 4. Unicode
ok = set("çÇğĞıİöÖşŞüÜâÂîÎûÛ–")
bad = sorted({c for c in body if ord(c) > 127 and c not in ok})
if bad: P.append(f"main.tex riskli karakterler: {[hex(ord(c)) + ' ' + c for c in bad]}")
bad = sorted({c for c in bib if ord(c) > 127})
if bad: P.append(f"references.bib ASCII disi karakterler: {bad}")

# 5. IEEEtran uyumu
for pkg in ["geometry", "fancyhdr", "titlesec", "setspace", "biblatex", "natbib", "times", "mathptmx", "caption", "subfigure"]:
    if re.search(r"\\usepackage(\[[^\]]*\])?\{[^}]*\b" + pkg + r"\b", body):
        P.append(f"IEEEtran ile onerilmeyen paket: {pkg}")
if not re.search(r"\\documentclass\[conference\]\{IEEEtran\}", body): P.append("documentclass conference degil")
for s in re.findall(r"\\section\{([^}]+)\}", body):
    if re.search(r"[a-zçğıöşü]", s): P.append(f"small caps basliginda kucuk harf (i/İ riski): {s}")

# 6. sayilar
BS = chr(92)  # ters bolu
def num_in_tex(value):
    return BS + "num{" + str(value) + "}" in body
expected = {  # ozgun notebook ciktisi
    "19967.905": None, "138204.826": None, "0.066": None,
    "20349.449": None, "135226.566": None, "0.105": None,
}
m, r = res["metrics"], res["residuals"]
lr, rf = m["Linear Regression"], m["Random Forest"]
derived = {
    f"{lr['all']['MAE']:.3f}": "LR MAE (yeniden)", f"{rf['all']['MAE']:.3f}": "RF MAE (yeniden)",
    f"{rf['all']['RMSE']:.3f}": "RF RMSE (yeniden)",
    f"{lr['excl_over_1M']['R2']:.3f}": "LR R2 haric", f"{rf['excl_over_1M']['R2']:.3f}": "RF R2 haric",
    f"{lr['all']['MAE']:.0f}": "LR MAE tum", f"{lr['excl_over_1M']['MAE']:.0f}": "LR MAE haric",
    f"{rf['all']['MAE']:.0f}": "RF MAE tum", f"{rf['excl_over_1M']['MAE']:.0f}": "RF MAE haric",
    f"{lr['all']['RMSE']:.0f}": "LR RMSE tum", f"{lr['excl_over_1M']['RMSE']:.0f}": "LR RMSE haric",
    f"{rf['all']['RMSE']:.0f}": "RF RMSE tum", f"{rf['excl_over_1M']['RMSE']:.0f}": "RF RMSE haric",
    f"{lr['all']['MdAE']:.0f}": "LR MdAE tum", f"{lr['excl_over_1M']['MdAE']:.0f}": "LR MdAE haric",
    f"{rf['all']['MdAE']:.0f}": "RF MdAE tum", f"{rf['excl_over_1M']['MdAE']:.0f}": "RF MdAE haric",
    f"{r['Linear Regression']['log_mean']:.3f}": "LR log ort", f"{r['Random Forest']['log_mean']:.3f}": "RF log ort",
    f"{r['Linear Regression']['log_std']:.3f}": "LR log std", f"{r['Random Forest']['log_std']:.3f}": "RF log std",
    f"{r['Linear Regression']['usd_mean']:.0f}": "LR usd ort", f"{r['Random Forest']['usd_mean']:.0f}": "RF usd ort",
    f"{r['Linear Regression']['usd_median']:.0f}": "LR usd medyan", f"{r['Random Forest']['usd_median']:.0f}": "RF usd medyan",
}
perm_usd = {d["feature"]: d["mean"] for d in res["perm"]["neg_mean_absolute_error"]}
derived[f"{perm_usd['brand']:.0f}"] = "perm brand USD"
derived[f"{perm_usd['model_year']:.0f}"] = "perm model_year USD"
for v in expected:
    if not num_in_tex(v): P.append(f"ozgun deger metinde yok: {v}")
for v, name in derived.items():
    if not num_in_tex(v): P.append(f"ek analiz degeri metinde yok/uyusmuyor: {name} = {v}")
pct = {"95,4": lr["sse_share_top3"], "95,5": rf["sse_share_top3"],
       "54,1": r["Linear Regression"]["within_25pct"], "52,2": r["Random Forest"]["within_25pct"]}
for s, v in pct.items():
    if f"{v*100:.1f}".replace(".", ",") != s or f"\\%{s}" not in body: P.append(f"yuzde uyusmuyor: {s} vs {v*100:.2f}")
# Tablo IV tahminleri
# (additional.py'nin urettigi resid_*.npy dosyalari varsa: [gercek, tahmin] sutunlari)
for ad, f in [("LR", "resid_Linear.npy"), ("RF", "resid_Random.npy")]:
    fp = root / "scripts" / f
    if not fp.exists():
        print(f"  not: {f} yok, Tablo IV tahminleri kontrol edilmedi (once additional.py calistirin)"); continue
    import numpy as np
    a = np.load(fp)
    for gercek, tahmin in a[a[:, 0] > 1e6]:
        if not num_in_tex(f"{gercek:.0f}") or not num_in_tex(f"{tahmin:.0f}"):
            P.append(f"Tablo IV uyusmuyor: {ad} gercek={gercek:.0f} tahmin={tahmin:.0f}")

# 7. kelime sayisi (yaklasik)
txt = re.sub(r"\\begin\{(table\*?|figure\*?)\}.*?\\end\{\1\}", " ", body, flags=re.S)
txt = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", txt)
words = len(re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü0-9][\w'’.,-]*", txt))

print(f"labels={len(labels)} refs={len(refs)} cites={len(cites)}/{len(keys)} bib | yaklasik kelime={words}")
print("atif almayan kaynaklar:", uncited)
print("PROBLEMLER:" if P else "Problem bulunamadi.")
for p in P: print("  -", p)
sys.exit(1 if P else 0)
