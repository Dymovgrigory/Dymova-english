"""Regression: actual public contact page and per-branch LocalBusiness."""
import json
from pathlib import Path
import re
import sys
import unittest

PROTOTYPE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROTOTYPE))
import build_static_site as builder

EXPECTED = {
    "branch-lichachevsky": (
        "+7 993 923-23-09", "пр-кт Лихачевский, 76к1",
        "https://yandex.ru/maps/org/foksinburg/162408588499/",
        55.936335, 37.494004,
    ),
    "branch-raketostroiteley": (
        "+7 916 732-31-69", "пр-кт Ракетостроителей, 9к3",
        "https://yandex.ru/maps/org/foksinburg/112008441352/",
        55.935106, 37.505201,
    ),
}
HOURS = ["Mo-Fr 09:00-21:00", "Sa 10:00-16:00"]

class LocalSEOTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        meta = json.loads((PROTOTYPE / "seo_meta_live.json").read_text(encoding="utf-8"))["kontakty"]
        cls.html = builder.wrap_page(
            "kontakty", builder.read("page_kontakty.html"),
            builder.read("block_shapka.html"), builder.read("block_footer.html"),
            meta, False,
        )
        graphs = [
            json.loads(block)
            for block in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', cls.html, re.S)
        ]
        cls.nodes = {
            node["@id"]: node
            for graph in graphs for node in graph.get("@graph", []) if "@id" in node
        }

    def test_visible_contact_hours(self):
        self.assertIn("Пн–Пт 9:00–21:00, Сб 10:00–16:00, Вс — выходной", self.html)
        self.assertNotIn("Ежедневно с 9:00 до 21:00", self.html)

    def test_branch_identity_coordinates_and_hours(self):
        for slug, (phone, street, url, latitude, longitude) in EXPECTED.items():
            with self.subTest(slug=slug):
                node = self.nodes[builder.SITE + "/#" + slug]
                self.assertEqual(node["telephone"], phone)
                self.assertEqual(node["address"]["streetAddress"], street)
                self.assertEqual(node["openingHours"], HOURS)
                self.assertEqual(node["parentOrganization"]["@id"], builder.SITE + "/#organization")
                self.assertIn(url, node.get("sameAs", []))
                self.assertEqual(node.get("geo"), {"@type": "GeoCoordinates", "latitude": latitude, "longitude": longitude})

    def test_no_self_serving_branch_or_parent_ratings(self):
        for slug in ("organization", *EXPECTED):
            with self.subTest(slug=slug):
                self.assertNotIn("aggregateRating", self.nodes[builder.SITE + "/#" + slug])

if __name__ == "__main__":
    unittest.main()
