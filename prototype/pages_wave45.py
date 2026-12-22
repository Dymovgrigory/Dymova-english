# -*- coding: utf-8 -*-
"""Волна 45 (2026-11-02): посадочная «Курсы английского языка для детей».

Под общий запрос «курсы английского языка для детей»: очно в Долгопрудном и онлайн по всей
России, по возрастам, цены, программы, лучшие видео, вопросы. Только факты с сайта.
Визуальная система — как у онлайн-раздела (pages_wave44).
"""
import json
import os
from html import escape

import pages_wave44 as W44

SITE = "https://dymova-english.ru"
ALIAS = "kursy-anglijskogo-dlya-detej"
FILES = {"page_kursy_anglijskogo_dlya_detej.html": ALIAS}
ALIASES = [ALIAS]
TITLE = "Курсы английского языка для детей в Долгопрудном и онлайн — Фоксинбург"
DESC = ("Курсы английского для детей от 2 до 17 лет: мини-группы до 7 человек в Долгопрудном и онлайн из любого города. "
        "Программы по возрастам, бесплатная диагностика уровня, от 7 000 ₽ в месяц.")

AGES = [
    ("Малыши 2–3 года", "/doshkolniki", "Игровые занятия по 45 минут, 2 раза в неделю. Песни, движение, первые слова.", "7 000 ₽/мес"),
    ("Дошкольники 4–6 лет", "/doshkolniki", "Урок на английском в игре, по 60 минут. Первые фразы и подготовка к чтению.", "9 000 ₽/мес"),
    ("Подготовка к школе 5–7 лет", "/preparation", "Занятия, которые помогают спокойно пойти в первый класс.", "7 000 ₽/мес"),
    ("Младшие школьники 7–10 лет", "/mladshie-shkolniki", "Программа My Level: чтение, грамматика, речь. Помогает и со школьным английским.", "9 000 ₽/мес"),
    ("Подростки 11–17 лет", "/podrostki", "Get Involved: обсуждения, проекты, устная речь. Подготовка к ОГЭ и ЕГЭ отдельно.", "9 000 ₽/мес"),
    ("Онлайн 5–17 лет", "/online-zanyatiya", "Живые уроки в Zoom с педагогами школы из любого города России.", "9 000 ₽/мес"),
]

WHY = [
    ("Мини-группы до 7 человек", "Педагог успевает спросить каждого, ребёнок говорит на каждом уроке."),
    ("Программа на годы, а не на месяц", "Старт для малышей, My Level 1–4 для школьников, Get Involved до B2 для подростков."),
    ("Уровень определяет методист", "Бесплатная диагностика до записи: подбираем группу по уровню, а не по номеру класса."),
    ("Родители видят результат", "Видео-отчёты, открытые уроки и тесты. Домашка — в приложении, с подсказками."),
    ("Документы школы", "Лицензия № Л035-01255-50/01387611, оплата маткапиталом, налоговый вычет 13%."),
    ("Рядом и онлайн", "Два филиала в Долгопрудном, на Лихачёвском и Ракетостроителей, и онлайн-группы для других городов."),
]

CHOOSE = [
    "Сколько детей в группе. Если больше 10, говорить ребёнок будет мало.",
    "Есть ли программа на год и дальше, а не только набор тем.",
    "Проверяют ли уровень до записи, бесплатно и без обязательств.",
    "Как школа рассказывает родителям о результатах: отчёты, открытые уроки, тесты.",
    "Есть ли лицензия и договор: от этого зависит маткапитал и налоговый вычет.",
]

