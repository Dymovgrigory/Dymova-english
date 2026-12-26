"""Content, discoverability and no-JS exercise regressions for the new lessons."""
import json
import re
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

PROTOTYPE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROTOTYPE))
import parent_lessons as L

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.canonicals, self.descriptions, self.robots = [], [], [], []
        self.h1, self.details = 0, 0
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag == "a": self.links.append(a.get("href", ""))
        if tag == "h1": self.h1 += 1
        if tag == "details": self.details += 1
        if tag == "link" and a.get("rel") == "canonical": self.canonicals.append(a.get("href"))
        if tag == "meta" and a.get("name") == "description": self.descriptions.append(a.get("content"))
        if tag == "meta" and a.get("name") == "robots": self.robots.append(a.get("content", ""))

def parsed(html):
    result=Page()
    result.feed(html)
    return result

def read(path): return path.read_text(encoding="utf-8")
def schemas(html): return [json.loads(s) for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]

class SourceTests(unittest.TestCase):
    def test_series_has_10_unique_complete_articles(self):
        self.assertEqual(len(L.POSTS), 10)
        self.assertEqual(len(set(L.ALIASES)), 10)
        self.assertEqual(len(set(L.TITLES.values())), 10)
        for p in L.POSTS:
            with self.subTest(alias=p["alias"]):
                body=" ".join(str(v) for _,v in p["body"])
                self.assertGreaterEqual(len(body.split()), 300)
                self.assertGreaterEqual(sum(k=="h2" for k,_ in p["body"]), 5)
                self.assertIn("Первый онлайн-урок бесплатный.",body)
                self.assertEqual(len(p["faq"]),3)
                self.assertEqual(body.count("<summary>"),4)
                self.assertEqual(body.count("<strong>Ответ:</strong>"),4)
                self.assertGreaterEqual(body.count('class="fox-lesson-example"'),4)
    def test_fragments_and_feed_and_metadata(self):
        feed=parsed(read(PROTOTYPE/"page_blog.html"))
        metadata=json.loads(read(PROTOTYPE/"seo_meta_live.json"))
        self.assertEqual([link for link in feed.links if link.lstrip("/") in L.ALIASES], ["/"+a for a in L.ALIASES])
        for filename,alias in L.FILES.items():
            with self.subTest(alias=alias):
                html=read(PROTOTYPE/filename)
                p=parsed(html)
                self.assertEqual(p.h1,1)
                self.assertIn('class="foxi-hub-v2 foxi-article-v2"',html)
                self.assertEqual(html.count('<!--FXB-ZAYAVKA-START-->'),1)
                self.assertEqual(html.count('<!--FXB-ZAYAVKA-END-->'),1)
                self.assertEqual(html.count("<strong>Ответ:</strong>"),4)
                self.assertEqual(html.count('class="fox-lesson-practice"'),1)
                self.assertIn("/online-zanyatiya",p.links)
                self.assertIn("Попробуйте живой онлайн-урок бесплатно",html)
                article=next(s for s in schemas(html) if s["@type"]=="Article")
                self.assertEqual(article["headline"],L.TITLES[alias])
                self.assertEqual(article["datePublished"],L.DATE)
                self.assertEqual(article["mainEntityOfPage"]["url"],"https://dymova-english.ru/"+alias)
                self.assertEqual(metadata[alias]["title"],L.TITLES[alias])
                self.assertGreater(len(metadata[alias]["description"]),70)

def verify_build(root):
    urlset=ET.parse(root/"sitemap.xml")
    locations={urlsplit(n.text).path for n in urlset.findall(".//{*}loc")}
    feed=parsed(read(root/"blog/index.html"))
    for alias in L.ALIASES:
        url="/"+alias
        assert url in locations, alias
        assert feed.links.count(url)==1, alias
        html=read(root/alias/"index.html")
        page=parsed(html)
        assert page.h1==1, alias
        assert page.canonicals==["https://dymova-english.ru"+url], alias
        assert len(page.descriptions)==1 and len(page.descriptions[0])>70, alias
        assert not any("noindex" in r.lower() for r in page.robots), alias
        assert html.count("<strong>Ответ:</strong>")==4, alias
        assert "/online-zanyatiya" in page.links, alias
        # Explicit related links, not navigation to unrelated historical pages.
        for title, target in next(p for p in L.POSTS if p["alias"]==alias)["related"]:
            assert target in page.links, (alias,target)
            assert target in locations, (alias,target)
        assert "Первый онлайн-урок" in html, alias
    feed_xml=ET.parse(root/"feed_fresh.xml")
    for item in feed_xml.findall("./channel/item"):
        alias=urlsplit(item.findtext("link")).path.strip("/")
        if alias in L.ALIASES:
            content=item.findtext("{http://news.yandex.ru}full-text")
            assert content and content.count("Ответ:")==4 and "Коротко:" in content, alias
            assert "#fxb-page" not in content, alias
    print("10 indexed canonical article routes; blog feed and all related links verified; 40 answer controls")

if __name__ == "__main__":
    if len(sys.argv)>1: verify_build(Path(sys.argv[1]))
    else: unittest.main()
