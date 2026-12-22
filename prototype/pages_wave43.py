# -*- coding: utf-8 -*-
"""Волна 43 (2026-10-31): отдельная страница для каждого видео + раздел /video.

Google показывает в видеопоиске ролики со страниц, где видео — главное содержимое
(watch page). Поэтому каждый ролик школы получает свою страницу /video/<slug> с
VideoObject-разметкой, а /video собирает все ролики по темам. Блоки «Как это выглядит
у нас на занятиях» на остальных страницах ссылаются на эти страницы.

Тексты — только то, что известно о школе (мини-группы до 7 человек, филиалы и т. п.)
и то, что видно в кадре. Ничего не выдумываем.
"""
import hashlib
import os
import json
import re
from html import escape
from urllib.parse import quote

import media_library as ML

SITE = "https://dymova-english.ru"

# понятные названия старых роликов без подписи
LEGACY_TITLE = {
    "no-date-other/Spell and guess": "Игра Spell and guess: дети диктуют слово по буквам",
    "no-date-other/Describe and guess an animal ": "Игра Describe and guess: описываем животное по-английски",
    "no-date-other/Ask and answer in pairs": "Работа в парах: вопросы и ответы на английском",
    "no-date-other/Flashlight ": "Игра Flashlight: называем слово на карточке",
    "no-date-other/фразы": "Отрабатываем английские фразы в диалоге",
    "no-date-other/педагог": "Педагог ведёт урок английского в мини-группе",
    "no-date-other/Foxinburg_8_23_2026_0_19_21_contentcore.xyz": "Фрагмент урока английского в мини-группе",
    "no-date-other/Foxinburg_8_23_2026_1_10_13_contentcore.xyz": "Ещё один фрагмент урока английского в мини-группе",
}
SKIP = {"2025-08-14-other/-8391618677121079480"}  # юмористический ролик, не про учёбу

# тема → (название раздела, ссылка на программу, подпись ссылки, абзац о теме)
TOPICS = {
    "preschool": ("Дошкольники 2–6 лет", "/doshkolniki", "Английский для дошкольников",
                  "Так проходят занятия у малышей. Урок идёт на английском, в нём много движения, песен и игр. В группе не больше 7 детей."),
    "kids-lesson": ("Уроки для школьников", "/mladshie-shkolniki", "Английский для младших школьников",
                    "Фрагмент обычного урока в мини-группе. Дети много говорят сами, а педагог подсказывает и поправляет. В группе не больше 7 человек."),
    "kids-game": ("Игры на уроках", "/mladshie-shkolniki", "Английский для младших школьников",
                  "Игры у нас часть урока. На них дети повторяют слова и фразы и не устают за час занятия."),
    "speaking": ("Говорим по-английски", "/razgovornyj-anglijskij", "Разговорный английский",
                 "На уроке дети много говорят: отвечают на вопросы, рассказывают о себе и о своих работах."),
    "reading": ("Курс чтения", "/reading", "Курс по чтению",
                "На курсе чтения дети учатся читать по-английски по звукам (Phonics): от букв к словам, потом к коротким текстам."),
    "grammar": ("Грамматика", "/grammar", "Курс по грамматике",
                "Правило разбираем на примерах и сразу пробуем в речи: ученики составляют свои предложения у доски и в тетради."),
    "teens-lesson": ("Подростки", "/podrostki", "Английский для подростков",
                     "Занятие подростковой группы. Обсуждаем темы, читаем, пишем и много говорим на английском."),
    "teens-speaking": ("Подростки", "/podrostki", "Английский для подростков",
                       "Подростки отвечают и выступают на английском: так тренируется устная речь."),
    "teens-project": ("Подростки", "/podrostki", "Английский для подростков",
                      "Проекты на английском: плакаты, выступления, сценки. Ученики готовят их сами и защищают перед группой."),
    "exam-speaking": ("Подготовка к ОГЭ и ЕГЭ", "/oge-anglijskij", "Подготовка к ОГЭ по английскому",
                      "Тренируем устную часть экзамена: монолог и ответы на вопросы, как на ОГЭ."),
    "exam-writing": ("Подготовка к ОГЭ и ЕГЭ", "/oge-anglijskij", "Подготовка к ОГЭ по английскому",
                     "Письменные задания в формате экзамена: грамматика, лексика, письмо."),
    "online": ("Онлайн-занятия", "/online-zanyatiya", "Онлайн-занятия",
               "Онлайн-урок идёт по видеосвязи. Педагог видит ученика, задаёт вопросы и сразу поправляет."),
    "chinese": ("Китайский язык", "/kitajskij-yazyk", "Китайский язык",
                "Урок китайского языка в Фоксинбурге. Занимаемся в мини-группах."),
    "german": ("Немецкий язык", "/nemeckij-yazyk", "Немецкий язык",
               "Урок немецкого языка в Фоксинбурге. Немецкий ведём в мини-группах, как и английский."),
    "newyear": ("Праздники", "/prazdniki", "Праздники в школе",
                "Новогодний праздник в Фоксинбурге."),
    "halloween": ("Праздники", "/prazdniki", "Праздники в школе", "Хеллоуин в Фоксинбурге."),
    "party": ("Праздники", "/prazdniki", "Праздники в школе", "Праздник в Фоксинбурге."),
    "masterclass": ("Мастер-классы", "/meropriyatiya", "Мероприятия школы", "Мастер-класс в Фоксинбурге."),
    "academy": ("Академии на каникулах", "/letnyaya-akademiya", "Летняя Академия",
                "Смена Академии на каникулах: занятия, игры и мастер-классы на английском."),
    "spring-academy": ("Академии на каникулах", "/vesennyaya-akademiya-2026", "Весенняя Академия 2026",
                       "Весенняя Академия: смена на каникулах с занятиями и мастер-классами."),
    "graduation": ("Выпускной", "/vypusknoj-2026", "Выпускной 2026", "Выпускной праздник школы Фоксинбург."),
    "certificates": ("Выпускной", "/vypusknoj-2026", "Выпускной 2026", "Ученики получают сертификаты в конце учебного года."),
    "reviews": ("Отзывы родителей", "/otzyvy", "Отзывы о школе", "Родитель ученика рассказывает о занятиях в Фоксинбурге."),
}
ORDER = ["preschool", "kids-lesson", "kids-game", "speaking", "reading", "grammar", "teens-lesson", "teens-speaking",
         "teens-project", "exam-speaking", "exam-writing", "online", "chinese", "german", "newyear", "halloween", "party",
         "masterclass", "academy", "spring-academy", "graduation", "certificates", "reviews"]

TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
              ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "j", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u", "f",
               "h", "c", "ch", "sh", "shch", "", "y", "", "e", "yu", "ya"]))
MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]


def translit(s):
    s = "".join(TR.get(c, c) for c in s.lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return "-".join(s.split("-")[:7])


def topic_of(it):
    tags = it.get("tags", [])
    tg = next((t[3:] for t in tags if t.startswith("tg-")), None)
    if tg:
        return tg
    for t, k in (("new-year", "newyear"), ("halloween", "halloween"), ("summer-academy", "academy"),
                 ("spring-academy", "spring-academy"), ("graduation", "graduation"), ("reviews", "reviews"),
                 ("classes", "kids-game")):
        if t in tags:
            return k
    return "party"


def title_of(it):
    if it.get("title_override"):
        return it["alt"]
    return LEGACY_TITLE.get(it["id"]) or it.get("alt") or "Видео школы Фоксинбург"


def upload_date(it):
    return it.get("date") or ML.video_meta(it["src"]).get("uploadDate") or "2026-08-23"


def human_date(d):
    y, m, dd = d.split("-")
    return "%d %s %s года" % (int(dd), MONTHS[int(m) - 1], y)


def _frozen():
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media", "video_aliases.json")
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}


FROZEN = _frozen()  # адреса страниц роликов не меняются при смене названия


def _videos():
    out, seen_titles = [], {}
    for it in ML.load_manifest()["items"]:
        if it.get("type") != "video" or not it.get("poster") or it["id"] in SKIP:
            continue
        t = title_of(it)
        n = seen_titles.get(t, 0) + 1
        seen_titles[t] = n
        title = t if n == 1 else "%s (видео %d)" % (t, n)
        h = hashlib.md5(it["id"].encode("utf-8")).hexdigest()[:5]
        alias = FROZEN.get(it["id"]) or "video/%s-%s" % (translit(title), h)
        out.append({"it": it, "title": title, "topic": topic_of(it), "date": upload_date(it), "alias": alias})
    out.sort(key=lambda v: v["date"], reverse=True)
    return out


VIDEOS = _videos()
BY_ID = {v["it"]["id"]: v for v in VIDEOS}
HUB = "video"
FILES = {"page_video_hub.html": HUB}
for _v in VIDEOS:
    FILES["page_" + _v["alias"].replace("/", "__").replace("-", "_") + ".html"] = _v["alias"]
ALIASES = list(FILES.values())


def watch_url(item_id):
    v = BY_ID.get(item_id)
    return "/" + v["alias"] if v else None


