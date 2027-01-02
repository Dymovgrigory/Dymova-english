"""Editorial editing must never change navigation, routing or quoted reviews."""
import sys
from pathlib import Path
import unittest
import json
from html.parser import HTMLParser
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import public_copy
import public_copy_round2
import public_copy_round3
import public_copy_round4
import public_copy_round5
import public_copy_round6
import public_copy_round7
import public_copy_round8
import public_copy_round9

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

    def test_round3_rki_scope_and_routing(self):
        before='<p>Один ученик, один час, понятная цена</p><a href="/russkij-kak-inostrannyj/" data-fxb-subject="Один ученик, один час, понятная цена">Один ученик, один час, понятная цена</a><blockquote>Один ученик, один час, понятная цена</blockquote><p>3 000 ₽, 60 минут</p>'
        after=public_copy.polish(before, public_copy_round3.revise_rki)
        self.assertIn('<p>Как проходят индивидуальные занятия</p>',after)
        self.assertIn('href="/russkij-kak-inostrannyj/" data-fxb-subject="Один ученик, один час, понятная цена"',after)
        self.assertIn('<blockquote>Один ученик, один час, понятная цена</blockquote>',after)
        self.assertIn('<p>3 000 ₽, 60 минут</p>',after)
        self.assertNotIn("online-zanyatiya",public_copy_round3.RKI_ROUTES)
        self.assertEqual(after,public_copy.polish(after,public_copy_round3.revise_rki))

    def test_round3_course_heading_scope(self):
        before='<h1 class="fxb-h1">Стандартные <span class="fxb-accent">оффлайн-занятия</span></h1>'
        self.assertEqual(public_copy_round3.polish_headings(before,"about"),before)
        self.assertEqual(public_copy_round3.polish_headings(before,"standartnye-offline"),'<h1 class="fxb-h1">Очные занятия <span class="fxb-accent">в мини-группах</span></h1>')

    def test_round4_keeps_routing_and_trial_offer(self):
        before='<p>Первый пробный онлайн-урок бесплатный. Время согласует администратор.</p><h2>Цены без наценки за город</h2><a href="/online" data-fxb-subject="Первый пробный онлайн">Первый пробный онлайн</a>'
        result=public_copy.polish(before,public_copy_round4.revise_online)
        self.assertIn('Первый пробный онлайн-урок бесплатный.',result)
        self.assertNotIn('онлайн-урок-урок',result)
        self.assertIn('<h2>Стоимость онлайн-занятий</h2>',result)
        self.assertIn('href="/online" data-fxb-subject="Первый пробный онлайн">Пробное занятие онлайн</a>',result)
        self.assertNotIn("about",public_copy_round4.ONLINE_ROUTES)
        self.assertEqual(result,public_copy.polish(result,public_copy_round4.revise_online))

    def test_round5_common_only_visitor_text(self):
        old="Перезвоним, расскажем расписание и подберём удобный формат."
        before=f'<p>{old}</p><a href="/signup" data-fxb-subject="{old}">Запись</a><input name="subject" value="{old}"><blockquote>{old}</blockquote>'
        result=public_copy.polish(before,public_copy_round5.revise_common)
        self.assertIn("Позвоним, расскажем о занятиях и предложим удобное расписание.",result)
        self.assertIn(f'data-fxb-subject="{old}"',result)
        self.assertIn(f'value="{old}"',result)
        self.assertIn(f'<blockquote>{old}</blockquote>',result)
        self.assertEqual(result,public_copy.polish(result,public_copy_round5.revise_common))
    def test_round5_split_scope(self):
        old='<h2 class="fxb-h2">К концу года ребёнок <span class="fxb-accent">сможет сам</span></h2>'
        self.assertEqual(public_copy_round5.polish_split(old,"about"),old)
        self.assertIn("Чему учимся",public_copy_round5.polish_split(old,"spotlight-2-klass"))

    def test_letter_pages_scope_and_examples(self):
        from pages_wave37 import LETTERS, page
        for i,(ch,name,sounds,words,note) in enumerate(LETTERS):
            with self.subTest(ch=ch):
                self.assertTrue(all(ch.lower() in row[0].lower() for row in words))
                self.assertIn(f"Слова с буквой {ch} для детей",str(page(i)))
                old=f'<h2>Слова на букву {ch} для детей</h2><a href="/letter" data-fxb-subject="Слова на букву {ch} для детей">Слова на букву {ch} для детей</a>'
                revise=public_copy_round6.letter_reviser(f"anglijskij-alfavit/bukva-{ch.lower()}")
                result=public_copy.polish(old,revise)
                self.assertIn(f'<h2>Слова с буквой {ch} для детей</h2>',result)
                self.assertIn(f'data-fxb-subject="Слова на букву {ch} для детей"',result)
                self.assertEqual(result,public_copy.polish(result,revise))
        self.assertIsNone(public_copy_round6.letter_reviser("about"))


    def test_vocabulary_copy_scope_and_actual_counts(self):
        r=public_copy_round7
        self.assertEqual(sum(x[1] for x in r.TOPICS.values()),455)
        self.assertEqual(r.TOPICS["semya"][1],29)
        revise=r.vocabulary_reviser("english-words/semya")
        text='<p>Для уровня A1 достаточно 25–35 самых частотных слов темы — вся наша подборка. Важно не количество, а умение использовать слово в простом предложении.</p><a href="/words" data-fxb-subject="A1">A1</a><input value="A1"><blockquote>A1</blockquote>'
        updated=public_copy.polish(text,revise)
        self.assertIn("Единого обязательного количества слов",updated)
        self.assertIn('data-fxb-subject="A1"',updated)
        self.assertIn('<input value="A1">',updated)
        self.assertIn('<blockquote>A1</blockquote>',updated)
        self.assertIsNone(r.vocabulary_reviser("about"))
        self.assertIsNone(r.age_reviser("onlajn-anglijskij-5-6-let"))

    def test_age_copy_preserves_valid_form(self):
        r=public_copy_round7
        for route,n in r.AGE_ROUTES.items():
            with self.subTest(route=route):
                from pages_wave35 import rus_years
                self.assertEqual(r.age_reviser(route)(f"Мне {n} с половиной."),f"Мне {n} с половиной {rus_years(n)}.")
        old='<s><span lang="en">I am 10 years old.</span></s>'
        self.assertEqual(r.polish_age_article_markup(old,"about"),old)
        self.assertEqual(r.polish_age_article_markup(old,"blog-mne-10-let-na-anglijskom"),'<span lang="en">I am 10 years old.</span>')


    def test_expired_offer_retains_data_but_hides_trigger(self):
        r=public_copy_round8
        before='<h2>Запишитесь на бесплатное пробное <span class="fxb-accent">до 26 сентября</span></h2><button data-fxb-subject="Неделя знакомства — Английский язык">Попробовать</button><button data-fxb-subject="Запись на занятия">Записаться</button>'
        updated=public_copy.polish(r.polish_markup(before,"nedelya-znakomstva"),r.reviser("nedelya-znakomstva"))
        self.assertIn('data-fxb-subject="Неделя знакомства — Английский язык" hidden',updated)
        self.assertIn('<button data-fxb-subject="Запись на занятия">Записаться</button>',updated)
        self.assertIn('href="/probnoe-zanyatie"',updated)
        self.assertEqual(updated,r.polish_markup(updated,"nedelya-znakomstva"))
        self.assertEqual(before,r.polish_markup(before,"about"))


    def test_quiz_result_copy_only_changes_words(self):
        r=public_copy_round9
        arr=[{"min":i*4,"max":i*4+3,"title":"old","text":"old","links":[["/p","Program"]]} for i in range(4)]
        raw='<script>window.FXB_TEST_LEVELS = '+json.dumps(arr)+';</script>'
        revised=r.polish_config(raw,"test-uroven")
        result=json.loads(revised.split(" = ",1)[1].split(";</script>",1)[0])
        self.assertEqual([(x["min"],x["max"],x["links"]) for x in result],[(x["min"],x["max"],x["links"]) for x in arr])
        self.assertIn("Ориентир",result[-1]["title"])
        self.assertEqual(raw,r.polish_config(raw,"about"))
        self.assertEqual(revised,r.polish_config(revised,"test-uroven"))


    def test_video_date_copy_does_not_invent_or_touch_known_dates(self):
        import public_copy_round10 as r
        from pages_wave43 import VIDEOS,card,human_date
        unknown=next(v for v in VIDEOS if not v["it"].get("date"))
        known=next(v for v in VIDEOS if v["it"].get("date"))
        old_unknown=card(unknown).replace("Дата съёмки не указана","23 августа 2026 года")
        old_known=card(known)
        expected=card(unknown)+old_known
        old=old_unknown+old_known
        self.assertEqual(r.polish_dates(old,"video"),expected)
        self.assertEqual(r.polish_dates(old,"about"),old)
        self.assertEqual(r.polish_dates(expected,"video"),expected)
        self.assertIn(human_date(known["it"]["date"]),old_known)
        broken=f'<a class="fxv-card" href="/{unknown["alias"]}"><span>Без даты</span></a>'+old_known
        self.assertEqual(r.polish_dates(broken,"video"),broken)
        self.assertIsNone(r.reviser("about"))


    def test_online_article_copy_scoped_and_links_preserved(self):
        import public_copy_round11 as r
        original='<p>Ребёнок заходит в Zoom по ссылке за несколько минут до начала. <a href="/online-zanyatiya" data-fxb-subject="Онлайн">Подробнее</a></p><blockquote>Ребёнок заходит в Zoom по ссылке за несколько минут до начала.</blockquote>'
        revise=r.reviser("blog-kak-prohodit-urok-onlajn")
        changed=public_copy.polish(original,revise)
        self.assertIn("Ребёнок подключается по ссылке",changed)
        self.assertIn('<a href="/online-zanyatiya" data-fxb-subject="Онлайн">Подробнее</a>',changed)
        self.assertIn('<blockquote>Ребёнок заходит в Zoom по ссылке за несколько минут до начала.</blockquote>',changed)
        self.assertEqual(public_copy.polish(changed,revise),changed)
        self.assertIsNone(r.reviser("about"))


    def test_archive_news_and_calendar_scope(self):
        import public_copy_round12 as r
        old='<p>День открытых дверей в сентябре 2026: приходите знакомиться</p><a href="/novosti-den-otkrytyh-dverej-sentyabr-2026" data-fxb-subject="Запись на занятия">День открытых дверей в сентябре 2026: приходите знакомиться</a>'
        revised=public_copy.polish(old,r.reviser("novosti"))
        self.assertIn("День открытых дверей: анонс сентября 2026 года",revised)
        self.assertIn('href="/novosti-den-otkrytyh-dverej-sentyabr-2026" data-fxb-subject="Запись на занятия"',revised)
        self.assertEqual(public_copy.polish(revised,r.reviser("novosti")),revised)
        self.assertIsNone(r.reviser("about"))
        self.assertIn("In summer или in the summer.", r.reviser("blog-vremena-goda-na-anglijskom")("In summer."))


    def test_early_registration_archive_copy_is_idempotent(self):
        import public_copy_round13 as r
        revise=r.reviser("novosti-nabor-2026-2027")
        old='<h2>Бонус за раннюю запись</h2><a href="/raspisanie" data-fxb-subject="Запись на занятия">Записаться</a>'
        revised=public_copy.polish(old,revise)
        self.assertIn("Бонус за раннюю запись в сентябре",revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIn('href="/raspisanie" data-fxb-subject="Запись на занятия"',revised)
        self.assertIsNone(r.reviser("about"))


    def test_payment_conditions_and_comparison_copy_scope(self):
        import public_copy_round14 as r
        old='<p>Оплата материнским капиталом и налоговый вычет 13% — подробнее <a href="/tseny" data-fxb-subject="Запись">на странице цен</a>.</p>'
        revise=r.reviser("probnoe-zanyatie")
        new=public_copy.polish(old,revise)
        self.assertIn("социальный налоговый вычет при соблюдении условий",new)
        self.assertNotIn("13%",new)
        self.assertIn('href="/tseny" data-fxb-subject="Запись"',new)
        self.assertEqual(public_copy.polish(new,revise),new)
        self.assertIsNone(r.reviser("policy"))


    def test_sitewide_payment_claims_keep_routing_and_conditions(self):
        import public_copy_round15 as r
        old='<p>Оплата материнским капиталом и налоговый вычет 13%.</p><button data-fxb-subject="Налоговый вычет 13%">Записаться</button>'
        rev=r.reviser("doshkolniki")
        new=public_copy.polish(old,rev)
        self.assertIn("социальный налоговый вычет при соблюдении условий",new)
        self.assertIn('data-fxb-subject="Налоговый вычет 13%"',new)
        self.assertEqual(public_copy.polish(new,rev),new)
        self.assertIsNone(r.reviser("policy"))

    def test_exam_specification_copy_is_scoped_and_preserves_links(self):
        import public_copy_round16 as r
        original='<h1>Структура ЕГЭ по английскому 2026: разделы и задания</h1><a href="/ege-anglijskij" data-fxb-subject="Подготовка к ЕГЭ">Подробнее</a>'
        revise=r.reviser("blog-struktura-ege-anglijskij")
        new=public_copy.polish(original,revise)
        self.assertIn("Структура ЕГЭ по английскому 2027: 42 задания, 82 балла",new)
        self.assertIn('href="/ege-anglijskij" data-fxb-subject="Подготовка к ЕГЭ"',new)
        self.assertEqual(public_copy.polish(new,revise),new)
        self.assertIsNone(r.reviser("policy"))

    def test_current_oral_tasks_preserve_photo_captions(self):
        import public_copy_round17 as r
        original='<table><tr><td>Монолог</td><td>Высказаться по теме с опорой на план из нескольких пунктов</td></tr><tr><td>Диалог-расспрос</td><td>Задать вопросы по условной ситуации и ответить на встречные</td></tr></table><p>Монолог на английском, как на устной части ОГЭ.</p><a href="/oge-anglijskij">Курс</a>'
        revise=r.reviser("blog-ustnaya-chast-oge")
        revised=public_copy.polish(original,revise)
        self.assertIn("<td>Ответы на вопросы опроса</td><td>Ответить на шесть вопросов телефонного опроса</td>",revised)
        self.assertIn("<td>Монолог по плану</td>",revised)
        self.assertIn("<p>Монолог на английском, как на устной части ОГЭ.</p>",revised)
        self.assertIn('href="/oge-anglijskij"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_lexicon_guidance_has_no_unfounded_ball_conversion(self):
        import public_copy_round18 as r
        original='<p>Личное письмо и эссе с аргументацией</p><a href="/ege-anglijskij" data-fxb-subject="ЕГЭ">Подготовка</a>'
        revise=r.reviser("blog-ege-na-80-ballov")
        revised=public_copy.polish(original,revise)
        self.assertIn("письменное высказывание по таблице или диаграмме",revised)
        self.assertIn('href="/ege-anglijskij" data-fxb-subject="ЕГЭ"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_current_ege_written_task_replaces_obsolete_opinion_essay(self):
        import public_copy_round19 as r
        original='<h2>Что такое эссе в формате ЕГЭ</h2><b>Противоположная точка зрения:</b><a href="/ege-anglijskij" data-fxb-subject="ЕГЭ">Курс</a>'
        revise=r.reviser("blog-esse-ege-anglijskij")
        revised=public_copy.polish(original,revise)
        self.assertIn("Что проверяют в задании 38",revised)
        self.assertIn("Сравнение и комментарий:",revised)
        self.assertIn('href="/ege-anglijskij" data-fxb-subject="ЕГЭ"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_exam_planning_scope_and_news_title(self):
        import public_copy_round20 as r
        original='<a href="/novosti-kak-podgotovitsya-k-oge-anglijskij">Как подготовиться к ОГЭ по английскому в 2026: план</a>'
        revise=r.reviser("novosti")
        revised=public_copy.polish(original,revise)
        self.assertIn("Как подготовиться к ОГЭ по английскому: план занятий",revised)
        self.assertIn('href="/novosti-kak-podgotovitsya-k-oge-anglijskij"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_shared_navigation_has_plain_russian_labels(self):
        original='<nav aria-label="Хлебные крошки"><a href="/lk" title="Вход в ЛК">Вход в ЛК</a><a href="https://max.ru/id_bot" data-fxb-subject="Max Bot">Max Bot</a><button>Написать в Max</button></nav><blockquote>Max Bot</blockquote>'
        revised=public_copy.polish(original)
        self.assertIn('aria-label="Навигация по разделам"',revised)
        self.assertIn('href="/lk" title="Личный кабинет">Личный кабинет',revised)
        self.assertIn('data-fxb-subject="Max Bot">Бот в MAX',revised)
        self.assertIn("Написать в MAX",revised)
        self.assertIn("<blockquote>Max Bot</blockquote>",revised)
        self.assertEqual(public_copy.polish(revised),revised)

    def test_halfyear_exam_course_copy_keeps_individual_route(self):
        import public_copy_round22 as r
        original='<p> — в мини-группе и индивидуально (2 500 ₽ за час), очно в Долгопрудном или онлайн. Старт — бесплатная диагностика с пробником: после неё вы получите план на оставшиеся месяцы.</p><a href="/ege-anglijskij">Подготовка</a>'
        revise=r.reviser("blog-ege-po-anglijskomu-za-polgoda")
        revised=public_copy.polish(original,revise)
        self.assertIn("индивидуально (2 500 ₽ за 60 минут)",revised)
        self.assertNotIn("мини-группе",revised)
        self.assertIn('href="/ege-anglijskij"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_online_safety_copy_keeps_links_without_service_assumptions(self):
        import public_copy_round23 as r
        original='<p>В Zoom включите зал ожидания, чтобы подключались только участники группы.</p><a href="/online-zanyatiya" data-fxb-subject="Онлайн">Курс</a>'
        revise=r.reviser("blog-onlajn-bezopasnost-rebenka")
        revised=public_copy.polish(original,revise)
        self.assertIn("Уточните у школы, как преподаватель ограничивает доступ",revised)
        self.assertIn('href="/online-zanyatiya" data-fxb-subject="Онлайн"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_primary_school_advice_avoids_fixed_progress_claim(self):
        import public_copy_round24 as r
        original='<p>За 3–4 недели при 15–20 минутах занятий в день: объём программы маленький, и это главный плюс второго класса.</p><a href="/diagnostika">Диагностика</a>'
        revise=r.reviser("blog-probely-po-anglijskomu-2-klass")
        revised=public_copy.polish(original,revise)
        self.assertIn("Точный срок заранее назвать нельзя.",revised)
        self.assertIn('href="/diagnostika"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_middle_school_guidance_has_no_fixed_timeline(self):
        import public_copy_round25 as r
        original='<p>Обычно 2–4 месяца занятий 2 раза в неделю. В 5 классе объём утраченного ещё небольшой — чем раньше начать, тем быстрее.</p><a href="/diagnostika">Диагностика</a>'
        revise=r.reviser("blog-probely-po-anglijskomu-5-klass")
        revised=public_copy.polish(original,revise)
        self.assertIn("Срок зависит от текущих знаний",revised)
        self.assertIn('href="/diagnostika"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_preschool_guidance_not_an_admissions_test(self):
        import public_copy_round26 as r
        original='<h1>Что должен уметь ребёнок перед 1 классом: чек-лист готовности</h1><a href="/preparation">Подготовка</a>'
        revise=r.reviser("blog-chto-dolzhen-umet-rebenok-pered-1-klassom")
        revised=public_copy.polish(original,revise)
        self.assertIn("Что полезно уметь ребёнку перед первым классом",revised)
        self.assertIn('href="/preparation"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_vpr_guidance_is_scoped_and_no_mandatory_english_claim(self):
        import public_copy_round27 as r
        original='<p>Обязательно в 4 классе; в 5–7 классах — по решению региона и школы. Точный график на учебный год смотрите на сайте ФИОКО и уточняйте в своей школе.</p><a href="/vpr-anglijskij">Курс</a>'
        revise=r.reviser("blog-kak-podgotovit-k-vpr")
        revised=public_copy.polish(original,revise)
        self.assertIn("на основе случайного выбора",revised)
        self.assertIn('href="/vpr-anglijskij"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_parent_learning_advice_uses_practical_and_nonprescriptive_language(self):
        import public_copy_round28 as r
        old='<h3>Месяц 1: открываем уши</h3><a href="/diagnostika" data-fxb-subject="Диагностика">Записаться</a>'
        revise=r.reviser("blog-rebenok-ne-ponimaet-anglijskij-v-shkole")
        revised=public_copy.polish(old,revise)
        self.assertIn("Первый месяц: понимание речи на слух",revised)
        self.assertIn('href="/diagnostika" data-fxb-subject="Диагностика"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_parent_support_without_pressure(self):
        import public_copy_round29 as r
        old='<h2>6 приёмов, которые реально работают</h2><a href="/mladshie-shkolniki">Курс</a>'
        revise=r.reviser("blog-motivaciya-rebenka")
        revised=public_copy.polish(old,revise)
        self.assertIn("Шесть способов поддержать интерес",revised)
        self.assertIn('href="/mladshie-shkolniki"',revised)
        self.assertEqual(public_copy.polish(revised,revise),revised)
        self.assertIsNone(r.reviser("policy"))

    def test_vpr_2027_calendar_and_grade_limits(self):
        import public_copy_round30 as r
        old='<h2>Типичные окна: чего ждать в 2026 году</h2><a href="/blog-kogda-vpr-2026">ВПР</a>'
        revise=r.reviser("blog-kogda-vpr-2026")
        new=public_copy.polish(old,revise)
        self.assertIn("Сроки и продолжительность ВПР по иностранным языкам в 2027 году",new)
        self.assertIn('href="/blog-kogda-vpr-2026"',new)
        self.assertEqual(public_copy.polish(new,revise),new)
        self.assertIsNone(r.reviser("policy"))

if __name__=='__main__': unittest.main()
