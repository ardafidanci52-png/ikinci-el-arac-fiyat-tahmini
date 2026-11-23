"""LaTeX kaynaklari icin statik kontrol (derleme yerine gecmez).

Kontroller: dosya yollari (\\input, \\includegraphics, \\lstinputlisting, \\addbibresource),
\\label/\\ref eslesmesi, \\cite anahtarlari, sussu parantez dengesi, begin/end dengesi,
pdfLaTeX icin riskli Unicode karakterler, \\eksik isaretleri.
Kullanim: python check_latex.py  (final_rapor klasorunun icindeki scripts/ klasorunden)
"""
import re, pathlib, collections, sys

root = pathlib.Path(__file__).resolve().parent.parent
tex_files = sorted(root.rglob("*.tex"))
problems = []

def strip_comments(s):
    return re.sub(r"(?<!\\)%.*", "", s)

texts = {f: strip_comments(f.read_text(encoding="utf-8")) for f in tex_files}
alltext = "\n".join(texts.values())

# --- dosya yollari ---
for f, s in texts.items():
    for m in re.finditer(r"\\input\{([^}]+)\}", s):
        p = root / (m.group(1) + ("" if m.group(1).endswith(".tex") else ".tex"))
        if not p.exists(): problems.append(f"{f.name}: missing \\input {m.group(1)}")
    for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", s):
        if not (root / "figures" / m.group(1)).exists():
            problems.append(f"{f.name}: missing figure {m.group(1)}")
    for m in re.finditer(r"\\lstinputlisting(?:\[[^\]]*\])?\{([^}]+)\}", s):
        if not (root / m.group(1)).exists(): problems.append(f"{f.name}: missing listing {m.group(1)}")
    for m in re.finditer(r"\\addbibresource\{([^}]+)\}", s):
        if not (root / m.group(1)).exists(): problems.append(f"{f.name}: missing bib {m.group(1)}")

# --- label / ref ---
labels = re.findall(r"\\label\{([^}]+)\}", alltext)
labels += re.findall(r"label=\{?([a-z]+:[^,}\]]+)", alltext)  # lstinputlisting label=
dup = [k for k, v in collections.Counter(labels).items() if v > 1]
if dup: problems.append(f"duplicate labels: {dup}")
refs = re.findall(r"\\(?:ref|sekref|tabref|bolref|ekref|denkref|pageref)\{([^}]+)\}", alltext)
for r in sorted(set(refs) - set(labels) - {"#1"}): problems.append(f"undefined ref: {r}")
unused = sorted(set(labels) - set(refs))

# --- citations ---
bib = (root / "references.bib").read_text(encoding="utf-8")
keys = set(re.findall(r"@\w+\{([^,]+),", bib))
cites = set()
for m in re.finditer(r"\\(?:parencite|textcite|cite|citeauthor|citeyear)\{([^}]+)\}", alltext):
    cites.update(k.strip() for k in m.group(1).split(","))
for c in sorted(cites - keys): problems.append(f"undefined citation: {c}")
uncited = sorted(keys - cites)

# --- brace and environment balance ---
for f, s in texts.items():
    t = re.sub(r"\\[{}%$&#_]", "", s)
    if t.count("{") != t.count("}"):
        problems.append(f"{f.name}: brace imbalance {{={t.count('{')} }}={t.count('}')}")
    stack = []
    for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", s):
        if m.group(1) == "begin": stack.append(m.group(2))
        else:
            if not stack or stack[-1] != m.group(2):
                problems.append(f"{f.name}: env mismatch at \\end{{{m.group(2)}}} (open: {stack[-1:]} )")
            else: stack.pop()
    if stack: problems.append(f"{f.name}: unclosed envs {stack}")

# --- unicode safety for pdfLaTeX (T1 + utf8) ---
ok = set("çÇğĞıİöÖşŞüÜâÂîÎûÛéÉ–")  # – : utf8 inputenc -> 	extendash
for f, s in texts.items():
    if f.parent.name == "code": continue
    bad = sorted({c for c in s if ord(c) > 127 and c not in ok})
    if bad: problems.append(f"{f.name}: non-Turkish non-ASCII chars {[hex(ord(c)) + ' ' + c for c in bad]}")
for f in sorted((root / "code").glob("*.py")):
    s = f.read_text(encoding="utf-8")
    bad = sorted({c for c in s if ord(c) > 127 and c not in set("çÇğĞıİöÖşŞüÜ–")})
    if bad: problems.append(f"code/{f.name}: chars without literate mapping {bad}")
bad_bib = sorted({c for c in bib if ord(c) > 127 and c not in ok})
if bad_bib: problems.append(f"references.bib: non-ASCII {bad_bib}")

# --- unescaped specials in text (rough) ---
for f, s in texts.items():
    for i, line in enumerate(s.splitlines(), 1):
        if re.search(r"(?<![\\])[&]", line) and not re.search(r"tabular|\\\\|&\s|\s&", line):
            problems.append(f"{f.name}:{i}: suspicious & : {line.strip()[:60]}")

eksik = collections.Counter()
for f, s in texts.items():
    n = len(re.findall(r"\\eksik\{", s))
    if n and f.name != "style.tex": eksik[str(f.relative_to(root))] = n

print("tex files:", len(tex_files), "| labels:", len(labels), "| refs:", len(set(refs)),
      "| citations:", len(cites), "/", len(keys), "bib keys")
print("uncited bib entries:", uncited)
print("labels never referenced:", unused)
print("\\eksik markers:", dict(eksik))
print("\nPROBLEMS:" if problems else "\nNo problems found.")
for p in problems: print("  -", p)
sys.exit(1 if problems else 0)