def media_url(p):
    return "/media/" + quote(p.lstrip("/"))


CSS = """<style>
.fxv{font-family:'Montserrat',Arial,sans-serif;color:#241a36}
.fxv-hero{background:linear-gradient(135deg,#392852 0%,#662d92 60%,#7b4fc0 100%);color:#fff;padding:40px 20px 34px}
.fxv-in{max-width:1100px;margin:0 auto}
.fxv-crumbs{font-size:13px;opacity:.85;margin-bottom:10px}.fxv-crumbs a{color:#fff}
.fxv h1{font-size:clamp(24px,3.4vw,38px);line-height:1.15;margin:0 0 10px;font-weight:800}
.fxv-sub{margin:0;font-size:16px;opacity:.92;max-width:720px}
.fxv-main{max-width:1100px;margin:0 auto;padding:28px 20px 10px;display:grid;grid-template-columns:minmax(0,420px) 1fr;gap:32px;align-items:start}
.fxv-main.is-land{grid-template-columns:minmax(0,640px) 1fr}
.fxv-main video{width:100%;max-height:78vh;border-radius:18px;background:#1b1430;box-shadow:0 18px 40px -22px rgba(57,40,82,.6)}
.fxv-txt p{font-size:16px;line-height:1.65;margin:0 0 14px}
.fxv-btn{display:inline-block;background:#fcf951;color:#241a36;font-weight:700;padding:13px 22px;border-radius:999px;text-decoration:none;margin:6px 8px 0 0}
.fxv-btn.sec{background:#f1eaf8;color:#392852}
.fxv-sec{max-width:1100px;margin:0 auto;padding:22px 20px 30px}
.fxv-sec h2{font-size:clamp(20px,2.6vw,28px);margin:0 0 14px;font-weight:800}
.fxv-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px}
.fxv-card{display:block;text-decoration:none;color:#241a36}
.fxv-card img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:14px;background:#efe9f6;display:block}
.fxv-card span{display:block;font-size:13.5px;font-weight:600;line-height:1.35;margin-top:7px}
.fxv-card small{color:#6f6280;font-weight:500}
.fxv-toc{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0}.fxv-toc a{background:rgba(255,255,255,.15);color:#fff;padding:7px 13px;border-radius:999px;font-size:13.5px;text-decoration:none}
@media(max-width:760px){.fxv-main,.fxv-main.is-land{grid-template-columns:1fr}.fxv-grid{grid-template-columns:repeat(2,1fr)}}
</style>"""


def card(v):
    it = v["it"]
    return ('<a class="fxv-card" href="/%s"><img src="%s" alt="%s" loading="lazy" decoding="async">'
            '<span>%s</span><small>%s</small></a>') % (v["alias"], escape(media_url(it["poster"]), quote=True),
                                                     escape(v["title"], quote=True), escape(v["title"]), human_date(v["date"]))


def jsonld(obj):
    return '<script type="application/ld+json">%s</script>' % json.dumps(obj, ensure_ascii=False)


def crumbs(items):
    nav = " › ".join('<a href="%s">%s</a>' % (u, n) if u else escape(n) for n, u in items)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + (u or "")} for i, (n, u) in enumerate(items) if u or i == len(items) - 1]}
    return '<div class="fxv-crumbs">%s</div>' % nav, jsonld(ld)


