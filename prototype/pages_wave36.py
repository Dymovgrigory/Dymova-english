# -*- coding: utf-8 -*-
"""Волна 36 (30.10.2026): настоящие отзывы с Яндекс.Карт на коммерческих страницах.

1. На /otzyvy блок «О чём чаще всего пишут родители» был собран из
   обобщённых формулировок, оформленных как цитаты. Заменяем его на
   дословные фрагменты реальных отзывов из карточек филиалов на Яндекс.Картах
   (имя как в карточке, дата, филиал, ссылка на источник).
2. На коммерческие страницы под запросы Долгопрудного (репетитор, взрослые,
   подготовка к школе, курсы, ОГЭ/ЕГЭ, дошкольники, младшие школьники,
   подростки, цены) добавляем блок «Отзывы родителей» с подходящими
   по теме отзывами и блок «Где заниматься в Долгопрудном».

Тексты отзывов — короткие фрагменты, без правок по смыслу (только сокращение
с многоточием). JSON-LD Review не добавляем: самоопубликованные отзывы о
своей организации поисковики не показывают и могут счесть спамом.
"""

L = "Лихачёвский пр-т, 76к1"
R = "пр-т Ракетостроителей, 9к3"
URL_L = "https://yandex.ru/maps/org/foksinburg/162408588499/reviews/"
URL_R = "https://yandex.ru/maps/org/foksinburg/112008441352/reviews/"

REVIEWS = {
    "lutova": ("Екатерина Лутова", "29 октября 2026", L, URL_L,
               "Сын на 2 году обучения. Выстроен эффективный процесс обучения. Результат виден. … Для этого клуб предлагает очень удобное приложение, в котором ребёнок тренируется не только в звуковом запоминании слов, но и в их правильном написании."),
    "olga": ("Olga P.", "25 октября 2026", L, URL_L,
             "Школа находится очень близко к дому, администратор всегда готова подобрать расписание занятий даже очень занятым детям. … Сами занятия проходят очень эффективно, дети перестали бояться говорить на английском."),
    "ekaterina_p": ("Екатерина П.", "22 октября 2026", R, URL_R,
                    "Познакомились с этим местом в сентябре этого года; до этого занимались в другой школе языков) Дочери очень понравилось тестирование, потом мы пришли на пробное занятие, и в итоге остались. … Это лучшая языковая студия (мне есть с чем сравнить!)"),
    "eva": ("Ева Серенко", "24 октября 2026", R, URL_R,
            "Ребёнку очень нравится её учительница. Она задаёт очень интересные, крутые и красивые ДЗ и понятно объясняет на уроке)"),
    "batya": ("Батя", "24 октября 2026", L, URL_L,
              "Ребенок ходит с удовольствием, и к концу года можно точно сказать, что есть хороший результат. … Всегда помогают со всеми вопросами. Однозначно, рекомендую школу!"),
    "nadin": ("Nadin", "16 октября 2026", L, URL_L,
              "Здесь учат не только английскому, но и китайскому, и испанскому. … Помещение большое, много учебных классов, хорошо оборудованы. … Учителя-умнички, вовлекают ребенка в любые активности. И, что самое главное, работают на результат."),
    "alla": ("Алла", "3 июня 2026", L, URL_L,
             "Очень хорошая школа!!! Особо хочется отметить подготовку к ЕГЭ, дают хорошую базу! Интересный подход к маленьким ученикам с применением игровых методов."),
    "elena_b": ("Елена Б.", "3 июня 2026", L, URL_L,
                "Хочется отметить высокий профессионализм преподавателей. Очень хорошо дают материал, умеют увлечь детей. И в общем в школе комфортная дружелюбная обстановка."),
    "elena_p": ("Елена П", "1 июня 2026", L, URL_L,
                "Супер педагоги и руководство! Ребёнок втянут в изучение языка, самый лучший показатель — оценка 5 в школе и желание ходить в любую погоду"),
    "savvon": ("Инна Саввон", "31 мая 2026", L, URL_L,
               "Сын с удовольствием занимается. Самое главное у него самого появилось желание изучать английский язык, благодаря педагогам. Я вижу его желание и прогресс."),
    "radonezh": ("Елена Радонежская", "23 октября 2025", R, URL_R,
                 "Ребенок занимается несколько месяцев. Все нравится — и преподавательский состав, и система преподнесения информации. Ребенку 5 лет. На занятиях много интерактива. Для этого возраста — самое то."),
    "kalmanovich": ("Инна Кальманович", "21 октября 2025", R, URL_R,
                    "Занятия проходят в непринуждённой игровой атмосфере. Педагог Альбина прекрасно находит подход к каждому ребенку. Все занятие проходит на английском языке."),
    "liliya": ("Лилия Т.", "21 октября 2025", R, URL_R,
               "Ребенок ходит на английский уже второй год. Группа 6-7 человек, занятие проходит в игровой форме на английском языке. Часто меняется деятельность в течение одного занятия, которое длится 1 час. Занятия тематические. Рекомендую."),
    "karina": ("Карина Сар", "23 мая 2026", R, URL_R,
               "Были на дне открытых дверей, детям очень понравился пробный урок, родителям информация предоставлена очень подробно относительно занятий и организации всего учебного процесса."),
    "dudko": ("Фёдор Дудко", "21 октября 2025", R, URL_R,
              "Очень хорошая школа. Очень хорошее обучение. Я считаю, лучшая языковая школа в Долгопрудном."),
    "ekaterina_sh": ("Екатерина Ш.", "22 октября 2025", R, URL_R,
                     "Сыну очень нравится заниматься, ходит туда с удовольствием, имеется обратная связь от учителя, своё приложение, где отрабатываются новые слова и грамматика. Всем советую!"),
}

