# -*- coding: utf-8 -*-
"""Волна 44 (2026-10-31): федеральная онлайн-школа, этап 1.

- Хаб /online-zanyatiya: новый верх (позиционирование 5–17 лет, цена 9 000 ₽/мес,
  выбор возраста, как проходит урок, видео). Нижние блоки страницы сохраняются.
- 4 возрастные страницы: 5–6, 7–10, 11–14, 15–17 лет.

Только подтверждённые факты (docs/federal-online/CONTENT_INVENTORY.md).
Иллюстрации — Meshy gpt-image-2-5-flare, без людей (решение владельца 31.10.2026).
Людей показываем только на настоящих видео школы.
"""
import json
import os
from html import escape
from urllib.parse import quote

import media_library as ML

SITE = "https://dymova-english.ru"
HERE = os.path.dirname(os.path.abspath(__file__))
ART_DIR = os.path.join(HERE, "article-images", "online")
PRICE = "9 000 ₽"

# ---------------------------------------------------------------- программы
STEPS = {
    "start": ("Старт онлайн", "5 лет · Pre-A1",
              "Игровое занятие для пятилеток: слух, первые фразы, привычка к уроку. Когда ребёнок готов, он переходит на My Level."),
    "ml1": ("My Level 1", "6–8 лет · Pre-A1",
            "Алфавит, фоника, первые фразы и чтение по Read with Richie."),
    "ml2": ("My Level 2", "8–9 лет · Pre-A1 → A1",
            "Больше лексики и грамматики, чтение с Richie's Adventures. Ребёнок отвечает фразами, а не отдельными словами."),
    "ml3": ("My Level 3", "9–10 лет · A1",
            "Уверенное чтение и грамматика, лексика по Move It 1."),
    "ml4": ("My Level 4", "10–11 лет · A1 → A2",
            "Тексты и грамматика по Move It 2. После этой ступени ребёнок переходит на Get Involved."),
    "gia1": ("Get Involved A1+", "подростки · A1+",
             "Начало подростковой линейки: знакомые темы, короткие высказывания, привычка говорить вслух."),
    "gia2": ("Get Involved A2", "подростки · A2",
             "Самостоятельная речь на знакомые темы: вопросы, ответы, короткие истории."),
    "gia2p": ("Get Involved A2+", "подростки · A2+",
              "Развёрнутые высказывания, обсуждения и проекты."),
    "gib1": ("Get Involved B1", "подростки · B1",
             "Аргументация и дискуссии: ученик держит мысль на английском, а не переводит с русского."),
    "gib1p": ("Get Involved B1+", "подростки · B1+",
              "Сложнее тексты и устная часть, для тех, кто уже уверенно говорит."),
    "gib2": ("Get Involved B2", "подростки · B2",
             "Верх маршрута: обсуждения, своё мнение, академические темы."),
}

