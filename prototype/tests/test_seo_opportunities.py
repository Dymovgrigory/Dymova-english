"""SEO regression test, runnable from a normal repository checkout."""
import json, os, re, sys, unittest
from pathlib import Path
from html.parser import HTMLParser
SOURCE=Path(os.environ.get("FOX_PROTOTYPE",Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(SOURCE))
import build_static_site as build
import blog_check
import seo_opportunities
import seo_online_links
class Head(HTMLParser):
    def __init__(self): super().__init__(); self.in_title=False;self.title="";self.desc=[];self.canon=[];self.robots=[]
    def handle_starttag(self,t,a):
        a=dict(a)
        if t=="title":self.in_title=True
        if t=="meta" and a.get("name")=="description":self.desc.append(a.get("content"))
        if t=="meta" and a.get("name")=="robots":self.robots.append(a.get("content"))
        if t=="link" and a.get("rel")=="canonical":self.canon.append(a.get("href"))
    def handle_endtag(self,t):
        if t=="title":self.in_title=False
    def handle_data(self,t):
        if self.in_title:self.title+=t
class TestSEOOpportunities(unittest.TestCase):
    def test_five_known_routes_and_metadata(self):
        routes={
            "blog-vpr-po-anglijskomu-4-klass",
            "blog-vremena-dlya-shkolnikov",
            "blog-present-simple-detyam",
            "blog-transkripciya-dlya-detej",
            "spotlight-5-klass",
        }
        self.assertEqual(set(seo_opportunities.PAGES),routes)
        metas=json.loads((Path(__file__).resolve().parents[1]/"seo_meta_live.json").read_text())
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        for route,(anchor,addition) in seo_opportunities.PAGES.items():
            self.assertIn(route,aliases)
            content=build.read(aliases[route]);new=seo_opportunities.inject(route,content)
            self.assertEqual(new.replace(anchor+"\n"+addition,anchor,1),content)
            self.assertEqual(seo_opportunities.inject(route,new),new)
            for href in re.findall(r'href="/([^"]+)"',addition): self.assertIn(href,aliases)
            meta=metas[route]
            self.assertTrue(25<len(meta["title"])<=70 and 70<len(meta["description"])<=165)
            final=build.wrap_page(route,blog_check.inject(route,new),build.read("block_shapka.html"),build.read("block_footer.html"),meta,False)
            p=Head();p.feed(final)
            self.assertEqual(p.title,meta["title"]);self.assertEqual(p.desc,[meta["description"]])
            self.assertEqual(p.canon,[build.SITE+"/"+route]);self.assertEqual(p.robots,["index,follow"])
        self.assertEqual(len({metas[r]["title"] for r in routes}),5)
        self.assertEqual(len({metas[r]["description"] for r in routes}),5)
    def test_failure_closed_when_anchor_changed(self):
        route=next(iter(seo_opportunities.PAGES));anchor,_=seo_opportunities.PAGES[route]
        with self.assertRaises(ValueError):seo_opportunities.inject(route,"missing anchor")
        with self.assertRaises(ValueError):seo_opportunities.inject(route,anchor+anchor)
class TestOnlineLinks(unittest.TestCase):
    def test_five_routes_and_contextual_links(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        self.assertEqual(set(seo_online_links.PAGES), {
            "blog-vpr-po-anglijskomu-4-klass", "blog-present-simple-detyam",
            "spotlight-5-klass", "blog-kak-prohodit-urok-onlajn", "online-zanyatiya"})
        for alias,(anchor,addition) in seo_online_links.PAGES.items():
            source=seo_opportunities.inject(alias,build.read(aliases[alias]))
            output=seo_online_links.inject(alias,source)
            self.assertEqual(output.count(addition),1)
            self.assertEqual(output.replace(anchor+"\n"+addition,anchor,1),source)
            self.assertEqual(seo_online_links.inject(alias,output),output)
            for href in re.findall(r'href="/([^"]+)"',addition):
                self.assertIn(href,aliases)
            self.assertNotIn("http",addition)
            self.assertNotIn("data-fxb-zayavka",addition)
    def test_guard_missing_or_duplicate_anchor(self):
        for alias,(anchor,addition) in seo_online_links.PAGES.items():
            with self.assertRaises(ValueError): seo_online_links.inject(alias,"missing")
            with self.assertRaises(ValueError): seo_online_links.inject(alias,anchor+anchor)
            with self.assertRaises(ValueError): seo_online_links.inject(alias,addition+addition)
        self.assertEqual(seo_online_links.inject("other","unchanged"),"unchanged")
if __name__=="__main__":unittest.main()
