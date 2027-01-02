"""Online-only city routes must not identify a physical lesson location.

The production static builder reads tracked page fragments, not the generator at
build time. Check both paths to prevent a source/artifact mismatch.
"""
import ast
import json
import re
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree as ET

PROTOTYPE = Path(__file__).resolve().parents[1]
SITE = "https://dymova-english.ru"
SCHEMA_SCRIPT = re.compile(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', re.S)


def read(path):
    return path.read_text(encoding="utf-8")


def schema(html):
    return [json.loads(s) for s in SCHEMA_SCRIPT.findall(html)]


def course(html):
    courses = [s for s in schema(html) if s.get("@type") == "Course"]
    assert len(courses) == 1, courses
    return courses[0]


def load_definitions(filename, names, namespace):
    # Isolate only the pure course/city definitions. Importing build_subpages
    # performs unrelated media registration/write operations at module level.
    tree = ast.parse(read(PROTOTYPE / filename), filename=filename)
    selected = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            selected.append(node)
        elif isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id in names for target in node.targets
        ):
            selected.append(node)
    exec(compile(ast.Module(body=selected, type_ignores=[]), filename, "exec"), namespace)
    return namespace


HELPERS = load_definitions("build_subpages.py", {"course_jsonld", "breadcrumb_jsonld"}, {"SITE": SITE, "json": json})
CITY_MODULE = load_definitions(
    "pages_geo_cities.py", {"CITIES", "_time_line", "make_city_page", "register_geo_cities"},
    {"B": SimpleNamespace(SITE=SITE, ENGLISH_TEACHERS=[], PAGES={}, **{
        name: HELPERS[name] for name in ("course_jsonld", "breadcrumb_jsonld")
    })},
)
CITIES = CITY_MODULE["CITIES"]
ONLINE = {f"page_geo_{slug.replace('-', '_')}.html": (slug, city) for slug, _, city, _ in CITIES}
MIXED = {
    "page_geo_centralnyj.html", "page_geo_granitnyj.html", "page_geo_himki.html",
    "page_geo_hlebnikovo.html", "page_geo_hovrino.html", "page_geo_kotovo.html",
    "page_geo_lihachevo.html", "page_geo_moskva_sao.html", "page_geo_mytishchi.html",
    "page_geo_novaya_dacha.html", "page_geo_pavelcevo.html",
    "page_geo_sheremetevskij.html", "page_geo_vinogradovo.html", "page_geo_vodniki.html",
}
NO_COURSE = {"page_geo_lobnya.html"}


def assert_online(test, s, slug, city):
    url = f"{SITE}/geo/{slug}"
    test.assertEqual(s["url"], url)
    test.assertEqual(s["provider"], {"@id": SITE + "/#organization"})
    instance = s["hasCourseInstance"]
    test.assertEqual(instance["courseMode"], "online")
    test.assertNotIn("location", instance)
    # Schema.org allows areaServed on Offer, not on Course itself.
    test.assertNotIn("areaServed", s)
    offer = instance["offers"]
    test.assertEqual(offer["areaServed"], [
        {"@type": "Country", "name": "Россия"},
        {"@type": "City", "name": city, "containedInPlace": {"@type": "Country", "name": "Россия"}},
    ])
    test.assertEqual(offer["name"], "Английский в группе (месяц занятий)")
    test.assertEqual(offer["price"], "9000")
    test.assertEqual(offer["priceCurrency"], "RUB")
    test.assertEqual(offer["url"], url)
    test.assertIn("до 7", s["description"])
    test.assertEqual(instance["courseWorkload"], "PT1H")


def assert_mixed(test, s):
    instance = s["hasCourseInstance"]
    test.assertEqual(instance["courseMode"], "blended")
    test.assertEqual(instance["location"], {"@id": SITE + "/#branch-lichachevsky"})
    test.assertNotIn("areaServed", instance.get("offers", {}))


class GeoSchemaTest(unittest.TestCase):
    def test_all_explicit_city_generator_outputs(self):
        self.assertEqual(len(ONLINE), 10)
        self.assertEqual(len(ONLINE), len(CITIES))
        for slug, prep, city, shift in CITIES:
            with self.subTest(slug=slug):
                data = CITY_MODULE["make_city_page"](slug, prep, city, shift)
                assert_online(self, course("".join(data["extra_jsonld"])), slug, city)

    def test_all_tracked_geo_fragments(self):
        files = {p.name for p in PROTOTYPE.glob("page_geo_*.html")}
        self.assertEqual(files, set(ONLINE) | MIXED | NO_COURSE)
        for file, (slug, city) in ONLINE.items():
            with self.subTest(file=file):
                assert_online(self, course(read(PROTOTYPE / file)), slug, city)
        for file in MIXED:
            with self.subTest(file=file):
                assert_mixed(self, course(read(PROTOTYPE / file)))
        for file in NO_COURSE:
            self.assertFalse(any(s.get("@type") == "Course" for s in schema(read(PROTOTYPE / file))))

    def test_default_mixed_helper_contract_unchanged(self):
        s = course(HELPERS["course_jsonld"]("test", "test", SITE + "/course", "offer", "999"))
        assert_mixed(self, s)
        self.assertEqual(s["hasCourseInstance"]["offers"]["price"], "999")


def verify_build(root):
    test = unittest.TestCase()
    locs = {item.text for item in ET.parse(root / "sitemap.xml").findall("./{*}url/{*}loc")}
    geo_urls = {u for u in locs if u.startswith(SITE + "/geo/")}
    expected = {SITE + "/geo/" + p.removeprefix("page_geo_").removesuffix(".html").replace("_", "-")
                for p in set(ONLINE) | MIXED | NO_COURSE}
    test.assertEqual(geo_urls, expected)
    for file, (slug, city) in ONLINE.items():
        html = read(root / "geo" / slug / "index.html")
        assert_online(test, course(html), slug, city)
        test.assertIn(f'<link rel="canonical" href="{SITE}/geo/{slug}"', html)
        test.assertIn('content="index,follow"', html)
    for file in MIXED:
        slug = file.removeprefix("page_geo_").removesuffix(".html").replace("_", "-")
        assert_mixed(test, course(read(root / "geo" / slug / "index.html")))
    for file in NO_COURSE:
        slug = file.removeprefix("page_geo_").removesuffix(".html").replace("_", "-")
        test.assertFalse(any(s.get("@type") == "Course" for s in schema(read(root / "geo" / slug / "index.html"))))
    print(f"Verified {len(geo_urls)} generated geo URLs: {len(ONLINE)} online, {len(MIXED)} mixed, {len(NO_COURSE)} no Course.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        verify_build(Path(sys.argv[1]))
    else:
        unittest.main()
