import tempfile, unittest, os
from pathlib import Path
from seo_lastmod import bootstrap, signature, lastmod_for, refresh_reviewed
PAGE='<title>Test</title><meta name="description" content="Old"><link rel="canonical" href="https://example.test/"><section><p>Useful content</p></section>'
class LastmodTests(unittest.TestCase):
    def test_date_retained_if_content_unchanged(self):
        dates={'index':{'fingerprint':signature(PAGE),'lastmod':'2026-09-16'}}
        self.assertEqual(lastmod_for(dates,'index',PAGE),'2026-09-16')
        # Changed styles or non-content markup aren't a substantive update.
        self.assertEqual(lastmod_for(dates,'index',PAGE+'<style>p{color:red;}</style>'),'2026-09-16')
    def test_changed_content_omits_stale_date(self):
        dates={'index':{'fingerprint':signature(PAGE),'lastmod':'2026-09-16'}}
        self.assertIsNone(lastmod_for(dates,'index',PAGE.replace('Useful','New')))
        self.assertIsNone(lastmod_for(dates,'index',PAGE.replace('Old','New')))
        self.assertIsNone(lastmod_for(dates,'index',PAGE+'<script>var x=window.FXB_TEST_QUESTIONS;</script>'))
        self.assertIsNone(lastmod_for(dates,'new',PAGE))
    def test_fingerprints_are_taken_after_final_render_processing(self):
        builder = (Path(__file__).resolve().parents[1] / "build_static_site.py").read_text()
        self.assertLess(builder.index("humanize.run(out_dir)"), builder.index("seo_lastmod.lastmod_for("))
    def test_manifest_from_sitemap_not_mtime(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d);p=r/'index.html';p.write_text(PAGE)
            (r/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.test/</loc><lastmod>2026-09-16</lastmod></url></urlset>')
            before=bootstrap(r);os.utime(p,(1,1));after=bootstrap(r)
            self.assertEqual(before,after);self.assertEqual(lastmod_for(after,'index',PAGE),'2026-09-16')
            changed=PAGE.replace('Useful','Updated');p.write_text(changed)
            updated=refresh_reviewed(r,before,['index'],'2026-12-22')
            self.assertEqual(lastmod_for(updated,'index',changed),'2026-12-22')
            with self.assertRaises(ValueError): refresh_reviewed(r,before,['not-in-sitemap'],'2026-12-22')
if __name__=='__main__':unittest.main()