AGES = [
    {
        "slug": "onlajn-anglijskij-5-6-let", "range": "5–6 лет", "art": "age56b",
        "title": "Английский онлайн для детей 5–6 лет — живые уроки в мини-группе",
        "h1": "Английский онлайн для детей 5–6 лет",
        "lead": "Живой урок в Zoom с педагогом школы Фоксинбург: игры, карточки, первые фразы. В группе до 7 детей, 2 раза в неделю по 60 минут.",
        "desc": "Английский онлайн для детей 5–6 лет: живые уроки в Zoom с педагогом, мини-группа до 7 детей, 2 раза в неделю по 60 минут. Старт онлайн и My Level 1. 9 000 ₽ в месяц, бесплатная диагностика.",
        "steps": ["start", "ml1"],
        "topics": ["age-7-10"],
        "about": [
            "В 5 лет ребёнок ещё не читает, поэтому урок строится на слухе, движении и игре. Педагог показывает карточки и задаёт вопросы, а дети отвечают и повторяют.",
            "Онлайн в этом возрасте работает, когда урок живой: педагог видит ребёнка, задания часто меняются, никто не сидит молча. Поэтому мы не продаём записи уроков и не ставим ребёнка перед приложением одного.",
            "Готов ли ребёнок заниматься онлайн, покажет бесплатная диагностика. Если пока рано, так и скажем. Если вы живёте в Долгопрудном, малышам можно заниматься и очно, в группах для дошкольников.",
        ],
        "faq": [
            ("Не рано ли заниматься онлайн в 5 лет?", "Начинать можно с 5 лет, если урок живой и ведёт педагог. На бесплатной диагностике посмотрим, готов ли ребёнок 60 минут заниматься в группе по видеосвязи."),
            ("Нужно ли родителю сидеть рядом?", "Первое время лучше быть рядом, чтобы помочь с техникой. Сам урок ребёнок проходит с педагогом."),
            ("Что нужно для занятий?", "Компьютер или планшет с камерой, интернет и тихий угол. Дорога до филиала не нужна."),
            ("Сколько стоит?", "Мини-группа — 9 000 ₽ в месяц, это 2 урока в неделю по 60 минут. Диагностика бесплатная."),
        ],
        "years": [5, 6], "local": ("/doshkolniki", "Очные группы для дошкольников в Долгопрудном"),
    },
    {
        "slug": "onlajn-anglijskij-7-10-let", "range": "7–10 лет", "art": "age710",
        "title": "Английский онлайн для детей 7–10 лет — программа My Level, мини-группы",
        "h1": "Английский онлайн для детей 7–10 лет",
        "lead": "Младшие школьники идут по программе My Level 1–4: чтение, грамматика, речь. Живые уроки в Zoom, до 7 человек в группе.",
        "desc": "Английский онлайн для детей 7–10 лет: программа My Level 1–4, живые уроки в Zoom с педагогом, мини-группа до 7 человек, 2 раза в неделю по 60 минут. 9 000 ₽ в месяц, бесплатная диагностика.",
        "steps": ["ml1", "ml2", "ml3", "ml4"],
        "topics": ["age-7-10"],
        "about": [
            "В 7–10 лет ребёнок учится читать по-английски и начинает говорить фразами. Программа My Level ведёт его по четырём ступеням, у каждой свой учебник и свои задачи.",
            "Ступень подбираем не по классу, а по уровню: класс в школе и уровень языка часто не совпадают. Для этого есть бесплатная диагностика с методистом.",
            "На уроке ребёнок не только слушает: читает, отвечает, играет с карточками, пишет на общей доске. Родители получают видео-отчёты и видят, как идут дела.",
        ],
        "faq": [
            ("Поможет ли это со школьным английским?", "Программа идёт параллельно школе. Чтение, грамматика и слова из My Level помогают и на школьных уроках."),
            ("Как понять, какая ступень нужна?", "На бесплатной диагностике методист послушает ребёнка, проверит чтение и назовёт ступень My Level."),
            ("Нужны ли учебники?", "Да, занятия идут по учебникам My Level. Комплект приобретается в школе отдельно."),
            ("Сколько стоит?", "Мини-группа — 9 000 ₽ в месяц, это 2 урока в неделю по 60 минут. Диагностика бесплатная."),
        ],
        "years": [7, 8, 9, 10], "local": ("/mladshie-shkolniki", "Очные группы для младших школьников в Долгопрудном"),
    },
    {
        "slug": "onlajn-anglijskij-11-14-let", "range": "11–14 лет", "art": "age1114",
        "title": "Английский онлайн для детей 11–14 лет — Get Involved, мини-группы",
        "h1": "Английский онлайн для детей 11–14 лет",
        "lead": "Переход от детской программы к подростковой линейке Get Involved. Больше речи, обсуждений и проектов. Живые уроки в Zoom, до 7 человек.",
        "desc": "Английский онлайн для школьников 11–14 лет: My Level 4 и Get Involved от A1+ до B1, живые уроки в Zoom, мини-группа до 7 человек, 2 раза в неделю по 60 минут. 9 000 ₽ в месяц.",
        "steps": ["ml4", "gia1", "gia2", "gia2p", "gib1"],
        "topics": ["age-11-14"],
        "about": [
            "В 11–14 лет школьная программа усложняется, а говорить на уроке становится труднее: стесняются, боятся ошибиться. В мини-группе до 7 человек каждый говорит на каждом занятии.",
            "После My Level 4 ученик переходит на подростковую линейку Get Involved. Уровень подтверждаем на диагностике, а не по возрасту.",
            "К 9 классу многим нужна подготовка к ОГЭ. Её мы ведём отдельно, индивидуально.",
        ],
        "faq": [
            ("Подойдёт ли, если в школе тройка?", "Да. Начнём с диагностики, найдём пробелы и подберём ступень, где ребёнку будет посильно и интересно."),
            ("Что такое Get Involved?", "Подростковая линия учебников: от A1+ до B2. Уроки строятся на обсуждениях, проектах и устной речи."),
            ("Готовите ли к ОГЭ?", "Да, подготовка к ОГЭ идёт отдельно, индивидуально. Подробности на странице подготовки к ОГЭ."),
            ("Сколько стоит?", "Мини-группа — 9 000 ₽ в месяц, это 2 урока в неделю по 60 минут. Диагностика бесплатная."),
        ],
        "years": [11, 12], "local": ("/podrostki", "Очные группы для подростков в Долгопрудном"),
        "extra_links": [("/oge-anglijskij", "Подготовка к ОГЭ по английскому")],
    },
    {
        "slug": "onlajn-anglijskij-15-17-let", "range": "15–17 лет", "art": "age1517",
        "title": "Английский онлайн для подростков 15–17 лет — Get Involved до B2",
        "h1": "Английский онлайн для подростков 15–17 лет",
        "lead": "Старшая ступень Get Involved: дискуссии, сложные тексты, устная речь до уровня B2. Живые уроки в Zoom в мини-группе.",
        "desc": "Английский онлайн для подростков 15–17 лет: Get Involved B1, B1+ и B2, живые уроки в Zoom, мини-группа до 7 человек, 2 раза в неделю по 60 минут. 9 000 ₽ в месяц, бесплатная диагностика.",
        "steps": ["gib1", "gib1p", "gib2"],
        "topics": ["age-15-17"],
        "about": [
            "Старшеклассникам нужен английский, на котором можно спорить, объяснять и писать. На старших ступенях Get Involved много обсуждений и устной речи, тексты сложнее.",
            "Сюда попадают после диагностики: методист смотрит, как подросток говорит и понимает на слух, и называет ступень от B1 до B2.",
            "Если впереди ОГЭ или ЕГЭ, подготовку к экзамену ведём отдельно, индивидуально, по формату и критериям экзамена.",
        ],
        "faq": [
            ("До какого уровня можно дойти?", "Маршрут онлайн-групп доходит до Get Involved B2."),
            ("Это подготовка к ЕГЭ?", "Нет, группы Get Involved развивают язык в целом. Подготовка к ОГЭ и ЕГЭ идёт отдельно, индивидуально."),
            ("Можно ли заниматься из другого города?", "Да, уроки идут в Zoom, нужен компьютер с камерой и интернет. Расписание подбираем с учётом часового пояса, насколько это возможно."),
            ("Сколько стоит?", "Мини-группа — 9 000 ₽ в месяц, это 2 урока в неделю по 60 минут. Диагностика бесплатная."),
        ],
        "years": [], "local": ("/podrostki", "Очные группы для подростков в Долгопрудном"),
        "extra_links": [("/oge-anglijskij", "Подготовка к ОГЭ"), ("/ege-anglijskij", "Подготовка к ЕГЭ")],
    },
]