def watch_page(v):
    it = v["it"]
    sec, link, link_label, about = TOPICS.get(v["topic"], TOPICS["party"])
    is_online = v["topic"] == "online"
    where = "Онлайн-занятие школы Фоксинбург." if is_online else "Снято в школе Фоксинбург в Долгопрудном."
    desc = "%s. %s %s" % (v["title"], where, about)
    nav, bld = crumbs([("Главная", "/"), ("Видео", "/video"), (v["title"], None)])
    land = " is-land" if it.get("orientation") == "landscape" else ""
    dur = it.get("duration")
    dur_txt = ""
    if dur:
        d = int(round(float(dur)))
        dur_txt = " Длительность %d:%02d." % (d // 60, d % 60)
    related = [x for x in VIDEOS if x["topic"] == v["topic"] and x is not v][:6]
    if len(related) < 6:
        related += [x for x in VIDEOS if x is not v and x not in related and TOPICS.get(x["topic"], ("",))[0] == sec][:6 - len(related)]
    if len(related) < 6:
        related += [x for x in VIDEOS if x is not v and x not in related][:6 - len(related)]
    h = [CSS, '<div class="fxv">',
         '<section class="fxv-hero"><div class="fxv-in">', nav,
         '<h1>%s</h1>' % escape(v["title"]),
         '<p class="fxv-sub">%s %s</p>' % (where, "Дата съёмки: " + human_date(v["date"]) + "." if it.get("date") else ""),
         '</div></section>',
         '<section class="fxv-main%s">' % land,
         '<video controls playsinline preload="metadata" poster="%s"><source src="%s" type="video/mp4"></video>'
         % (escape(media_url(it["poster"]), quote=True), escape(media_url(it["src"]), quote=True)),
         '<div class="fxv-txt"><p>%s%s</p>' % (escape(about), dur_txt),
         '<p>Подробнее о занятиях: <a href="%s">%s</a>. Все ролики школы собраны на странице <a href="/video">«Видео»</a>.</p>' % (link, link_label),
         '<p>Хотите посмотреть, как это будет у вашего ребёнка? Приходите на бесплатную диагностику: педагог посмотрит уровень и подберёт группу.</p>',
         '<a class="fxv-btn" data-fxb-zayavka data-fxb-subject="Запись после просмотра видео" data-fxb-window="Страница видео" role="button" tabindex="0">Записаться на диагностику</a>',
         '<a class="fxv-btn sec" href="%s">%s</a></div>' % (link, link_label),
         '</section>',
         '<section class="fxv-sec"><h2>Ещё видео по теме «%s»</h2><div class="fxv-grid">%s</div></section>' % (escape(sec), "".join(card(x) for x in related)),
         '</div>',
         ML.video_jsonld(it, v["title"], {"description": desc, "embedUrl": SITE + "/" + v["alias"]}),
         bld,
         jsonld({"@context": "https://schema.org", "@type": "WebPage", "name": v["title"], "url": SITE + "/" + v["alias"],
                 "description": desc[:300]})]
    return "\n".join(h)


def hub_page():
    groups = {}
    for v in VIDEOS:
        sec = TOPICS.get(v["topic"], TOPICS["party"])[0]
        groups.setdefault(sec, []).append(v)
    order = []
    for t in ORDER:
        s = TOPICS[t][0]
        if s in groups and s not in order:
            order.append(s)
    anchors = {s: "v-%d" % i for i, s in enumerate(order)}
    nav, bld = crumbs([("Главная", "/"), ("Видео", None)])
    desc = ("Видео с уроков и праздников языковой школы Фоксинбург в Долгопрудном: занятия малышей, школьников и подростков, "
            "курс чтения, подготовка к ОГЭ, китайский и немецкий, онлайн-уроки, Новый год и выпускной. %d роликов." % len(VIDEOS))
    h = [CSS, '<div class="fxv">', '<section class="fxv-hero"><div class="fxv-in">', nav,
         '<h1>Видео с уроков и праздников</h1>',
         '<p class="fxv-sub">Здесь %d роликов из нашей школы: как проходят занятия у малышей, школьников и подростков, '
         'как готовимся к экзаменам, как учим китайский и немецкий и как празднуем. Все ролики сняты '
         'на наших уроках и праздниках.</p>' % len(VIDEOS),
         '<div class="fxv-toc">%s</div>' % "".join('<a href="#%s">%s</a>' % (anchors[s], escape(s)) for s in order),
         '</div></section>']
    try:
        import json as _j
        _fav = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "media", "featured_videos.json"), encoding="utf-8"))
    except Exception:
        _fav = []
    best = [BY_ID[i] for i in _fav if i in BY_ID]
    if best:
        h.append('<section class="fxv-sec" id="best"><h2>Лучшие видео: ученики читают и говорят</h2><div class="fxv-grid">%s</div></section>' % "".join(card(v) for v in best))
    for s in order:
        h.append('<section class="fxv-sec" id="%s"><h2>%s</h2><div class="fxv-grid">%s</div></section>'
                 % (anchors[s], escape(s), "".join(card(v) for v in groups[s])))
    h.append('</div>')
    h.append(bld)
    h.append(jsonld({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Видео с уроков и праздников",
                     "url": SITE + "/video", "description": desc,
                     "mainEntity": {"@type": "ItemList", "numberOfItems": len(VIDEOS), "itemListElement": [
                         {"@type": "ListItem", "position": i + 1, "url": SITE + "/" + v["alias"], "name": v["title"]}
                         for i, v in enumerate(VIDEOS)]}}))
    return "\n".join(h)


def write(out_dir):
    import os
    n = 0
    for fname, alias in FILES.items():
        html = hub_page() if alias == HUB else watch_page(next(v for v in VIDEOS if v["alias"] == alias))
        open(os.path.join(out_dir, fname), "w", encoding="utf-8").write(html)
        n += 1
    return n
