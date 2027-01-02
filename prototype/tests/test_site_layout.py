"""Regression for the reset that cancelled CSS component padding."""
import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from site_layout import enhance, RESET, GRID, LINK, STYLE, PROTECTED

class LayoutTest(unittest.TestCase):
    def test_business_community_is_not_in_homepage(self):
        homepage = (Path(__file__).resolve().parents[1] / 'main_combined_v7.html').read_text(encoding='utf-8')
        self.assertNotIn('business.foxinburg.ru', homepage)
        self.assertNotIn('id="fxb-bl"', homepage)

    def test_reset_cannot_outweigh_components(self):
        s='<html><head></head><body><main id="fxb-page"><style>.fxb-where div{padding:18px 20px}#fxb-page *{box-sizing:border-box;margin:0;padding:0}</style><div class="fxb-where"><div>Адрес</div></div></main></body></html>'
        out=enhance(s)
        self.assertIn(':where(#fxb-page) *{box-sizing:border-box;margin:0;padding:0}',out)
        self.assertIn('.fxb-where div{padding:18px 20px}',out)
        self.assertIn(LINK,out)
        self.assertEqual(enhance(out),out)
    def test_fact_cards_keep_explicit_component_padding(self):
        css=(Path(__file__).resolve().parents[1]/"assets/site-layout.css").read_text()
        self.assertIn("html #fxb-page .fxb-facts > .fxb-fact { padding:24px 20px; }",css)
    def test_grid_intrinsic_minimum_does_not_clip(self):
        s='<html><head></head><body><main id="fxb-page"><style>.grid{grid-template-columns:repeat(auto-fit,minmax(270px,1fr))}</style><div style="grid-template-columns:repeat(auto-fill,minmax(280px,1fr))"></div></main></body></html>'
        out=enhance(s)
        self.assertIn('minmax(min(100%,270px),1fr)',out)
        self.assertIn('minmax(min(100%,280px),1fr)',out)
    def test_other_markup_and_script_unchanged(self):
        s='<html><head></head><body><main id="fxb-page"><script>let x="#fxb-page *{box-sizing:border-box;margin:0;padding:0}";</script><a href="/course">Курс</a></main></body></html>'
        out=enhance(s)
        self.assertIn('<script>let x="#fxb-page *{box-sizing:border-box;margin:0;padding:0}";</script>',out)
        self.assertIn('<a href="/course">Курс</a>',out)
        self.assertEqual(enhance('<html><head></head><body>Без компонента</body></html>'),'<html><head></head><body>Без компонента</body></html>')

def verify(root):
    total=reset=0
    for f in Path(root).rglob('*.html'):
        s=f.read_text(encoding='utf-8')
        assert 'business.foxinburg.ru' not in s,f
        assert 'id="fxb-bl"' not in s,f
        if 'id="fxb-page"' not in s:continue
        assert LINK in s,f
        total+=1
        for style in STYLE.finditer(s):
            assert not RESET.search(style.group()),f
            assert not GRID.search(style.group()),f
        if ':where(#fxb-page) *{box-sizing:border-box;margin:0;padding:0}' in s:reset+=1
    assert total>=580 and reset>=450,(total,reset)
    print(f"Card styles checked on {total} pages; low-specificity reset active on {reset}")
    assert (Path(root)/"assets/site-layout.css").is_file()
if __name__=='__main__':
    if len(sys.argv)>1:verify(sys.argv[1])
    else:unittest.main()