FILES = {"page_" + a["slug"].replace("-", "_") + ".html": a["slug"] for a in AGES}
ALIASES = list(FILES.values())

HOW = [
    ("Подключение", "Ребёнок заходит в Zoom по ссылке. Нужны компьютер или планшет с камерой и тихий угол."),
    ("Урок с педагогом", "60 минут вживую. Педагог видит каждого, задаёт вопросы и сразу поправляет."),
    ("Задания", "Карточки, общая доска, короткие игры. Каждый успевает сказать свою фразу."),
    ("Родителю", "Еженедельные видео-отчёты, открытые уроки и тесты. Дома — приложение «Твоя школа»."),
]

CSS = """<style>
.fxo{font-family:'Montserrat',Arial,sans-serif;color:#241a36;--p:#392852;--p2:#662d92;--y:#fcf951;--o:#c24712}
.fxo *{box-sizing:border-box}
.fxo .fxo-wrap{max-width:1180px!important;margin-left:auto!important;margin-right:auto!important;padding-left:20px!important;padding-right:20px!important;width:100%}
.fxo-hero{background:radial-gradient(1200px 500px at 85% 20%,rgba(123,79,192,.55),transparent 60%),linear-gradient(135deg,#241a36 0%,#392852 55%,#4d2a73 100%);color:#fff;padding:34px 0 56px;overflow:hidden}
.fxo-crumbs{font-size:13px;opacity:.8;margin-bottom:18px}.fxo-crumbs a{color:#fff}
.fxo-hero-grid{display:grid;grid-template-columns:1.05fr .95fr;gap:44px;align-items:center}
.fxo-kick{display:inline-flex;gap:8px;align-items:center;font-size:12.5px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;background:rgba(255,255,255,.1);padding:8px 14px;border-radius:999px}
.fxo-kick::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--y)}
.fxo h1{font-size:clamp(30px,4.6vw,56px);line-height:1.04;letter-spacing:-.025em;font-weight:800;margin:18px 0 16px}
.fxo-lead{font-size:clamp(16px,1.6vw,19px);line-height:1.55;opacity:.92;margin:0 0 24px;max-width:560px}
.fxo-price{display:flex;align-items:baseline;gap:12px;margin:0 0 24px;flex-wrap:wrap}
.fxo-price b{font-size:clamp(34px,4vw,46px);font-weight:800;color:var(--y);letter-spacing:-.02em}
.fxo-price span{font-size:15px;opacity:.85}
.fxo-btns{display:flex;gap:12px;flex-wrap:wrap}
.fxo-btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 26px;border-radius:999px;font-weight:700;font-size:16px;text-decoration:none;cursor:pointer;border:0;transition:transform .2s ease,box-shadow .2s ease}
.fxo-btn.main{background:var(--y);color:#241a36;box-shadow:0 14px 30px -14px rgba(252,249,81,.6)}
.fxo-btn.main:hover{transform:translateY(-2px)}
.fxo-btn.ghost{background:rgba(255,255,255,.08);color:#fff;border:1px solid rgba(255,255,255,.28)}
.fxo-art{border-radius:28px;overflow:hidden;box-shadow:0 40px 80px -40px rgba(0,0,0,.6);background:#efe9f6;aspect-ratio:4/3}
.fxo-art img{width:100%;height:100%;object-fit:cover;display:block}
.fxo-sec{padding:64px 0}.fxo-sec.alt{background:#f7f3fb}
.fxo h2{font-size:clamp(24px,3vw,38px);line-height:1.12;letter-spacing:-.02em;margin:0 0 10px;font-weight:800}
.fxo-sub{color:#5f5672;font-size:16.5px;line-height:1.6;margin:0 0 28px;max-width:720px}
.fxo-ages{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.fxo-age{position:relative;display:flex;flex-direction:column;background:#fff;border-radius:22px;overflow:hidden;text-decoration:none;color:#241a36;border:1px solid #ece4f5;transition:transform .25s ease,box-shadow .25s ease}
.fxo-age:hover{transform:translateY(-4px);box-shadow:0 24px 44px -26px rgba(57,40,82,.55)}
.fxo-age img{width:100%;aspect-ratio:4/3;object-fit:cover;background:#efe9f6;display:block}
.fxo-age div{padding:16px 18px 20px}
.fxo-age b{display:block;font-size:22px;font-weight:800;margin-bottom:6px}
.fxo-age span{display:block;font-size:14px;color:#5f5672;line-height:1.5}
.fxo-age em{font-style:normal;display:inline-block;margin-top:12px;font-weight:700;color:var(--p2)}
.fxo-steps{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;counter-reset:s}
.fxo-step{background:#fff;border-radius:20px;padding:22px;border:1px solid #ece4f5}
.fxo-step::before{counter-increment:s;content:counter(s);display:flex;width:36px;height:36px;border-radius:50%;background:var(--p2);color:#fff;font-weight:800;align-items:center;justify-content:center;margin-bottom:12px}
.fxo-step b{display:block;font-size:17px;margin-bottom:6px}.fxo-step p{margin:0;font-size:14.5px;line-height:1.55;color:#4a4060}
.fxo-two{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:start}.fxo-two.mid{align-items:center}.fxo-hero-grid.solo{grid-template-columns:1fr}
.fxo-txt p{font-size:16.5px;line-height:1.7;margin:0 0 14px}
.fxo-prog{display:grid;gap:12px}
.fxo-prog div{background:#fff;border-radius:18px;padding:18px 20px;border-left:5px solid var(--p2);box-shadow:0 10px 26px -22px rgba(57,40,82,.5)}
.fxo-prog b{font-size:17px}.fxo-prog small{display:block;color:var(--o);font-weight:700;font-size:13px;margin:3px 0 6px}
.fxo-prog p{margin:0;font-size:14.5px;line-height:1.55;color:#4a4060}
.fxo-vids{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.fxo-vid{text-decoration:none;color:#241a36}
.fxo-vid img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:18px;background:#efe9f6;display:block}
.fxo-vid span{display:block;font-size:14px;font-weight:600;margin-top:8px;line-height:1.4}
.fxo-faq details{background:#fff;border-radius:16px;padding:16px 20px;margin-bottom:10px;border:1px solid #ece4f5}
.fxo-faq summary{font-weight:700;cursor:pointer;font-size:16px}.fxo-faq p{margin:10px 0 0;line-height:1.6;color:#4a4060}
.fxo-links{display:flex;flex-wrap:wrap;gap:10px}.fxo-links a{background:#f1eaf8;color:#392852;padding:10px 16px;border-radius:999px;text-decoration:none;font-weight:600;font-size:14.5px}
.fxo-cta{background:linear-gradient(135deg,#392852,#662d92);color:#fff;border-radius:28px;padding:40px;display:flex;justify-content:space-between;align-items:center;gap:24px;flex-wrap:wrap}
.fxo-cta h2{color:#fff;margin:0 0 6px}.fxo-cta p{margin:0;opacity:.9}
.fxo-rv{opacity:0;transform:translateY(18px);transition:opacity .6s ease,transform .6s ease}.fxo-rv.on{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){.fxo-rv{opacity:1;transform:none;transition:none}.fxo-age,.fxo-btn{transition:none}}
@media(max-width:980px){.fxo-hero-grid,.fxo-two{grid-template-columns:1fr}.fxo-ages,.fxo-steps,.fxo-vids{grid-template-columns:1fr 1fr}}
@media(max-width:560px){.fxo-btn{font-size:15px;padding:0 18px}.fxo-ages,.fxo-steps{grid-template-columns:1fr}.fxo-vids{grid-template-columns:1fr 1fr}.fxo-sec{padding:44px 0}.fxo-cta{padding:28px}.fxo-btn{width:100%}}
</style>"""