CSS = ('<style>.fxb-revs{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:16px;margin:10px 0 14px}'
       '.fxb-rev{margin:0;background:#fff;border:1px solid rgba(57,40,82,.1);border-radius:18px;padding:20px 22px;'
       'box-shadow:0 10px 30px -18px rgba(57,40,82,.35);display:flex;flex-direction:column;gap:10px}'
       '.fxb-article-body blockquote.fxb-rev{padding:20px 22px!important;margin:0!important;border-left:4px solid #662d92!important;font-style:normal}'
       '.fxb-rev-stars{color:#f5b301;letter-spacing:2px;font-size:15px}'
       '.fxb-rev p{margin:0;font-size:15px;line-height:1.6;color:#2a2238}'
       '.fxb-rev footer{margin-top:auto;font-size:13px;color:#6f6280}'
       '.fxb-rev footer b{color:#392852}.fxb-rev footer a{color:#662d92}'
       '.fxb-rev-sum{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;margin:0 0 6px;font-weight:700;color:#392852}'
       '.fxb-rev-sum span{background:#f4effa;border-radius:100px;padding:6px 14px!important;font-size:14px}'
       '.fxb-where{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin:10px 0}'
       '.fxb-where div{background:#faf8fd;border:1px solid rgba(102,45,146,.08);border-radius:16px;padding:18px 20px}'
       '.fxb-where h3{margin:0 0 6px;font-size:17px;color:#392852}.fxb-where p{margin:0 0 4px}</style>')


def card(key):
    n, d, br, url, t = REVIEWS[key]
    return (f'<blockquote class="fxb-rev"><div class="fxb-rev-stars" aria-label="Оценка 5 из 5">★★★★★</div>'
            f'<p>«{t}»</p><footer><b>{n}</b> · {d}<br>{br} · <a href="{url}" target="_blank" rel="noopener">отзыв на Яндекс.Картах</a></footer></blockquote>')


def reviews_section(title, keys, light=False):
    bg = " fxb-bg-light" if light else ""
    return (f'<section class="fxb-section{bg}"><div class="fxb-wrap"><div class="fxb-article-body">{CSS}'
            f'<h2>{title}</h2>'
            '<div class="fxb-rev-sum"><span>★ 5,0 — Лихачёвский, 76к1</span><span>★ 5,0 — Ракетостроителей, 9к3</span>'
            '<span>«Хорошее место 2026» на Яндекс.Картах</span></div>'
            '<div class="fxb-revs">' + "".join(card(k) for k in keys) + '</div>'
            f'<p>Все отзывы открыты: <a href="{URL_L}" target="_blank" rel="noopener">Лихачёвский проспект, 76к1</a> · '
            f'<a href="{URL_R}" target="_blank" rel="noopener">проспект Ракетостроителей, 9к3</a>. Фрагменты приведены без изменений, сокращения отмечены «…».</p>'
            '</div></div></section>')