FAQ = [
    ("С какого возраста можно записать ребёнка на английский?",
     "В очные группы в Долгопрудном — с 2 лет. Малыши 2–3 лет занимаются по 45 минут, дошкольники 4–6 лет — по 60 минут. Онлайн-группы — с 5 лет."),
    ("Сколько стоят курсы английского для детей?",
     "Группы малышей 2–3 лет — 7 000 ₽ в месяц. Мини-группы для дошкольников, школьников и онлайн — 9 000 ₽ в месяц, при оплате за учебный год очные группы стоят 8 200 ₽ в месяц. Диагностика бесплатная. Очный пробный урок — 1 125 ₽, первый пробный онлайн-урок — бесплатно."),
    ("Сколько раз в неделю проходят занятия?", "Два раза в неделю. Есть утренние, дневные и вечерние группы."),
    ("Что если ребёнок никогда не учил английский?", "Ничего страшного: начнём с диагностики и подберём группу для начинающих."),
    ("Можно ли заниматься, если мы живём не в Долгопрудном?", "Да, для этого есть онлайн-группы: живые уроки в Zoom с педагогами школы, из любого города России."),
    ("Можно ли оплатить маткапиталом?", "Да. У школы государственная лицензия, поэтому можно платить материнским капиталом и вернуть 13% через налоговый вычет."),
]


def _best_videos(n=6):
    import pages_wave43 as W43
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media", "featured_videos.json")
    ids = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []
    return [W43.BY_ID[i] for i in ids if i in W43.BY_ID][:n]


