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

# Report date fingerprints from the exact final build, not from the checkout.
# Missing dates remain valid for deliberately unreviewed content; a published
# date, however, must be supported by the corresponding reviewed fingerprint.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from datetime import date
from seo_lastmod import load_manifest, lastmod_for, signature
manifest = load_manifest(Path(__file__).resolve().parents[1] / "seo_lastmod.json")
for alias, row in manifest.items():
    if not re.fullmatch(r"[0-9a-f]{64}", row.get("fingerprint", "")):
        raise SystemExit(f"Malformed reviewed SHA-256 fingerprint: {alias}")
entries = ET.parse(p / "sitemap.xml").findall("{*}url")
dated = 0
for entry in entries:
    alias = urlsplit(entry.findtext("{*}loc")).path.strip("/") or "index"
    page = p / ("index.html" if alias == "index" else alias + "/index.html")
    rendered = page.read_text(encoding="utf-8")
    expected_date = lastmod_for(manifest, alias, rendered)
    actual_date = entry.findtext("{*}lastmod")
    if expected_date != actual_date:
        raise SystemExit(f"Sitemap date disagrees with final rendered page: {alias}; expected {expected_date}, got {actual_date}")
    if actual_date:
        dated += 1
    elif alias in manifest:
        row = manifest[alias]
        built_fingerprint = signature(rendered)
        raw_date = row.get("lastmod")
        print(f"Review date omitted for {alias}: built fingerprint {built_fingerprint}, reviewed {row.get('fingerprint')}, raw date {raw_date!r}")
        if row.get("fingerprint") == built_fingerprint:
            try:
                reviewed_date = date.fromisoformat(raw_date).isoformat()
            except (ValueError, KeyError, TypeError) as exc:
                print(f"Invalid reviewed date for {alias}: {type(exc).__name__}")
            else:
                raise SystemExit(f"Matching reviewed content has valid date {reviewed_date}, but sitemap omitted it: {alias}")
print(f"Verified {dated}/{len(entries)} factual sitemap dates against final rendered pages")