import re as _re


def _imp(css):
    return _re.sub(r"((?:padding|margin)(?:-[a-z]+)?:[^;}!]+)(?=[;}])", r"\1!important", css)


CSS = _imp(CSS)

JS = """<script>(function(){var els=document.querySelectorAll('.fxo-rv');if(!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('on')});return}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});els.forEach(function(e){io.observe(e)})})();</script>"""


# ---------------------------------------------------------------- иллюстрации
def art(name):
    """webp из исходника Meshy (если он уже скачан). Возвращает URL или None."""
    src = os.path.join(ART_DIR, "src_%s.png" % name)
    dst = os.path.join(ART_DIR, "%s.webp" % name)
    if os.path.exists(src) and (not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)):
        from PIL import Image
        im = Image.open(src).convert("RGB")
        im.thumbnail((1400, 1400))
        im.save(dst, "WEBP", quality=82, method=5)
    return "/article-images/online/%s.webp" % name if os.path.exists(dst) else None


def _artbox(tag):
    return '<div class="fxo-art">%s</div>' % tag if tag else ""


def img(name, alt, eager=False):
    u = art(name)
    if not u:
        return ""
    return '<img src="%s" alt="%s" %s decoding="async">' % (u, escape(alt, quote=True), 'fetchpriority="high"' if eager else 'loading="lazy"')