WHERE = ('<section class="fxb-section"><div class="fxb-wrap"><div class="fxb-article-body">'
         '<h2>Где заниматься в Долгопрудном</h2>'
         '<div class="fxb-where">'
         '<div><h3>Лихачёвский проспект, 76к1</h3><p>Филиал с большими классами, лагерем и праздниками.</p>'
         '<p><a href="tel:+79939232309">8 993 923-23-09</a> · пн–пт 9:00–21:00, сб 10:00–16:00</p></div>'
         '<div><h3>Проспект Ракетостроителей, 9к3</h3><p>Филиал с утренними, дневными и вечерними группами.</p>'
         '<p><a href="tel:+79167323169">8 916 732-31-69</a> · пн–пт 9:00–21:00, сб 10:00–16:00</p></div>'
         '</div>'
         '<p>Свободные места по дням и времени — на странице <a href="/raspisanie">расписания</a>. '
         'Записаться можно и через Госуслуги — <a href="/blog-zapis-cherez-gosuslugi-i-navigator">инструкция</a>. '
         'Перед стартом — <a href="/diagnostika">бесплатная диагностика</a> с методистом.</p>'
         '</div></div></section>')

TARGETS = {
    "page_repetitor.html": ("Отзывы родителей о педагогах Фоксинбурга", ["olga", "ekaterina_p", "lutova", "ekaterina_sh"]),
    "page_anglijskij_dlya_vzroslyh.html": ("Что пишут о школе на Яндекс.Картах", ["elena_b", "nadin", "batya", "dudko"]),
    "page_preparation.html": ("Отзывы родителей дошкольников", ["radonezh", "kalmanovich", "karina", "liliya"]),
    "page_kursy_v_dolgoprudnom.html": ("Отзывы о курсах в Долгопрудном", ["nadin", "ekaterina_p", "olga", "dudko"]),
    "page_oge_anglijskij.html": ("Отзывы родителей", ["alla", "elena_p", "lutova"]),
    "page_ege_anglijskij.html": ("Отзывы родителей", ["alla", "elena_b", "batya"]),
    "page_doshkolniki.html": ("Отзывы родителей малышей", ["radonezh", "kalmanovich", "liliya"]),
    "page_mladshie_shkolniki.html": ("Отзывы родителей младших школьников", ["eva", "elena_p", "savvon", "lutova"]),
    "page_podrostki.html": ("Отзывы родителей подростков", ["alla", "batya", "olga"]),
    "page_tseny.html": ("За что родители платят — их словами", ["lutova", "olga", "ekaterina_p"]),
    "page_raspisanie.html": ("Отзывы о школе", ["olga", "batya", "nadin"]),
}

OTZYVY_KEYS = ["lutova", "olga", "ekaterina_p", "batya", "nadin", "alla", "elena_b", "elena_p",
               "savvon", "radonezh", "kalmanovich", "liliya", "eva", "karina", "dudko", "ekaterina_sh"]


def _fix_otzyvy(PAGES):
    p = PAGES.get("page_otzyvy.html")
    if not p:
        return False
    out = []
    done = False
    for s in p.get("extra_sections", []):
        a = s.find("<h2>О чём чаще всего пишут родители</h2>")
        b = s.find("<h2>Где почитать отзывы полностью</h2>")
        if a >= 0 and b > a:
            block = (CSS + "<h2>Что пишут родители: настоящие отзывы</h2>"
                     "<p>Дословные фрагменты отзывов из карточек наших филиалов на Яндекс.Картах — с именем автора, как оно указано в карточке, датой и ссылкой на источник.</p>"
                     '<div class="fxb-revs">' + "".join(card(k) for k in OTZYVY_KEYS) + "</div>")
            s = s[:a] + block + s[b:]
            done = True
        out.append(s)
    p["extra_sections"] = out
    return done


def apply(PAGES):
    res = {"otzyvy": _fix_otzyvy(PAGES)}
    for key, (title, keys) in TARGETS.items():
        p = PAGES.get(key)
        if not p:
            res[key] = "nf"
            continue
        ex = list(p.get("extra_sections") or [])
        ex = [s for s in ex if "fxb-revs" not in s and "Где заниматься в Долгопрудном" not in s]
        ex = [reviews_section(title, keys), WHERE] + ex
        p["extra_sections"] = ex
        res[key] = "ok"
    return res
