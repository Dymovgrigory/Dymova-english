"""Keep factual sitemap modification dates, independent of clone/checkout time."""
from datetime import date
import hashlib, json, re
from html.parser import HTMLParser
from pathlib import Path
import xml.etree.ElementTree as ET
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
class Content(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sections=0; self.title=False; self.script=False; self.hidden=0
        self.text=[]; self.meta=[]; self.js=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ("main","section"): self.sections+=1
        if tag=="title": self.title=True
        if tag in ("script","style","noscript"): self.hidden+=1
        if tag=="script": self.script=True
        if tag=="meta" and a.get("name","").lower()=="description": self.meta.append(a.get("content",""))
        if tag=="link" and "canonical" in a.get("rel","").lower().split(): self.meta.append(a.get("href",""))
    def handle_endtag(self,tag):
        if tag in ("main","section") and self.sections: self.sections-=1
        if tag=="title": self.title=False
        if tag in ("script","style","noscript") and self.hidden: self.hidden-=1
        if tag=="script": self.script=False
    def handle_data(self,txt):
        if (self.sections and not self.hidden) or self.title: self.text.append(txt)
        if self.script and re.search(r'FXB_(?:TEST|GOTOV|FORMAT)_QUESTIONS',txt): self.js.append(txt)
def signature(html):
    p=Content(); p.feed(html)
    data=[" ".join(" ".join(p.text).split()),p.meta,p.js]
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
def load_manifest(path):
    try: return json.loads(Path(path).read_text())
    except FileNotFoundError: return {}
def lastmod_for(manifest,alias,html):
    row=manifest.get(alias,{})
    if row.get("fingerprint") != signature(html): return None
    try: return date.fromisoformat(row["lastmod"]).isoformat()
    except (ValueError,KeyError,TypeError): return None
def bootstrap(build,sitemap=None):
    """Use dates from a verified live sitemap and its matching HTML capture."""
    build=Path(build)
    dates={}
    for u in ET.parse(sitemap or build/"sitemap.xml").findall(NS+"url"):
        from urllib.parse import urlsplit
        loc=u.findtext(NS+"loc")
        alias=urlsplit(loc).path.strip("/") or "index"
        html=build/("index.html" if alias=="index" else alias+"/index.html")
        if html.is_file() and u.findtext(NS+"lastmod"):
            stamp=date.fromisoformat(u.findtext(NS+"lastmod")).isoformat()
            dates[alias]={"fingerprint":signature(html.read_text()),"lastmod":stamp}
    return dates
def refresh_reviewed(build, manifest, aliases, stamp):
    """Explicitly record reviewed substantive changes from a checked build."""
    checked = date.fromisoformat(stamp)
    if checked > date.today():
        raise ValueError("Future lastmod is not a factual modification date")
    build=Path(build)
    from urllib.parse import urlsplit
    known={urlsplit(u.findtext(NS+"loc")).path.strip("/") or "index"
           for u in ET.parse(build/"sitemap.xml").findall(NS+"url")}
    updated=dict(manifest)
    for alias in aliases:
        if alias not in known: raise ValueError("Not in sitemap: "+alias)
        html=build/("index.html" if alias=="index" else alias+"/index.html")
        if not html.is_file(): raise ValueError("Missing rendered page: "+alias)
        updated[alias]={"fingerprint":signature(html.read_text()),"lastmod":checked.isoformat()}
    return updated
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("capture",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--reviewed",nargs="+",help="Explicit aliases to update in existing manifest")
    p.add_argument("--date",help="Verified substantive update date YYYY-MM-DD")
    args=p.parse_args()
    if args.reviewed and not args.date: p.error("--reviewed requires --date")
    if args.date and not args.reviewed: p.error("--date requires --reviewed")
    result=refresh_reviewed(args.capture,load_manifest(args.output),args.reviewed,args.date) if args.reviewed else bootstrap(args.capture)
    args.output.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
