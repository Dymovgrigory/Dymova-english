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
import seo_online_events
import seo_diagnostic_bridge
import tempfile, subprocess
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
    def test_present_simple_practice_replaces_old_quiz(self):
        import present_simple_practice as ps
        alias = "blog-present-simple-detyam"
        raw = build.read("page_blog_present_simple_detyam.html")
        source = seo_online_links.inject(alias, seo_opportunities.inject(alias, raw))
        result = blog_check.inject(alias, source)
        self.assertEqual(result.count('class="fxb-chk"'), 1)
        self.assertEqual(result.count('data-ps-step data-explanation='), 6)
        self.assertEqual(result.count('data-correct="true"'), 6)
        self.assertEqual([x[1][x[2]] for x in ps.QUESTIONS],
                         ["watches", "Does … work", "don't like", "cries", "has", "doesn't go"])
        self.assertIn('data-ps-fallback', result)
        self.assertIn('ym-hide-content" data-ps-practice', result)
        self.assertIn("window.FXBConsent.get()", ps.SCRIPT)
        self.assertNotIn("data-fxb-window", ps.SCRIPT)
        self.assertNotIn("fetch(", ps.SCRIPT)
        self.assertNotIn("localStorage", ps.SCRIPT)
        self.assertIn('href="/online-zanyatiya"', ps.render())
        self.assertEqual(blog_check.inject(alias, result), result)
        self.assertNotIn('data-ps-practice', blog_check.inject(
            "blog-present-simple-dlya-roditelej", build.read("page_blog_present_simple_dlya_roditelej.html")))
        with self.assertRaises(ValueError):
            ps.enhance("missing source")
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
    def test_parent_online_links_reuse_existing_ctas(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        expected={
            "blog-present-simple-dlya-roditelej":3,
            "blog-domashka-po-anglijskomu-roditel-bez-yazyka":1,
            "blog-frazy-na-anglijskom-dlya-detej":3,
            "blog-transkripciya-dlya-detej":3,
        }
        for alias,count in expected.items():
            source=build.read(aliases[alias])
            result=seo_online_links.inject(alias,source)
            self.assertEqual(result.count('href="/online-zanyatiya"'),source.count('href="/online-zanyatiya"'))
            self.assertEqual(len(re.findall(r'<a [^>]*data-seo-online="parent-[^"]+"[^>]*href="/online-zanyatiya"',result)),count)
            self.assertIn("Первый онлайн-урок бесплатно" if count==3 else "Онлайн-занятия: первый урок бесплатно", result)
            self.assertEqual(seo_online_links.inject(alias,result),result)
            self.assertEqual(seo_online_events.snippet(alias),seo_online_events.SCRIPT)
            # Preserve form fields, routing, and all original destinations.
            self.assertEqual(re.findall(r'\b(?:href|data-fxb-subject|data-fxb-window|name)="[^"]+"',source),
                             re.findall(r'\b(?:href|data-fxb-subject|data-fxb-window|name)="[^"]+"',result))
            self.assertEqual(source.count(seo_online_events.MODAL),result.count(seo_online_events.MODAL))
            with self.assertRaises(ValueError):seo_online_links.inject(alias,"missing reviewed link")
        self.assertEqual(seo_online_events.snippet("kontakty"),"")
    def test_test_result_option_preserves_quiz_and_diagnostic(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        source=build.read(aliases["test-uroven"])
        output=seo_online_links.inject("test-uroven",source)
        for old,new in seo_online_links.TEST_LINKS:
            self.assertEqual(output.count(new),1)
            output=output.replace(new,old,1)
        self.assertEqual(output,source)
        result=seo_online_links.inject("test-uroven",source)
        self.assertEqual(seo_online_links.inject("test-uroven",result),result)
        self.assertEqual(result.count('href="/online-zanyatiya"'),source.count('href="/online-zanyatiya"')+1)
        self.assertEqual(seo_online_events.snippet("test-uroven"),seo_online_events.SCRIPT)
        with self.assertRaises(ValueError):seo_online_links.inject("test-uroven","missing")
    def test_guard_missing_or_duplicate_anchor(self):
        for alias,(anchor,addition) in seo_online_links.PAGES.items():
            with self.assertRaises(ValueError): seo_online_links.inject(alias,"missing")
            with self.assertRaises(ValueError): seo_online_links.inject(alias,anchor+anchor)
            with self.assertRaises(ValueError): seo_online_links.inject(alias,addition+addition)
        self.assertEqual(seo_online_links.inject("other","unchanged"),"unchanged")
class TestOnlineLessonGuide(unittest.TestCase):
    def test_examples_are_scoped_and_form_is_unchanged(self):
        import online_lesson_guide as guide
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        raw=build.read(aliases[guide.ALIAS])
        updated=guide.inject(guide.ALIAS,raw)
        self.assertEqual(guide.inject(guide.ALIAS,updated),updated)
        self.assertEqual(guide.inject("online-zanyatiya",raw),raw)
        for stamp in ("0–10 минут","10–25 минут","25–45 минут","45–60 минут"):
            self.assertEqual(updated.count(stamp),1)
        self.assertEqual(updated.count('href="#read-plan"'),1)
        self.assertIn('href="/probnoe-zanyatie">запишитесь на первое бесплатное пробное онлайн-занятие',updated)
        start='id="fxb-zayavka-modal"'
        self.assertEqual(raw[raw.index(start):],updated[updated.index(start):])
        self.assertIn("план конкретного занятия может отличаться",updated)

class TestOnlineTimeConverter(unittest.TestCase):
    def test_zone_converter_and_scoped_copy(self):
        import online_time_converter as tz
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        raw=build.read(aliases[tz.ALIAS])
        result=tz.inject(tz.ALIAS,raw)
        self.assertEqual(tz.inject(tz.ALIAS,result),result)
        self.assertEqual(raw[raw.index(seo_online_events.MODAL):],result[result.index(seo_online_events.MODAL):])
        self.assertEqual(len(tz.ZONES),11)
        for old,new,count in tz.COPY:
            self.assertNotIn(old,result)
            self.assertEqual(result.count(new),count)
        hub=build.read(aliases["online-zanyatiya"])
        updated=tz.inject("online-zanyatiya",hub)
        self.assertEqual(updated.count('/blog-onlajn-anglijskij-chasovye-poyasa#online-time-tool'),1)
        self.assertEqual(tz.inject("kontakty","unchanged"),"unchanged")
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"widget.html";f.write_text(tz.render())
            subprocess.run(["node",str(SOURCE/"tests/test_time_converter.cjs"),str(f)],check=True)
class TestFreeOnlineTrial(unittest.TestCase):
    def test_fixed_trial_cta_and_separate_diagnosis(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        subject='data-fxb-subject="Первое бесплатное пробное занятие онлайн"'
        cities=("moskva","sankt-peterburg","novosibirsk","ekaterinburg",
                "kazan","nizhnij-novgorod","chelyabinsk","samara","omsk","rostov-na-donu")
        active=(seo_online_events.ONLINE-{"podderzhivayushchie-online"}) | {"geo/"+c for c in cities}
        for alias in active:
            page=build.read(aliases[alias])
            self.assertEqual(page.count(subject),3 if alias=="online-zanyatiya" else (2 if "foxi-hub-v2" in page else 1),alias)
            self.assertIn("Записаться на первый бесплатный пробный онлайн-урок",page,alias)
            self.assertNotRegex(page,r"1[ \u00a0]?125\s*₽",alias)
        # Seasonal summer program has an offer, but no promise to reserve a slot now.
        summer=build.read(aliases["podderzhivayushchie-online"])
        self.assertIn("Первое пробное онлайн-занятие",summer)
        self.assertNotRegex(summer,r"1[ \u00a0]?125\s*₽")
        self.assertNotIn(subject,summer)
        hub=build.read(aliases["online-zanyatiya"])
        self.assertIn('data-fxb-subject="Онлайн-школа: диагностика (хаб)"',hub)
        self.assertIn("9 000 ₽",hub)
    def test_number_hub_reference_matches_all_101_number_pages(self):
        import json
        import pages_wave35 as numbers
        from pathlib import Path
        raw=build.read("page_blog_schot_na_anglijskom.html")
        heading, lead, (kind, markup)=numbers._hub_items()
        self.assertEqual(kind,"html")
        self.assertEqual(raw.count(markup),1)
        self.assertLess(raw.index(heading[1]),raw.index("Числа от 1 до 12"))
        self.assertNotIn('class="fxb-numgrid"',raw)
        self.assertEqual(re.findall(r'data-fxb-number="(\d+)"',markup),list(map(str,range(101))))
        self.assertEqual(re.findall(r'href="/chisla/(\d+)"',markup),list(map(str,range(101))))
        self.assertEqual(markup.count("<details"),6)
        self.assertEqual(markup.count("<details open>"),1)
        self.assertEqual(markup.count('scope="col"'),18)
        self.assertNotIn("<script",markup)
        for n in range(101):
            row=re.search(rf'<tr data-fxb-number="{n}">(.*?)</tr>',markup).group(1)
            self.assertIn(f'<th scope="row">{n}</th>',row)
            self.assertIn(f'lang="en">{numbers.word(n)}</a>',row)
            self.assertIn(f'[{numbers.ipa(n)}]',row)
        self.assertEqual(numbers.word(40),"forty")
        self.assertEqual(numbers.word(99),"ninety-nine")
        self.assertEqual(numbers.ipa(100),"wʌn ˈhʌndrəd")
        meta=json.loads((Path(build.DIR)/"seo_meta_live.json").read_text())["blog-schot-na-anglijskom"]
        self.assertIn("таблица с транскрипцией",meta["title"])
        self.assertIn("каждого числа",meta["description"])
        source_map={"page_blog_schot_na_anglijskom.html":{"body":[("p","intro"),("h2","first"),("p","tex"),("h2","last")]},
                    "page_blog_mne_10_let_na_anglijskom.html":{"body":[("p","intro"),("h2","first"),("p","tex"),("h2","last")]}}
        numbers._append(source_map,"blog-schot-na-anglijskom",numbers._hub_items())
        numbers._append(source_map,"blog-mne-10-let-na-anglijskom",numbers._age_items())
        self.assertEqual(source_map["page_blog_schot_na_anglijskom.html"]["body"][1],heading)
        self.assertEqual(source_map["page_blog_mne_10_let_na_anglijskom.html"]["body"][1],("h2","first"))
        self.assertEqual(source_map["page_blog_mne_10_let_na_anglijskom.html"]["body"][-1],("h2","last"))

    def test_oge_online_hero_matches_individual_offer(self):
        import json
        from pathlib import Path
        raw=build.read("page_oge_anglijskij.html")
        hero=raw.split("</section>",1)[0]
        self.assertIn('Подготовка к <span class="fxb-accent">ОГЭ</span> по английскому онлайн и очно',hero)
        self.assertIn("Индивидуальные уроки онлайн из любого города России",hero)
        self.assertIn("2 500 ₽ за 60 минут, диагностика бесплатная.",hero)
        self.assertIn("Записаться на бесплатную диагностику",hero)
        self.assertNotIn("пробный",hero.lower())
        self.assertEqual(raw.count('data-fxb-subject="Подготовка к ОГЭ по английскому"'),2)
        self.assertEqual(raw.count(seo_online_events.MODAL),1)
        meta=json.loads((Path(build.DIR)/"seo_meta_live.json").read_text())["oge-anglijskij"]
        self.assertIn("онлайн",meta["title"])
        self.assertIn("Индивидуальная",meta["description"])
        self.assertNotIn("Группы",meta["description"])
        schema=build.read("seo_schema/course_oge-anglijskij.html")
        self.assertIn('"price": "2500"',schema)
        self.assertIn("онлайн по России",schema)
        self.assertNotIn("средний балл",schema)

    def test_redesigned_hub_structure_and_form(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        raw=build.read(aliases["online-zanyatiya"])
        self.assertIn('class="fxb-online foxi-hub-v2"',raw)
        self.assertEqual(raw.count("<h1>"),1)
        self.assertEqual(raw.count('class="fh-hero"'),1)
        self.assertNotIn('class="fxb-hero"',raw)
        self.assertEqual(raw.count(seo_online_events.MODAL),1)
        self.assertNotIn('href="#fh-hero">Узнать, как записаться',raw)
        self.assertIn('data-fxb-window="Стоимость" role="button" tabindex="0">Записаться на бесплатный онлайн-урок',raw)
        self.assertIn('class="fh-grid" data-seo-online="hub-age-bands"',raw)
        self.assertIn("Онлайн-курсы английского для дошкольников и школьников", raw)
        self.assertIn("Младшие школьники: чтение, грамматика и разговорная практика.", raw)
        self.assertIn('class="fh-age-extra" data-seo-online="hub-age-years"',raw)
        self.assertEqual(len(re.findall(r'<a class="fh-age" href="/onlajn-anglijskij-(?:5-6|7-10|11-14|15-17)-let"',raw)),4)
        for age in range(5,13):
            self.assertIn(f'href="/onlajn-anglijskij-dlya-detej-{age}-let"',raw)
        mod=raw[raw.index('<!--FXB-ZAYAVKA-START-->'):]
        for field in ("ChildName","BirthDate","Course","Experience","Name","Phone"):
            self.assertIn(f'name="{field}"',mod)
        self.assertIn('class="fh-faq"',raw)
        self.assertIn('class="fh-price-grid"',raw)
        self.assertIn('class="fh-age"',raw)
        self.assertIn('class="fh-video-main"',raw)
        self.assertEqual(raw.count('"@type": "VideoObject"'),1)
        self.assertEqual(raw.count('"@type": "FAQPage"'),1)
        final=build.wrap_page("online-zanyatiya",seo_online_links.inject("online-zanyatiya",raw),
                              build.read("block_shapka.html"),build.read("block_footer.html"),{},False)
        self.assertNotIn("/wow/foxi-atmos.js",final)
        self.assertEqual(final.count(seo_online_events.MODAL),1)
        self.assertEqual(final.count("window.fxbTrackSiteLead(data)"),1)
    def test_four_age_landings_preserve_structured_data_and_form(self):
        import pages_wave44 as wave
        import re
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        for a in wave.AGES:
            alias=a["slug"]
            raw=build.read(aliases[alias])
            legacy=wave._legacy_age_page(a)
            self.assertEqual(raw,wave.age_page(a),alias)
            self.assertEqual(raw.count("<h1>"),1,alias)
            self.assertEqual(raw.count('class="fh-hero"'),1,alias)
            self.assertEqual(raw.count('data-fxb-subject="Первое бесплатное пробное занятие онлайн"'),2,alias)
            self.assertIn('data-fxb-subject="Онлайн '+a["range"]+': диагностика"',raw,alias)
            for b in re.findall(r'<script type="application/ld\+json">.*?</script>', legacy,re.S):
                self.assertIn(b,raw,alias)
            self.assertTrue(set(re.findall(r'href="(/[^"]*)"',legacy)) <= set(re.findall(r'href="(/[^"]*)"',raw)),alias)
            final=build.wrap_page(alias,raw,build.read("block_shapka.html"),build.read("block_footer.html"),{},False)
            self.assertNotIn("/wow/foxi-atmos.js",final,alias)
            self.assertEqual(final.count(seo_online_events.MODAL),1,alias)
            self.assertEqual(final.count("window.fxbTrackSiteLead(data)"),1,alias)
    def test_eight_single_age_landings_keep_content_schema_and_application(self):
        import pages_wave39 as wave
        import website_online_single_age as editorial
        import re
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        for n,a in wave.AGE.items():
            article=wave.online_page(n)
            alias=article["alias"]
            raw=build.read(aliases[alias])
            self.assertIn("foxi-single-age-v2",raw,alias)
            self.assertEqual(editorial.render(raw,n,a,article),raw,alias)
            self.assertIn(f'<h1>Английский онлайн <span>для ребёнка {n} лет</span></h1>',raw,alias)
            self.assertEqual(raw.count("<h1>"),1,alias)
            self.assertEqual(raw.count('class="fh-hero"'),1,alias)
            self.assertEqual(raw.count('data-fxb-subject="Первое бесплатное пробное занятие онлайн"'),2,alias)
            self.assertIn('data-fxb-subject="Бесплатная диагностика"',raw,alias)
            self.assertEqual(raw.count('type="application/ld+json"'),4,alias)
            self.assertEqual(raw.count(seo_online_events.MODAL),1,alias)
            self.assertIn(a["step"],raw,alias)
            self.assertIn("<video",raw,alias)
            for other in wave.AGE:
                if other!=n:self.assertIn(f'/onlajn-anglijskij-dlya-detej-{other}-let',raw,alias)
            for label,link in article["related"]:self.assertIn(f'href="{link}"',raw,alias)
            final=build.wrap_page(alias,raw,build.read("block_shapka.html"),build.read("block_footer.html"),{},False)
            self.assertNotIn("/wow/foxi-atmos.js",final,alias)
            self.assertEqual(final.count(seo_online_events.MODAL),1,alias)
            self.assertEqual(final.count("window.fxbTrackSiteLead(data)"),1,alias)
    def test_editorial_h1_keeps_explicit_original_search_title(self):
        import json
        import re
        from pathlib import Path
        meta=json.loads((Path(build.DIR)/"seo_meta_live.json").read_text())
        for n in range(5,13):
            alias=f"onlajn-anglijskij-dlya-detej-{n}-let"
            raw=build.read("page_"+alias.replace("-","_")+".html")
            headline=next(json.loads(x)["headline"] for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>',raw,re.S) if json.loads(x).get("@type")=="Article")
            self.assertEqual(meta[alias]["title"],headline,alias)
            self.assertTrue(meta[alias]["description"],alias)
        self.assertEqual(meta["probnoe-zanyatie"]["title"],"Пробное занятие в Фоксинбурге — первый онлайн-урок бесплатно")
    def test_national_online_snippets_reflect_real_free_trial(self):
        import json
        from pathlib import Path
        meta=json.loads((Path(build.DIR)/"seo_meta_live.json").read_text())
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        routes=("online-zanyatiya","probnoe-zanyatie","onlajn-anglijskij-5-6-let",
                "onlajn-anglijskij-7-10-let","onlajn-anglijskij-11-14-let","onlajn-anglijskij-15-17-let")
        self.assertEqual(meta["online-zanyatiya"]["title"],
                         "Английский онлайн для детей 5–17 лет — первый урок бесплатно | Фоксинбург")
        self.assertEqual(len({meta[a]["description"] for a in routes}),len(routes))
        for alias in routes:
            raw=build.read(aliases[alias])
            self.assertIn('data-fxb-subject="Первое бесплатное пробное занятие онлайн"',raw,alias)
            self.assertIn("бесплатно",meta[alias]["description"],alias)
            final=build.wrap_page(alias,raw,build.read("block_shapka.html"),build.read("block_footer.html"),meta[alias],False)
            self.assertIn('<title>'+meta[alias]["title"]+'</title>',final,alias)
            self.assertIn('<meta name="description" content="'+meta[alias]["description"]+'">',final,alias)
            self.assertIn('<link rel="canonical" href="https://dymova-english.ru/'+alias+'">',final,alias)
            self.assertEqual(final.count(seo_online_events.MODAL),1,alias)
    def test_ten_regional_pages_use_actual_locations_and_preserve_forms(self):
        import ast
        import re
        import website_city_editorial as editorial
        from pathlib import Path
        tree=ast.parse((Path(build.DIR)/"pages_geo_cities.py").read_text())
        cities=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="CITIES" for t in x.targets))
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        self.assertEqual(len(cities),10)
        for slug,prep,name,shift in cities:
            alias="geo/"+slug
            raw=build.read(aliases[alias])
            self.assertIn("foxi-city-v2",raw,alias)
            self.assertEqual(editorial.render(raw,slug,prep,name,shift),raw,alias)
            self.assertIn(f'<h1>Английский онлайн <span>в {prep}</span></h1>',raw,alias)
            self.assertIn("Пример пересчёта времени, не расписание конкретной группы.",raw,alias)
            self.assertEqual(raw.count('class="fh-city-teacher"'),6,alias)
            self.assertEqual(raw.count('type="application/ld+json"'),4,alias)
            self.assertEqual(raw.count(seo_online_events.MODAL),1,alias)
            self.assertEqual(raw.count('data-fxb-subject="Первое бесплатное пробное занятие онлайн"'),2,alias)
            self.assertIn(f'data-fxb-subject="Запись онлайн из {name} (geo-страница)"',raw,alias)
            final=build.wrap_page(alias,raw,build.read("block_shapka.html"),build.read("block_footer.html"),{},False)
            self.assertNotIn("/wow/foxi-atmos.js",final,alias)
            self.assertEqual(final.count(seo_online_events.MODAL),1,alias)
            self.assertEqual(final.count("window.fxbTrackSiteLead(data)"),1,alias)
            self.assertNotIn("Мария Прокудина",raw,alias)
            self.assertNotIn("Кальченко",raw,alias)
    def test_twelve_editorial_articles_preserve_quiz_ad_and_seo(self):
        import re
        import json
        import website_article_editorial as editorial
        import blog_check
        import blog_rtb
        from pathlib import Path
        meta=json.loads((Path(build.DIR)/"seo_meta_live.json").read_text())
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        self.assertEqual(meta["blog-present-simple-dlya-roditelej"]["title"],"Present Simple: как объяснить ребёнку — правила, ошибки, игры")
        self.assertEqual(meta["blog-frazy-na-anglijskom-dlya-detej"]["title"],"Простые фразы на английском для детей: 40 фраз на каждый день")
        self.assertEqual(meta["blog-skolko-slov-shkolniku"]["title"],"Сколько английских слов нужно знать школьнику: нормы по классам")
        self.assertEqual(len(editorial.TITLES),12)
        for alias,title in editorial.TITLES.items():
            raw=build.read(aliases[alias])
            self.assertIn("foxi-article-v2",raw,alias)
            self.assertEqual(raw.count("<h1>"),1,alias)
            self.assertEqual(raw.count('class="fxb-article-body"'),1,alias)
            self.assertEqual(raw.count('class="fxb-related"'),1,alias)
            self.assertEqual(raw.count('type="application/ld+json"'),4,alias)
            self.assertEqual(raw.count(seo_online_events.MODAL),1,alias)
            self.assertTrue(meta[alias]["title"] and meta[alias]["description"],alias)
            content=blog_check.inject(alias,seo_online_links.inject(alias,seo_opportunities.inject(alias,raw)))
            if alias in blog_check.CHECKS:
                self.assertEqual(content.count('class="fxb-chk"'),1,alias)
                self.assertLess(content.index('class="fxb-chk"'),content.index('class="fxb-related"'),alias)
            final=blog_rtb.inject(alias,build.wrap_page(alias,content,build.read("block_shapka.html"),build.read("block_footer.html"),meta[alias],False))
            self.assertEqual(final.count(seo_online_events.MODAL),1,alias)
            self.assertEqual(final.count("window.fxbTrackSiteLead(data)"),1,alias)
            self.assertNotIn("/wow/foxi-atmos.js",final,alias)
            self.assertEqual(final.count('id="'+blog_rtb.RENDER_ID+'"'),1,alias)
    def test_edited_trial_pricing_preserve_offer_and_application(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        for alias,marker in (("probnoe-zanyatie","foxi-trial-v2"),("tseny","foxi-pricing-v2")):
            raw=build.read(aliases[alias])
            self.assertIn(marker,raw,alias)
            self.assertEqual(raw.count("<h1>"),1,alias)
            self.assertIn("1 125 ₽",raw,alias)
            self.assertIn("9 000 ₽",raw,alias)
            self.assertIn('href="/online-zanyatiya"',raw,alias)
            self.assertEqual(raw.count(seo_online_events.MODAL),1,alias)
            final=build.wrap_page(alias,raw,build.read("block_shapka.html"),build.read("block_footer.html"),{},False)
            self.assertNotIn("/wow/foxi-atmos.js",final,alias)
            self.assertEqual(final.count(seo_online_events.MODAL),1,alias)
            self.assertEqual(final.count("window.fxbTrackSiteLead(data)"),1,alias)
        trial=build.read(aliases["probnoe-zanyatie"])
        self.assertEqual(trial.count('type="application/ld+json"'),4)
        self.assertEqual(trial.count('data-fxb-subject="Запись на пробное занятие"'),3)
        self.assertIn('Первое пробное онлайн-занятие',trial)
        self.assertIn('<h1>Пробное занятие <span>в Фоксинбурге</span></h1>',trial)
        self.assertNotIn('"price": "1125"',trial)
        pricing=build.read(aliases["tseny"])
        self.assertEqual(pricing.count('class="fh-price"')+pricing.count('class="fh-price fh-price-prime"'),15)
        self.assertEqual(pricing.count('class="fh-pricing-grid fh-pricing-grid-four"'),3)
        self.assertEqual(pricing.count('class="fh-proof-grid fh-payment-grid"'),1)
        self.assertIn("8 200 ₽",pricing)
        self.assertIn("6 500 ₽",pricing)
        self.assertIn("11 500 ₽",pricing)
    def test_offline_prices_and_no_ambiguous_offer_schema(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        for alias in ("tseny","probnoe-zanyatie","standartnye-offline"):
            page=build.read(aliases[alias])
            self.assertIn("1 125 ₽",page)
        trial=build.read(aliases["probnoe-zanyatie"])
        self.assertIn("Первое пробное онлайн-занятие",trial)
        self.assertNotIn('"price": "1125"',trial)
        self.assertEqual(trial.count('data-fxb-subject="Первое бесплатное пробное занятие онлайн"'),3)
        for window in ("Первый экран","Стоимость первого занятия","Финальный блок"):
            self.assertIn('data-fxb-subject="Первое бесплатное пробное занятие онлайн" data-fxb-window="'+window+'"',trial)
        self.assertIn('href="/online-zanyatiya">Онлайн-занятия для детей',trial)
        self.assertEqual(trial.count('data-fxb-subject="Запись на пробное занятие"'),3)

class TestOnlineForm(unittest.TestCase):
    def test_all_24_routes_and_exactly_one_form(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        footer=build.read("block_footer.html")
        self.assertEqual(len(seo_online_events.ONLINE),24)
        self.assertEqual(len(seo_online_events.GEO),10)
        compact=0
        for alias in seo_online_events.ONLINE:
            c=build.read(aliases[alias])
            c2,f2=seo_online_events.prepare(alias,c,footer)
            out=c2+f2
            self.assertEqual(out.count(seo_online_events.MODAL),1)
            self.assertEqual(out.count(seo_online_events.FORM),1)
            self.assertEqual(out.count('ym-hide-content" id="fxb-zayavka-modal"'),1)
            self.assertEqual(out.count('ym-disable-submit" id="fxbZform"'),1)
            self.assertEqual(out.count("window.fxbTrackSiteLead(data)"),1)
            self.assertEqual(out.count("mark('form_open')"),1)
            self.assertEqual(out.count("mark('lead_ok')"),1)
            self.assertIn("if(fxbOnlineSending)return;",out)
            self.assertIn("https://bot.dymova-english.ru/api/lead",out)
            if seo_online_events.MODAL not in c:
                compact+=1
                self.assertIn(seo_online_events.AGE_NEW,f2)
                self.assertNotIn(seo_online_events.AGE_OLD,f2)
            else:
                self.assertIn('name="ChildName"', c2)
                self.assertIn('name="BirthDate"', c2)
                self.assertNotIn(seo_online_events.MODAL, f2)
        self.assertEqual(compact,4)
        self.assertEqual(seo_online_events.prepare("kontakty","x",footer),("x",footer))
        self.assertEqual(seo_online_events.snippet("kontakty"),"")
    def test_national_city_form_only_adds_fixed_hooks(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        footer=build.read("block_footer.html")
        for alias in seo_online_events.GEO:
            source=build.read(aliases[alias])
            old=seo_online_events._patch_form(source,compact=False,online=False)
            new,f2=seo_online_events.prepare(alias,source,footer)
            stripped=new.replace(seo_online_events.GEO_LINK_MARKED,seo_online_events.GEO_LINK).replace(
                "if(window.FXBOnlineFunnel)window.FXBOnlineFunnel.mark('form_open');","").replace(
                "if(fxbAccepted&&window.FXBOnlineFunnel)window.FXBOnlineFunnel.mark('lead_ok');","")
            self.assertEqual(stripped,old,alias)
            self.assertEqual(f2,seo_online_events._remove_footer_modal(footer),alias)
            self.assertEqual(new.count(seo_online_events.GEO_LINK_MARKED),1,alias)
            self.assertEqual(seo_online_events.snippet(alias),seo_online_events.SCRIPT,alias)
    def test_mocked_runtime_no_network(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        footer=build.read("block_footer.html")
        fixtures={}
        for name,alias in (("full","online-zanyatiya"),("compact","onlajn-anglijskij-7-10-let"),("geo","geo/moskva")):
            c,f=seo_online_events.prepare(alias,build.read(aliases[alias]),footer)
            scripts=[s for s in re.findall(r"<script[^>]*>(.*?)</script>",c+f,re.S) if "var fxbZopen=" in s]
            self.assertEqual(len(scripts),1)
            fixtures[name]=scripts[0]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fixtures.json";p.write_text(json.dumps(fixtures,ensure_ascii=False))
            subprocess.run(["node",str(SOURCE/"tests/test_online_funnel_runtime.cjs"),str(p),
                            str(SOURCE/"wow/foxi-online-funnel.js")],check=True)
    def test_general_legacy_forms_and_scope(self):
        aliases={alias:source for source,alias in build.PAGE_ALIASES.items()}
        footer=build.read("block_footer.html")
        for alias in ("doshkolniki","tseny","blog-present-simple-detyam","kontakty","diagnostika"):
            base=build.read(aliases[alias])
            c,f=seo_online_events.prepare_general(alias,base,footer)
            out=c+f
            self.assertEqual(out.count(seo_online_events.MODAL),1)
            self.assertEqual(out.count(seo_online_events.FORM),1)
            self.assertEqual(out.count(seo_online_events.SUCCESS),0)
            self.assertEqual(out.count("window.fxbTrackSiteLead(data)"),1)
            self.assertEqual(out.count('ym-hide-content" id="fxb-zayavka-modal"'),1)
            self.assertEqual(out.count('ym-disable-submit" id="fxbZform"'),1)
            self.assertNotIn("mark('lead_ok')",out)
            self.assertNotIn("mark('form_open')",out)
            if alias=="diagnostika":
                self.assertEqual(c,base) # independent direct diagnostic form untouched
        for alias in ("index","online-zanyatiya"):
            self.assertEqual(seo_online_events.prepare_general(alias,"base",footer),("base",footer))
        self.assertEqual(seo_online_events.prepare_general("custom","base",footer,skip=True),("base",footer))
        self.assertEqual(seo_online_events.prepare_general("custom",seo_online_events.MODAL,footer),(seo_online_events.MODAL,footer))
class TestDiagnosticBridge(unittest.TestCase):
    def test_diagnostic_slot_preserves_inputs_and_failed_request_can_retry(self):
        subprocess.run(["node",str(SOURCE/"tests/test_diagnostic_form_runtime.cjs"),str(SOURCE/"page_diagnostika.html")],check=True)

    def test_public_diagnostic_editorial_layout_keeps_form(self):
        diag=build.read("page_diagnostika.html")
        self.assertIn('class="foxi-diagnostics-v2"',diag)
        self.assertEqual(diag.count('id="fxb-diag"'),1)
        self.assertEqual(diag.count('id="fxd-form"'),1)
        self.assertEqual(diag.count('window.fxbTrackLead()'),1)
        self.assertEqual(diag.count('fetch(`${API}/diagnostics`'),1)
        self.assertEqual(diag.count('fetch(`${API}/diagnostics/slots`'),1)
        self.assertIn('id="fxd-form-title"',diag)

    def test_hide_home_and_internal_diagnostic_form_without_behavior_change(self):
        home=build.read("main_combined_v7.html")
        changed=seo_diagnostic_bridge.inject("index",home)
        self.assertEqual(changed.count("window.fxbTrackSiteLead(data)"),home.count("window.fxbTrackSiteLead(data)"))
        self.assertIn('ym-hide-content ym-disable-submit" id="fxbEnrollForm"',changed)
        self.assertIn('ym-hide-content" id="fxb-zayavka-modal"',changed)
        self.assertIn('ym-disable-submit" id="fxbZform"',changed)
        diag=build.read("page_diagnostika.html")
        output=seo_diagnostic_bridge.inject("diagnostika",diag)
        self.assertEqual(output.count("window.fxbTrackSiteLead(data)"),diag.count("window.fxbTrackSiteLead(data)"))
        self.assertEqual(output.count(seo_diagnostic_bridge.ONLINE_BRIDGE),1)
        self.assertIn('ym-hide-content ym-disable-submit" id="fxd-form"',output)
        self.assertEqual(seo_diagnostic_bridge.inject("other",diag),diag)
        self.assertEqual(output.count("fetch("),diag.count("fetch("))
class TestCourseEditorial(unittest.TestCase):
    def test_legacy_course_layout_preserves_booking_and_price(self):
        cases=(("page_spotlight_5_klass.html","Spotlight 5 — английский для 5 класса","7 600 ₽"),("page_podderzhivayushchie_online.html","Поддерживающие онлайн-занятия","июне 2027"))
        for filename,subject,term in cases:
            with self.subTest(filename=filename):
                content=build.read(filename)
                self.assertIn('class="foxi-hub-v2 foxi-course-v2"',content)
                self.assertEqual(content.count('data-fxb-subject="'+subject+'"'),2)
                self.assertEqual(content.count('id="fxb-zayavka-modal"'),1)
                self.assertEqual(content.count('id="fxbZform"'),1)
                self.assertIn(term,content)
                self.assertIn('fxb-cta-box fh-final-layout',content)
                self.assertNotIn('data-fxb-glow="blue"',content)
class TestOgeSpeakingPractice(unittest.TestCase):
    def test_timer_runtime_start_stop_expiry(self):
        import oge_speaking_practice as tool
        script = tool.JS.removeprefix("<script>").removesuffix("</script>")
        harness = r"""
const vm=require("node:vm"),assert=require("node:assert/strict");
const selectors=["[data-oge-timer]","[data-oge-start]","[data-oge-stop]","[data-oge-seconds]","[data-oge-status]"];
const el=Object.fromEntries(selectors.map(s=>[s,{hidden:true,disabled:true,textContent:"",addEventListener(name,fn){this[name]=fn;}}]));
let now=100000, active=null, cleared=0;
vm.runInNewContext(process.argv[1],{document:{querySelector(){return{querySelector(s){return el[s]}}}},Date:{now:()=>now},setInterval:fn=>{active=fn;return 77},clearInterval:id=>{assert.equal(id,77);active=null;cleared++;}});
const [timer,start,stop,display,status]=selectors.map(s=>el[s]);
assert.equal(timer.hidden,false);
start.click();assert.equal(display.textContent,"0:40");assert.equal(stop.disabled,false);
now+=1001;active();assert.equal(display.textContent,"0:39");
start.click();assert.equal(display.textContent,"0:40");assert.equal(cleared,1);
now+=40000;active();assert.equal(display.textContent,"0:00");assert.equal(stop.disabled,true);assert.equal(active,null);assert.match(status.textContent,/Время вышло/);
start.click();stop.click();assert.equal(display.textContent,"0:40");assert.equal(active,null);assert.equal(stop.disabled,true);
console.log("OGE timer: start, countdown, restart, expiry and stop");
"""
        subprocess.run(["node", "-e", harness, script],check=True)

    def test_six_original_questions_and_plan_links(self):
        import oge_speaking_practice as tool
        oral = build.read("page_blog_ustnaya_chast_oge.html")
        plan = build.read("page_blog_onlajn_podgotovka_k_oge_anglijskij.html")
        result = tool.inject(tool.ORAL, oral)
        self.assertEqual(result.count('data-oge-question>'), 6)
        self.assertEqual(result.count('Показать пример ответа'), 6)
        self.assertEqual(len(set(q for q, a in tool.QUESTIONS)), 6)
        self.assertIn('deadline=Date.now()+40000', tool.JS)
        self.assertNotRegex(tool.JS, r'(?i)fetch\(|XMLHttpRequest|sendBeacon|mediaDevices|localStorage')
        self.assertIn('не записывает ответы', result)
        self.assertEqual(tool.inject(tool.ORAL, result), result)
        self.assertEqual(result.replace(tool.render() + "\n", "", 1), oral)
        revised = tool.inject(tool.PLAN, plan)
        self.assertEqual(revised.count("План подготовки на учебный год"), 2)
        self.assertIn('href="/blog-ustnaya-chast-oge#oge-speaking-practice"', revised)
        self.assertIn('href="/diagnostika">Узнать о бесплатной диагностике</a>', revised)
        self.assertIn("Начните с бесплатной диагностики по ОГЭ", revised)
        self.assertNotIn("Попробуйте живой онлайн-урок бесплатно", revised)
        self.assertEqual(tool.inject(tool.PLAN, revised), revised)
        self.assertEqual(tool.inject("online-zanyatiya", plan), plan)
        with self.assertRaises(ValueError):
            tool.inject(tool.ORAL, "missing anchor")
        with self.assertRaises(ValueError):
            tool.inject(tool.PLAN, "missing anchor")
        metas=json.loads((SOURCE / "seo_meta_live.json").read_text())
        self.assertIn("план на учебный год",metas[tool.PLAN]["title"])
        self.assertIn("2027", metas[tool.ORAL]["title"])

if __name__=="__main__":unittest.main()
