"""Iki results.json dosyasini sayisal tolerans ile karsilastirir.

Rastgele Orman n_jobs=-1 ile paralel calistigi icin toplama sirasi degisebilir;
bu nedenle tekrarlarda ~1e-12 duzeyinde kayan nokta farklari beklenir.
Mutlak tolerans 1e-8: sifir olmasi gereken degerler (or. clean_title onemi) ~1e-12 cikabilir.
Kullanim: python compare_results.py a.json b.json [rtol]
"""
import sys, json, math

a, b = (json.load(open(p)) for p in sys.argv[1:3])
rtol = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-9
worst = [0.0, ""]

def walk(x, y, path):
    if isinstance(x, dict):
        assert set(x) == set(y), f"anahtarlar farkli: {path}"
        for k in x: walk(x[k], y[k], f"{path}.{k}")
    elif isinstance(x, list):
        assert len(x) == len(y), f"liste uzunlugu farkli: {path}"
        for i, (u, v) in enumerate(zip(x, y)): walk(u, v, f"{path}[{i}]")
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        big = max(abs(x), abs(y))
        d = abs(x - y) / big if (x != y and big > 1e-8) else 0.0
        if d > worst[0]: worst[:] = [d, path]
        assert math.isclose(x, y, rel_tol=rtol, abs_tol=1e-8), f"{path}: {x} != {y}"
    else:
        assert x == y, f"{path}: {x!r} != {y!r}"

walk(a, b, "")
print(f"OK: tum degerler rtol={rtol:g} icinde esit. En buyuk goreli fark: {worst[0]:.2e} ({worst[1] or '-'})")
