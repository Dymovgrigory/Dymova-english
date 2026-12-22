"""Fail before deployment if an existing public URL would disappear."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
import re

p=Path(sys.argv[1])
expected=set(Path(__file__).with_name("public-url-baseline.txt").read_text().splitlines())
actual={urlsplit(e.text).path.rstrip("/") or "/" for e in ET.parse(p/"sitemap.xml").findall(".//{*}loc")}
missing=expected-actual
if missing:
    raise SystemExit(f"Missing {len(missing)} production URLs: {sorted(missing)[:20]}")
former=re.compile(r"\b(?:кальченко|прокудин[а-яё]*|kalchenko|prokudina)\b",re.I)
for f in p.rglob("*"):
    if not f.is_file(): continue
    if former.search(f.name) or (f.suffix.lower() in {".html",".json",".xml",".js",".txt",".css"} and former.search(f.read_text(errors="replace"))):
        raise SystemExit(f"Former teacher reference in public output: {f.relative_to(p)}")
print(f"Verified {len(expected)} baseline URLs, {len(actual)} current URLs")
