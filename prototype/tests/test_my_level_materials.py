"""Approved textbook exception is visible and consistent; other offers stay untouched."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from website_pricing_editorial import render
from build_subpages import PAGES, render_page

PRICE = 'Учебные материалы входят в стоимость, за исключением комплектов учебников My Level: их приобретают отдельно.'
NEWS = 'В Фоксинбурге комплекты учебников My Level приобретаются отдельно.'
BLOG = 'Комплекты учебников My Level приобретаются отдельно.'

def read(name):
    return (ROOT / name).read_text(encoding='utf-8')

def test_pricing_editorial_discloses_exception_and_preserves_offer():
    html = read('page_tseny.html')
    assert PRICE in html
    assert 'отдельно покупать ничего не надо' not in html
    assert 'Без доплат</span>' not in html
    assert render(html) == html
    for text in ['9 000 ₽', '8 200 ₽', '1 125 ₽', 'Первый пробный онлайн-урок бесплатно',
                 'все материалы включены. Смены 2026', 'foxi-pricing-v2']:
        assert text in html

def test_pricing_renderer_updates_already_editorial_page():
    legacy = read('page_tseny.html').replace(PRICE, 'Учебники и материалы входят в стоимость, отдельно покупать ничего не надо.').replace('>Учебные материалы</h3>', '>Материалы включены</h3>').replace('>Условия</span><h2>Что входит в стоимость', '>Без доплат</span><h2>Что входит в стоимость')
    html = render(legacy)
    assert PRICE in html
    assert 'отдельно покупать ничего не надо' not in html
    assert 'Без доплат</span>' not in html

def test_news_faq_visible_and_json_ld():
    name = 'page_novosti_yazykovaya_shkola_ili_repetitor_kak_vybrat.html'
    for html in [read(name), render_page(PAGES[name])]:
        assert NEWS in re.sub(r'<script\b.*?</script>', '', html, flags=re.S)
        schemas = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
        answers = [q['acceptedAnswer']['text'] for s in schemas if s.get('@type') == 'FAQPage' for q in s['mainEntity']]
        assert any(NEWS in a for a in answers)

def test_blog_materials_question_current_and_generated():
    name = 'page_blog_skolko_stoit_anglijskij_dlya_rebenka.html'
    for html in [read(name), render_page(PAGES[name])]:
        assert BLOG in re.sub(r'<script\b.*?</script>', '', html, flags=re.S)
        assert 'большая часть материалов включена' not in html

def test_existing_online_and_unrelated_courses_unchanged():
    assert 'My Level 1–4: комплекты учебников приобретаются отдельно.' in read('page_online_zanyatiya.html')
    assert 'Комплект приобретается в школе отдельно.' in read('page_onlajn_anglijskij_7_10_let.html')
    assert 'Учебные материалы включены.' in read('page_spotlight_2_klass.html')
    assert 'Все материалы включены в стоимость курса.' in read('page_podrostki.html')