# ---------------------------------------------------------------- видео
def videos(age_tags, n=4):
    """Только настоящие онлайн-уроки (тег online). Сначала ролики нужного возраста,
    потом остальные онлайн-уроки английского. Китайский — только на страницах китайского."""
    import pages_wave43 as W
    on = [v for v in W.VIDEOS if "online" in v["it"].get("tags", []) and "chinese-online" not in v["it"].get("tags", [])]
    first = [v for v in on if set(age_tags) & set(v["it"].get("tags", []))]
    rest = [v for v in on if v not in first]
    return first[:n] if first else rest[:n]


def video_cards(vs):
    return "".join('<a class="fxo-vid" href="/%s"><img src="/media/%s" alt="%s" loading="lazy"><span>%s</span></a>'
                   % (v["alias"], escape(quote(v["it"]["poster"])), escape(v["title"], quote=True), escape(v["title"])) for v in vs)


# ---------------------------------------------------------------- общие куски
def zay(label, subject, cls="main"):
    return ('<a class="fxo-btn %s" data-fxb-zayavka data-fxb-subject="%s" data-fxb-window="Онлайн-школа" role="button" tabindex="0">%s</a>'
            % (cls, escape(subject, quote=True), label))


def trial_cta():
    return zay("Записаться на первый бесплатный пробный онлайн-урок", "Первое бесплатное пробное занятие онлайн")


