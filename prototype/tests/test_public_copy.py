"""Editorial editing must never change navigation, routing or quoted reviews."""
import sys
from pathlib import Path
import unittest
import json
from html.parser import HTMLParser
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import public_copy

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
if __name__=='__main__': unittest.main()