def page():
    url = SITE + "/" + ALIAS
    z = lambda label, subj: W44.zay(label, subj).replace('data-fxb-window="Онлайн-школа"', 'data-fxb-window="Курсы английского для детей"')
    ages = "".join('<a class="fxo-age" href="%s"><div><b style="font-size:19px">%s</b><span>%s</span>'
                   '<span style="margin-top:10px;font-weight:800;color:#662d92;font-size:16px">%s</span><em>Подробнее →</em></div></a>'
                   % (u, escape(t), escape(d), escape(p)) for t, u, d, p in AGES)
    why = "".join('<div class="fxo-step"><b>%s</b><p>%s</p></div>' % (escape(a), escape(b)) for a, b in WHY)
    vids = W44.video_cards(_best_videos())
    faq = "".join('<details><summary>%s</summary><p>%s</p></details>' % (escape(q), escape(a)) for q, a in FAQ)
    choose = "".join("<li>%s</li>" % escape(c) for c in CHOOSE)
    h = [W44.CSS,
         '<style>.fxo .fxo-steps.why{counter-reset:none}.fxo .fxo-steps.why .fxo-step::before{content:"✓"}'
         '.fxo-check li{margin:0 0 10px;line-height:1.6;font-size:16px}.fxo .fxo-ages.six,.fxo .fxo-steps.why{grid-template-columns:repeat(3,1fr)}'
         '@media(max-width:980px){.fxo .fxo-ages.six,.fxo .fxo-steps.why{grid-template-columns:1fr 1fr}}@media(max-width:560px){.fxo .fxo-ages.six,.fxo .fxo-steps.why{grid-template-columns:1fr}}</style>',
         '<div class="fxo">',
         '<section class="fxo-hero"><div class="fxo-wrap">',
         '<div class="fxo-crumbs"><a href="/">Главная</a> › Курсы английского для детей</div>',
         '<div class="fxo-hero-grid"><div>',
         '<span class="fxo-kick">Языковая школа Фоксинбург</span>',
         '<h1>Курсы английского языка для детей</h1>',
         '<p class="fxo-lead">Мини-группы до 7 человек для детей от 2 до 17 лет. Очно в Долгопрудном и онлайн из любого города России. '
         'Начинаем с бесплатной диагностики: смотрим уровень и подбираем группу.</p>',
         '<div class="fxo-price"><b>от 7 000 ₽</b><span>в месяц · 2 занятия в неделю</span></div>',
         '<div class="fxo-btns">%s<a class="fxo-btn ghost" href="#ages">Выбрать возраст</a></div>' % z("Записаться на бесплатную диагностику", "Курсы для детей: диагностика"),
         '</div><div class="fxo-art">%s</div></div></div></section>' % W44.img("hero", "Иллюстрация: учебный уголок для занятий английским", eager=True),
         '<section class="fxo-sec" id="ages"><div class="fxo-wrap fxo-rv"><h2>Курсы английского по возрастам</h2>'
         '<p class="fxo-sub">Для каждого возраста своя программа и длительность урока. Точную группу подберём на диагностике.</p>'
         '<div class="fxo-ages six">%s</div></div></section>' % ages,
         '<section class="fxo-sec alt"><div class="fxo-wrap fxo-rv"><h2>Почему родители выбирают Фоксинбург</h2>'
         '<p class="fxo-sub">Рейтинг 5,0 на Яндекс Картах у обоих филиалов и награда «Хорошее место 2026».</p>'
         '<div class="fxo-steps why">%s</div></div></section>' % why,
         ]
    if vids:
        h.append('<section class="fxo-sec"><div class="fxo-wrap fxo-rv"><h2>Наши ученики читают и говорят по-английски</h2>'
                 '<p class="fxo-sub">Ролики с настоящих уроков. Все видео — в разделе <a href="/video">«Видео с уроков»</a>.</p>'
                 '<div class="fxo-vids">%s</div></div></section>' % vids)
    h += [
        '<section class="fxo-sec alt"><div class="fxo-wrap fxo-two fxo-rv"><div class="fxo-txt"><h2>Очно в Долгопрудном или онлайн</h2>'
        '<p>Очные группы занимаются в двух филиалах в микрорайоне Центральный: Лихачёвский проспект, 76к1 и проспект Ракетостроителей, 9к3. '
        'Открыты по будням с 9:00 до 21:00, в субботу с 10:00 до 16:00.</p>'
        '<p>Если вы живёте в другом городе, подойдут <a href="/online-zanyatiya">онлайн-занятия</a>: тот же урок с педагогом школы, '
        'мини-группа и 60 минут, только в Zoom.</p>'
        '<p>Цены на все программы — на странице <a href="/tseny">«Цены»</a>, расписание групп — в <a href="/raspisanie">«Расписании»</a>.</p></div>'
        '<div class="fxo-txt"><h2>Как выбрать курсы английского для ребёнка</h2><ol class="fxo-check">%s</ol>'
        '<p>Подробнее — в статье <a href="/blog-kak-vybrat-kursy">«Как выбрать курсы английского»</a>.</p></div></div></section>' % choose,
        '<section class="fxo-sec"><div class="fxo-wrap fxo-rv fxo-faq"><h2>Частые вопросы</h2>%s</div></section>' % faq,
        '<section class="fxo-sec" style="padding-top:0"><div class="fxo-wrap"><div class="fxo-cta fxo-rv"><div><h2>Начните с бесплатной диагностики</h2>'
        '<p>Методист посмотрит уровень ребёнка и подберёт группу. Записываться сразу не обязательно.</p></div>%s</div></div></section>'
        % z("Записаться", "Курсы для детей: диагностика (низ страницы)"),
        '</div>', W44.JS,
        W44.jsonld({"@context": "https://schema.org", "@type": "WebPage", "name": TITLE, "url": url, "description": DESC}),
        W44.jsonld({"@context": "https://schema.org", "@type": "Course", "name": "Курсы английского языка для детей",
                    "description": DESC, "inLanguage": "ru",
                    "provider": {"@type": "EducationalOrganization", "name": "Фоксинбург", "url": SITE},
                    "hasCourseInstance": [{"@type": "CourseInstance", "courseMode": "onsite", "location": "Долгопрудный"},
                                          {"@type": "CourseInstance", "courseMode": "online"}],
                    "offers": {"@type": "AggregateOffer", "lowPrice": "7000", "highPrice": "9000", "priceCurrency": "RUB",
                               "url": url, "availability": "https://schema.org/InStock"}}),
        W44.jsonld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Главная", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Курсы английского для детей", "item": url}]}),
        W44.jsonld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}),
    ]
    return "\n".join(h)


def after_write(out_dir):
    for fname in FILES:
        open(os.path.join(out_dir, fname), "w", encoding="utf-8").write(page())
    return len(FILES)