def jsonld(o):
    return '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False)


def how_block(light=True):
    steps = "".join('<div class="fxo-step"><b>%s</b><p>%s</p></div>' % (a, b) for a, b in HOW)
    return ('<section class="fxo-sec%s"><div class="fxo-wrap fxo-rv"><h2>Как проходит онлайн-урок</h2>'
            '<p class="fxo-sub">Это тот же урок, что в наших классах в Долгопрудном: педагог, мини-группа, 60 минут. Только без дороги.</p>'
            '<div class="fxo-steps">%s</div></div></section>') % (" alt" if light else "", steps)


def age_cards(exclude=None):
    out = []
    for a in AGES:
        if a["slug"] == exclude:
            continue
        progs = ", ".join(STEPS[s][0] for s in a["steps"])
        out.append('<a class="fxo-age" href="/%s">%s<div><b>%s</b><span>%s</span><em>Подробнее →</em></div></a>'
                   % (a["slug"], img(a["art"], "Иллюстрация: учебный уголок для занятий английским, %s" % a["range"]), a["range"], progs))
    return "".join(out)


# ---------------------------------------------------------------- возрастная страница
def _legacy_age_page(a):
    url = SITE + "/" + a["slug"]
    progs = "".join('<div><b>%s</b><small>%s</small><p>%s</p></div>' % (STEPS[s][0], STEPS[s][1], STEPS[s][2]) for s in a["steps"])
    vs = videos(a["topics"])
    links = [("/online-zanyatiya", "Онлайн-школа Фоксинбург"), ("/diagnostika", "Бесплатная диагностика"), ("/video", "Все видео с уроков"), ("/kursy-anglijskogo-dlya-detej", "Курсы английского для детей: очно и онлайн")]
    links += a.get("extra_links", [])
    links += [("/onlajn-anglijskij-dlya-detej-%d-let" % y, "Онлайн-английский в %d лет" % y) for y in a["years"]]
    links.append(a["local"])
    faq = "".join('<details><summary>%s</summary><p>%s</p></details>' % (escape(q), escape(ans)) for q, ans in a["faq"])
    h = [CSS, '<div class="fxo">',
         '<section class="fxo-hero"><div class="fxo-wrap">',
         '<div class="fxo-crumbs"><a href="/">Главная</a> › <a href="/online-zanyatiya">Онлайн-школа</a> › %s</div>' % a["range"],
         '<div class="fxo-hero-grid%s"><div>' % ("" if art(a["art"]) else " solo"),
         '<span class="fxo-kick">Онлайн из любого города</span>',
         '<h1>%s</h1>' % escape(a["h1"]),
         '<p class="fxo-lead">%s</p>' % escape(a["lead"]),
         '<div class="fxo-price"><b>%s</b><span>в месяц · 2 урока в неделю по 60 минут · до 7 человек</span></div>' % PRICE,
         '<div class="fxo-btns">%s%s<a class="fxo-btn ghost" href="#program">Программа</a></div>' % (trial_cta(), zay("Бесплатная диагностика", "Онлайн %s: диагностика" % a["range"], "ghost")),
         '</div>%s</div></div></section>' % _artbox(img(a["art"], "Иллюстрация: учебный уголок для онлайн-занятий английским, %s" % a["range"], eager=True)),
         '<section class="fxo-sec" id="program"><div class="fxo-wrap fxo-two fxo-rv"><div class="fxo-txt"><h2>Как мы учим в %s</h2>%s</div>'
         '<div><h2 style="font-size:22px">Ступени программы</h2><div class="fxo-prog">%s</div></div></div></section>'
         % (escape(a["range"]), "".join("<p>%s</p>" % escape(p) for p in a["about"]), progs),
         how_block(),
         ]
    if vs:
        h.append('<section class="fxo-sec"><div class="fxo-wrap fxo-rv"><h2>Так проходят наши онлайн-уроки</h2>'
                 '<p class="fxo-sub">Записи настоящих онлайн-уроков: общий экран, интерактивная доска, педагог и ученики в Zoom.</p><div class="fxo-vids">%s</div></div></section>' % video_cards(vs))
    h += ['<section class="fxo-sec alt"><div class="fxo-wrap fxo-rv fxo-faq"><h2>Частые вопросы</h2>%s</div></section>' % faq,
          '<section class="fxo-sec"><div class="fxo-wrap fxo-rv"><h2>Другие возрасты</h2><div class="fxo-ages">%s</div>'
          '<h2 style="font-size:22px;margin-top:36px">Полезные ссылки</h2><div class="fxo-links">%s</div></div></section>'
          % (age_cards(exclude=a["slug"]), "".join('<a href="%s">%s</a>' % (u, escape(t)) for u, t in links)),
          '<section class="fxo-sec" style="padding-top:0"><div class="fxo-wrap"><div class="fxo-cta fxo-rv"><div><h2>Начните с бесплатной диагностики</h2>'
          '<p>Методист посмотрит уровень и подберёт группу. Платить за курс до этого не нужно.</p></div>%s</div></div></section>'
          % zay("Записаться", "Онлайн %s: диагностика (низ страницы)" % a["range"]),
          '</div>', JS,
          jsonld({"@context": "https://schema.org", "@type": "WebPage", "name": a["title"], "url": url, "description": a["desc"]}),
          jsonld({"@context": "https://schema.org", "@type": "Course", "name": a["h1"], "description": a["desc"],
                  "provider": {"@type": "EducationalOrganization", "name": "Фоксинбург", "url": SITE},
                  "inLanguage": "ru", "educationalLevel": ", ".join(STEPS[s][1].split("·")[-1].strip() for s in a["steps"]),
                  "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "online", "courseWorkload": "PT2H/P1W"},
                  "offers": {"@type": "Offer", "price": "9000", "priceCurrency": "RUB", "category": "Мини-группа, в месяц",
                             "url": url, "availability": "https://schema.org/InStock"}}),
          jsonld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Главная", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Онлайн-школа", "item": SITE + "/online-zanyatiya"},
              {"@type": "ListItem", "position": 3, "name": a["range"], "item": url}]}),
          jsonld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a["faq"]]}),
          ]
    return "\n".join(h)


