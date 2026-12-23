"""Editorial editing must never change navigation, routing or quoted reviews."""
import sys
from pathlib import Path
import unittest
import json
from html.parser import HTMLParser
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import public_copy
import public_copy_round2

class CopyTests(unittest.TestCase):
    def test_only_visitor_copy(self):
        before = '''<!doctype html><html><head><title>Пробелы по английскому: хаб</title>
<meta name="description" content="Пробелы по английскому: хаб"><link rel="canonical" href="/hub"></head><body>
<a href="/hub" data-fxb-subject="Онлайн-школа: диагностика (хаб)" data-fxb-window="хаб" title="Пробелы по английскому: хаб">Пробелы по английскому: хаб</a>
<form><input name="Предмет" value="Онлайн-школа: диагностика (хаб)"><label>Какой курс интересует<select name="Course"><option value="Пока не определился">Пока не определился</option></select></label></form>
<script>let text="Пробелы по английскому: хаб";</script><style>.x{content:"Пробелы по английскому: хаб"}</style>
<blockquote>Пробелы по английскому: хаб</blockquote><div class="fxb-yr-text"><p>Пробелы по английскому: хаб</p></div>
</body></html>'''
        after=public_copy.polish(before)
        self.assertIn('<title>Пробелы по английскому: как помочь ребёнку</title>',after)
        self.assertIn('href="/hub" data-fxb-subject="Онлайн-школа: диагностика (хаб)" data-fxb-window="хаб"',after)
        self.assertIn('value="Онлайн-школа: диагностика (хаб)"',after)
        self.assertIn('<option value="Пока не определился">Пока не выбрали курс</option>',after)
        self.assertIn('<blockquote>Пробелы по английскому: хаб</blockquote>',after)
        self.assertIn('<div class="fxb-yr-text"><p>Пробелы по английскому: хаб</p></div>',after)
        self.assertIn('<script>let text="Пробелы по английскому: хаб";</script>',after)
        self.assertIn('<style>.x{content:"Пробелы по английскому: хаб"}</style>',after)
        self.assertEqual(after,public_copy.polish(after))
    def test_structured_data(self):
        before={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':'Какой курс интересует','acceptedAnswer':{'@type':'Answer','text':'Пока не определился','url':'/hub'}}]}
        result=public_copy.polish('<script type="application/ld+json">'+json.dumps(before,ensure_ascii=False)+'</script>')
        result=json.loads(result.split('>',1)[1].rsplit('<',1)[0])
        self.assertEqual(result['mainEntity'][0]['name'],'Какой курс вас интересует?')
        self.assertEqual(result['mainEntity'][0]['acceptedAnswer']['url'],'/hub')
        self.assertEqual(result['mainEntity'][0]['acceptedAnswer']['text'],'Пока не выбрали курс')
    def test_real_pilot_and_directions_not_jargon(self):
        before='<p>Пилот управляет самолётом. Построить маршрут на Яндекс.Картах. Spotlight («Английский в фокусе»).</p>'
        self.assertEqual(before,public_copy.polish(before))
    def test_entities_and_markup(self):
        before='<p a="1">План &amp; <em>Персональный маршрут</em> &nbsp; 9 000 ₽</p>'
        self.assertEqual(public_copy.polish(before),'<p a="1">План &amp; <em>Программа по уровню знаний</em> &nbsp; 9 000 ₽</p>')
    def test_round2_preserves_payload_and_reviews(self):
        before = '<a href="/online" data-fxb-subject="Max Bot">Max Bot</a><select name="branch"><option value="likh">Офлайн — Лихачевский</option><option>Оффлайн</option></select><p>по методике Фоксинбург и по методике Фоксинбурга.</p><blockquote>Написать в Max</blockquote>'
        result = public_copy.polish(before, public_copy_round2.revise_core)
        self.assertIn('href="/online" data-fxb-subject="Max Bot">Бот в MAX</a>', result)
        self.assertIn('<option value="likh">Очно — Лихачёвский</option><option>Оффлайн</option>', result)
        self.assertIn('по методике Фоксинбурга и по методике Фоксинбурга.', result)
        self.assertIn('<blockquote>Написать в Max</blockquote>', result)
        self.assertEqual(result, public_copy.polish(result, public_copy_round2.revise_core))
    def test_home_heading_preserves_markup(self):
        before='<h2 class="fxb-h2">Как начинается обучение <span class="fxb-accent">в Фоксинбург</span></h2>'
        self.assertEqual(public_copy_round2.polish_home_headings(before), '<h2 class="fxb-h2">Как начать обучение <span class="fxb-accent">в Фоксинбурге</span></h2>')
    def test_round2_shared_only(self):
        self.assertEqual(public_copy_round2.revise_shared('Max Bot — Та же программа'), 'Бот в MAX — Та же программа')
        self.assertEqual(public_copy_round2.revise_core('Max Bot — Та же программа'), 'Бот в MAX — Мини-группа')

if __name__=='__main__': unittest.main()