def age_page(a):
    """Render from the preserved legacy structured data and age-specific facts."""
    import re
    import website_online_age
    legacy = _legacy_age_page(a)
    schemas = re.findall(r'<script type="application/ld\+json">.*?</script>', legacy, re.S)
    if len(schemas) != 4:
        raise ValueError("Unexpected age landing schema count")
    return website_online_age.render(a, AGES, STEPS, videos(a["topics"]), schemas, HOW)


# ---------------------------------------------------------------- хаб
def hub_block():
    vs = videos(["age-7-10", "age-11-14", "age-15-17"])
    return "\n".join([
        CSS, '<div class="fxo">',
        '<section class="fxo-sec" style="padding-top:44px"><div class="fxo-wrap fxo-two mid fxo-rv">',
        '<div><span class="fxo-kick" style="background:#f1eaf8;color:#392852">Онлайн-школа для всей России</span>',
        '<h2 style="margin-top:14px">Учитесь у нас из любого города</h2>',
        '<p class="fxo-sub">Живые уроки в Zoom с педагогами Фоксинбурга. Программа на несколько лет: Старт → My Level 1–4 → Get Involved до B2. '
        'В группе до 7 человек, 2 раза в неделю по 60 минут.</p>',
        '<div class="fxo-price" style="color:#241a36"><b style="color:#662d92">%s</b><span>в месяц за мини-группу</span></div>' % PRICE,
        '<div class="fxo-btns">%s%s<a class="fxo-btn ghost" style="color:#392852;border-color:#d9cbe8" href="#fxo-ages">Выбрать возраст</a></div></div>'
        % (trial_cta(), zay("Бесплатная диагностика", "Онлайн-школа: диагностика (хаб)", "ghost")),
        _artbox(img("hero", "Иллюстрация: домашний учебный уголок для онлайн-урока английского", eager=True)),
        '</div></section>',
        '<section class="fxo-sec alt" id="fxo-ages"><div class="fxo-wrap fxo-rv"><h2>Выберите возраст</h2>'
        '<p class="fxo-sub">Для каждого возраста своя программа. Точную ступень назовёт методист на бесплатной диагностике.</p>'
        '<div class="fxo-ages">%s</div></div></section>' % age_cards(),
        '<section class="fxo-sec"><div class="fxo-wrap fxo-two mid fxo-rv">%s<div class="fxo-txt">'
        '<h2>Как проходит онлайн-урок</h2>%s</div></div></section>'
        % (_artbox(img("how", "Иллюстрация: ноутбук, гарнитура и карточки для онлайн-урока")),
           "".join('<p><b>%s.</b> %s</p>' % (a, b) for a, b in HOW)),
        ('<section class="fxo-sec alt"><div class="fxo-wrap fxo-rv"><h2>Так проходят наши онлайн-уроки</h2>'
         '<p class="fxo-sub">Записи настоящих онлайн-уроков в Zoom. Все ролики школы — в разделе <a href="/video">«Видео»</a>.</p>'
         '<div class="fxo-vids">%s</div></div></section>' % video_cards(vs)) if vs else "",
        '</div>', JS])


def apply(PAGES):
    p = PAGES.get("page_online_zanyatiya.html")
    if p:
        p["eyebrow"] = "Онлайн-школа английского · вся Россия"
        p["h1"] = 'Английский онлайн <span class="fxb-accent">для детей 5–17 лет</span>'
        p["sub"] = ("Живые уроки в Zoom с педагогами школы Фоксинбург. Мини-группа до 7 человек, 2 раза в неделю по 60 минут. "
                    "9 000 ₽ в месяц. Первый пробный онлайн-урок и диагностика бесплатны.")
    return 1


def after_write(out_dir):
    """Build the editorial online hub, four age ranges and eight single-age articles."""
    n = 0
    hub = os.path.join(out_dir, "page_online_zanyatiya.html")
    if os.path.exists(hub):
        import website_online_hub
        s = open(hub, encoding="utf-8").read()
        redesigned = website_online_hub.render(s, AGES, STEPS, videos(["age-7-10", "age-11-14", "age-15-17"]))
        if redesigned != s:
            open(hub, "w", encoding="utf-8").write(redesigned)
            n += 1
    for fname, slug in FILES.items():
        a = next(x for x in AGES if x["slug"] == slug)
        open(os.path.join(out_dir, fname), "w", encoding="utf-8").write(age_page(a))
        n += 1
    import pages_wave39
    import website_online_single_age
    for number, data in pages_wave39.AGE.items():
        article = pages_wave39.online_page(number)
        fname = "page_" + article["alias"].replace("-", "_") + ".html"
        path = os.path.join(out_dir, fname)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                original = f.read()
            redesigned = website_online_single_age.render(original, number, data, article)
            if redesigned != original:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(redesigned)
                n += 1
    # Apply the same editorial design only to these two commercial pages.
    import website_trial_editorial
    import website_pricing_editorial
    for name, renderer in (
        ("page_probnoe_zanyatie.html", website_trial_editorial.render),
        ("page_tseny.html", website_pricing_editorial.render),
    ):
        path = os.path.join(out_dir, name)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                original = f.read()
            redesigned = renderer(original)
            if redesigned != original:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(redesigned)
                n += 1
    # Existing regional online landings only: retain their lead routing and content.
    import pages_geo_cities
    import website_city_editorial
    for slug, prep, name, shift in pages_geo_cities.CITIES:
        path = os.path.join(out_dir, "page_geo_" + slug.replace("-", "_") + ".html")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                original = f.read()
            redesigned = website_city_editorial.render(original, slug, prep, name, shift)
            if redesigned != original:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(redesigned)
                n += 1
    import website_article_editorial
    for alias in website_article_editorial.SUPPORTED_TITLES:
        path = os.path.join(out_dir, "page_" + alias.replace("-", "_") + ".html")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                original = f.read()
            redesigned = website_article_editorial.render(original, alias)
            if redesigned != original:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(redesigned)
                n += 1
    return n
