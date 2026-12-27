# -*- coding: utf-8 -*-
"""Волна 35 (30.10.2026): программные страницы под точные запросы.

GSC (90 дней) и Вебмастер показали два огромных кластера, где мы стоим
на 6–11 месте одной общей статьёй и почти не получаем кликов:
  * «мне 9 лет на английском», «мне 10 лет…», «ему 10 лет…» — 11 774 показа, 7 кликов;
  * «16 по-английски», «99 на английском», «100 на английском», «цифры до 20» —
    8 326 показов в Google и десятки тысяч в Яндексе.
Под каждый точный запрос — своя страница с прямым ответом в title/H1,
английской транскрипцией (IPA), примерами и ссылками на соседние числа.

Контракт: register(PAGES) — добавляет страницы; ALIASES — список адресов.
"""

UNITS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
         "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
         "seventeen", "eighteen", "nineteen"]
UNITS_IPA = ["ˈzɪərəʊ", "wʌn", "tuː", "θriː", "fɔː", "faɪv", "sɪks", "ˈsevn", "eɪt", "naɪn",
             "ten", "ɪˈlevn", "twelv", "ˌθɜːˈtiːn", "ˌfɔːˈtiːn", "ˌfɪfˈtiːn", "ˌsɪksˈtiːn",
             "ˌsevnˈtiːn", "ˌeɪˈtiːn", "ˌnaɪnˈtiːn"]
TENS = {20: ("twenty", "twenti"), 30: ("thirty", "θɜːti"), 40: ("forty", "fɔːti"),
        50: ("fifty", "fɪfti"), 60: ("sixty", "sɪksti"), 70: ("seventy", "sevnti"),
        80: ("eighty", "eɪti"), 90: ("ninety", "naɪnti")}
ORD = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth",
       "tenth", "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth",
       "seventeenth", "eighteenth", "nineteenth"]
ORD_IPA = ["", "fɜːst", "ˈsekənd", "θɜːd", "fɔːθ", "fɪfθ", "sɪksθ", "ˈsevnθ", "eɪtθ", "naɪnθ",
           "tenθ", "ɪˈlevnθ", "twelfθ", "ˌθɜːˈtiːnθ", "ˌfɔːˈtiːnθ", "ˌfɪfˈtiːnθ", "ˌsɪksˈtiːnθ",
           "ˌsevnˈtiːnθ", "ˌeɪˈtiːnθ", "ˌnaɪnˈtiːnθ"]
TENS_ORD = {20: ("twentieth", "twentiəθ"), 30: ("thirtieth", "θɜːtiəθ"), 40: ("fortieth", "fɔːtiəθ"),
            50: ("fiftieth", "fɪftiəθ"), 60: ("sixtieth", "sɪkstiəθ"), 70: ("seventieth", "sevntiəθ"),
            80: ("eightieth", "eɪtiəθ"), 90: ("ninetieth", "naɪntiəθ")}
UNIT_PLAIN = ["", "wʌn", "tuː", "θriː", "fɔː", "faɪv", "sɪks", "sevn", "eɪt", "naɪn"]
ORD_PLAIN = ["", "fɜːst", "sekənd", "θɜːd", "fɔːθ", "fɪfθ", "sɪksθ", "sevnθ", "eɪtθ", "naɪnθ"]


def word(n):
    if n < 20:
        return UNITS[n]
    if n == 100:
        return "one hundred"
    t, u = n // 10 * 10, n % 10
    return TENS[t][0] + ("-" + UNITS[u] if u else "")


def ipa(n):
    if n < 20:
        return UNITS_IPA[n]
    if n == 100:
        return "wʌn ˈhʌndrəd"
    t, u = n // 10 * 10, n % 10
    return ("ˌ" + TENS[t][1] + " ˈ" + UNIT_PLAIN[u]) if u else "ˈ" + TENS[t][1]


def ordinal(n):
    if n == 0:
        return None
    if n < 20:
        return ORD[n], ORD_IPA[n]
    if n == 100:
        return "one hundredth", "wʌn ˈhʌndrədθ"
    t, u = n // 10 * 10, n % 10
    if not u:
        return TENS_ORD[t][0], "ˈ" + TENS_ORD[t][1]
    return TENS[t][0] + "-" + ORD[u], "ˌ" + TENS[t][1] + " ˈ" + ORD_PLAIN[u]


def short_ord(n):
    if 10 <= n % 100 <= 13:
        return f"{n}th"
    return f"{n}" + {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def lnk(n):
    return f'<a href="/chisla/{n}">{n} — {word(n)}</a>'


def rus_years(n):
    if n % 10 == 1 and n % 100 != 11:
        return "год"
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return "года"
    return "лет"


def rus_items(n):
    """яблоко / яблока / яблок"""
    if n % 10 == 1 and n % 100 != 11:
        return "яблоко"
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return "яблока"
    return "яблок"


HUB = '<a href="/blog-schot-na-anglijskom">Цифры на английском от 1 до 100</a>'
AGE_HUB = '<a href="/blog-mne-10-let-na-anglijskom">Как сказать свой возраст по-английски</a>'
CTA = ('<p>Хотите, чтобы ребёнок не просто знал числа, а свободно говорил? Приходите на бесплатную '
       '<a href="/diagnostika">диагностику</a> с методистом: очно в Долгопрудном или '
       '<a href="/online-zanyatiya">онлайн</a> из любого города. Определим уровень и подберём группу.</p>')


ANS_CSS = ('<style>.fxb-answer{background:linear-gradient(135deg,#f6f0fc,#fff7ef);border:1px solid #e6daf3;border-left:5px solid #662d92;border-radius:16px;padding:18px 22px!important;margin:4px 0 26px;font-size:1.12em}.fxb-answer p{margin:0 0 6px}.fxb-answer p:last-child{margin:0}.fxb-numgrid{padding-left:0!important}</style>')


def how_built(n):
    if n <= 12:
        return (f"Числа от 0 до 12 — базовые слова: их не собирают из частей, а запоминают. "
                f"{n} — <b>{word(n)}</b> [{ipa(n)}]. Запомните это слово. Для чисел от 13 до 100 полезно знать правила образования числительных.")
    if n < 20:
        base = n - 10
        note = {13: "не threeteen, а <b>thir</b>teen", 15: "не fiveteen, а <b>fif</b>teen",
                18: "одна буква t: eigh<b>t</b>een, а не eightteen"}.get(n, f"{UNITS[base]} + teen")
        return (f"Числа 13–19 строятся по схеме «основа + <b>-teen</b>». {n}: {note}. "
                f"При отдельном произнесении ударение обычно на <b>-teen</b>: [{ipa(n)}]. По ударению их отличают на слух от десятков: "
                f"{word(n)} ({n}) и {TENS[base * 10][0]} ({base * 10}).")
    if n == 100:
        return ("100 — <b>one hundred</b> или <b>a hundred</b>. После числа слово hundred не получает -s: "
                "two hundred, five hundred (но hundreds of people — «сотни людей»).")
    t, u = n // 10 * 10, n % 10
    if not u:
        extra = {40: " Обратите внимание: <b>forty</b> пишется без буквы u, хотя four — с ней.",
                 50: " Не fivety, а <b>fifty</b>.", 30: " Не threety, а <b>thirty</b>.",
                 80: " Одна t: <b>eighty</b>.", 90: " Буква e сохраняется: <b>ninety</b>.",
                 20: " Не twoty, а <b>twenty</b>."}.get(t, "")
        return f"Десятки образуются суффиксом <b>-ty</b>, ударение на первом слоге: {word(n)} [{ipa(n)}].{extra}"
    return (f"Составные числа от 21 до 99 пишутся через дефис: десяток + единица. "
            f"{n} = {TENS[t][0]} ({t}) + {UNITS[u]} ({u}) → <b>{word(n)}</b>. "
            f"Без «and» и без пробела вместо дефиса. Ударение на обеих частях, сильнее — на второй: [{ipa(n)}].")


def number_page(n):
    w, p = word(n), ipa(n)
    o = ordinal(n)
    answer = ANS_CSS + f'<div class="fxb-answer"><p><b>{n} по-английски — {w}</b> [{p}].</p>'
    if o:
        answer += f'<p>Порядковое «{n}-й» — <b>{o[0]}</b> [{o[1]}], сокращённо <b>{short_ord(n)}</b>.</p>'
    answer += "</div>"
    body = [("html", answer), ("h2", f"Как пишется и произносится {n}"), ("p", how_built(n))]
    rows = [("Цифрой", str(n)), ("Словом", w), ("Транскрипция", f"[{p}]")]
    if o:
        rows += [("Порядковое", f"{o[0]} [{o[1]}]"), ("Сокращённо", short_ord(n))]
    body.append(("html", f"<table><tr><th>Форма</th><th>{n}</th></tr>" +
                 "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows) + "</table>"))
    ex = []
    if n == 0:
        ex.append("<b>zero</b> — в математике и температуре; в номерах телефонов ноль часто читают как <b>oh</b> [əʊ]")
        ex.append("<b>The score is two – nil.</b> — в британском футболе ноль — nil")
    elif n == 1:
        ex.append("<b>one apple</b> — одно яблоко (после one существительное в единственном числе)")
    else:
        ex.append(f"<b>{w} apples</b> — {n} {rus_items(n)} (после чисел больше одного — окончание -s)")
    if 1 <= n:
        age_unit = "year" if n == 1 else "years"
        ex.append(f"<b>I am {w}.</b> / <b>I'm {w} {age_unit} old.</b> — Мне {n} {rus_years(n)}.")
    if 1 <= n <= 31:
        ex.append(f"<b>the {o[0]} of May</b> / <b>May {short_ord(n)}</b> — {n} мая")
    if 1 <= n <= 12:
        ex.append(f"<b>It's {w} o'clock.</b> — Сейчас {n} {'час' if n == 1 else ('часа' if 2 <= n <= 4 else 'часов')}.")
    if n:
        ex.append(f"<b>page {w}</b>, <b>room {w}</b> — страница {n}, кабинет {n} (здесь нужно количественное число)")
    if o:
        ex.append(f"<b>the {o[0]} page</b> — {n}-я страница; <b>the {o[0]} place</b> — {n}-е место")
    body += [("h2", f"Примеры с числом {n}"), ("ul", ex)]
    tips = []
    if n in (3, 13, 30) or (n % 10 == 3 and n > 20):
        tips.append("Звук [θ] в three, thirteen, thirty — кончик языка между зубами: это не «с» и не «ф».")
    if 13 <= n <= 19 or n in (30, 40, 50, 60, 70, 80, 90):
        a, b = (n, (n - 10) * 10) if n < 20 else (n // 10 + 10, n)
        tips.append(f"Не путайте {a} и {b}: {word(a)} — {word(b)}. "
                    "При отдельном произнесении у чисел на -teen ударение обычно в конце, у десятков на -ty — в начале.")
    if 40 <= n < 50 or n == 14 or n == 4:
        tips.append("four и fourteen пишутся с u, а forty — без неё.")
    if n % 10 == 9 and n > 0:
        tips.append("В порядковом числительном nine теряет e: ninth. Но nineteenth и ninetieth — с e.")
    if n == 12:
        tips.append("twelve → twelfth: v меняется на f.")
    if n % 10 == 5 and n != 5 or n in (15, 50):
        tips.append("five превращается в fif- в fifteen, fifty и fifth.")
    if n % 10 in (1, 2, 3) and not 11 <= n % 100 <= 13 and n > 20:
        tips.append(f"Сокращение берётся по последней цифре: {short_ord(n)}, но 11th, 12th, 13th.")
    if n in (11, 12, 13):
        tips.append(f"Исключение: {short_ord(n)}, а не 11st / 12nd / 13rd.")
    tips = list(dict.fromkeys(tips))
    if tips:
        body += [("h2", "На чём ошибаются чаще всего"), ("ul", tips)]
    near = [k for k in (n - 1, n + 1) if 0 <= k <= 100]
    tens = [k for k in range(10, 101, 10) if k != n]
    body += [
        ("h2", "Соседние числа"),
        ("p", " · ".join(lnk(k) for k in near) + "<br>Десятки: " +
              " · ".join(f'<a href="/chisla/{k}">{k}</a>' for k in tens)),
        ("p", f"Все числа одной таблицей, с правилами, играми и песнями — в статье «{HUB}». "
              f"Как сказать свой возраст — «{AGE_HUB}»."),
        ("html", CTA),
    ]
    faq = [(f"Как будет {n} по-английски?", f"{n} по-английски — {w} [{p}]."),
           (f"Как пишется {n} на английском словами?", f"Словами: {w}.")]
    if o:
        faq.append((f"Как будет «{n}-й» по-английски?", f"{o[0]} [{o[1]}], сокращённо {short_ord(n)}."))
    desc = f"{n} по-английски — {w} [{p}]."
    if o:
        desc += f" Порядковое {short_ord(n)} — {o[0]}."
    desc += " Написание, транскрипция, примеры и частые ошибки."
    return {
        "type": "article", "feed_alias": "blog-schot-na-anglijskom", "feed_label": "Цифры на английском",
        "alias": f"chisla/{n}",
        "title": f"{n} на английском: {w} — как пишется и произносится",
        "description": desc,
        "category": "Учим английский", "date": "2026-10-30", "reading_time": "2 минуты чтения",
        "hero_grad": "linear-gradient(135deg,#241540 0%,#5f2a8c 55%,#c24712 100%)",
        "body": body, "faq": faq,
        "related": [("Цифры от 1 до 100", "/blog-schot-na-anglijskom"),
                    ("Возраст по-английски", "/blog-mne-10-let-na-anglijskom"),
                    ("Бесплатная диагностика", "/diagnostika")],
    }


def age_alias(n):
    ry = rus_years(n)
    return f"mne-{n}-{'goda' if ry == 'года' else ('god' if ry == 'год' else 'let')}-na-anglijskom"


AGES = list(range(3, 19))
NUMBERS = list(range(0, 101))


def age_page(n):
    w, p, ry = word(n), ipa(n), rus_years(n)
    nx = word(n + 1)
    article = "an" if n in (8, 11, 18) else "a"
    pp = p.replace("ˌ", "")
    rows = [
        (f"Мне {n} {ry}.", f"I am {w} (years old). / I'm {w}."),
        (f"Ему {n} {ry}.", f"He is {w}. / He's {w}."),
        (f"Ей {n} {ry}.", f"She is {w}. / She's {w}."),
        (f"Тебе {n} {ry}?", f"Are you {w}?"),
        (f"Моему брату {n} {ry}.", f"My brother is {w}."),
        (f"Мне {n} с половиной {ry}.", f"I'm {w} and a half."),
        (f"Мне почти {n + 1} {rus_years(n + 1)}.", f"I'm almost {nx}."),
        (f"Мне только что исполнилось {n} {ry}.", f"I've just turned {w}."),
        (f"Скоро мне будет {n + 1} {rus_years(n + 1)}.", f"I'll be {nx} soon."),
        (f"В {n} {ry}", f"at {w} / at the age of {w}"),
        (f"{n}-летний мальчик", f"{article} {w}-year-old boy"),
    ]
    table = ("<table><tr><th>По-русски</th><th>По-английски</th></tr>" +
             "".join(f"<tr><td>{a}</td><td><b>{b}</b></td></tr>" for a, b in rows) + "</table>")
    en_name, ru_name = ("Masha", "Маша") if n % 2 else ("Misha", "Миша")
    place_en = "I go to school." if n >= 7 else "I go to kindergarten."
    place_ru = "Я хожу в школу." if n >= 7 else "Я хожу в детский сад."
    body = [
        ("html", ANS_CSS + f'<div class="fxb-answer"><p><b>«Мне {n} {ry}» по-английски — I am {w} years old</b> '
                 f'[aɪ æm {pp} jɪəz əʊld]. Коротко: <b>I\'m {w}</b> [aɪm {pp}].</p></div>'),
        ("h2", f"Как сказать «мне {n} {ry}»"),
        ("p", f"Чтобы назвать возраст по-английски, используют глагол <b>to be</b>: I <b>am</b> {w}. "
              f"Слова years old можно добавить, можно опустить — оба варианта правильные. "
              f"Число {n} пишется <b>{w}</b> и произносится [{p}]."),
        ("h2", "Как говорить о возрасте"), ("html", table),
        ("h2", "Три распространённые ошибки"),
        ("ul", [f"<b>I have {w} years</b> — так нельзя: по-английски возраст не «имеют». Правильно: I am {w}.",
                f"<b>I am {w} year old</b> — после чисел больше одного нужно years: {w} years old.",
                f"<b>{article} {w}-years-old boy</b> — в прилагательном через дефис year без s: {article} {w}-year-old boy."]),
        ("h2", "Мини-рассказ о себе"),
        ("p", f"<i>Hi! My name is {en_name}. I'm {w} years old. {place_en} I like English and football.</i>"),
        ("p", f"Привет! Меня зовут {ru_name}. Мне {n} {ry}. {place_ru} Я люблю английский и футбол."),
        ("h2", "Диалог"),
        ("ul", ["— How old are you? [haʊ əʊld ɑː juː] — Сколько тебе лет?",
                f"— I'm {w}. And you? — Мне {n}. А тебе?",
                f"— I'm {nx}. — Мне {n + 1}."]),
        ("h2", "Как сказать о другом возрасте"),
        ("p", " · ".join(f'<a href="/{age_alias(k)}">Мне {k} {rus_years(k)}</a>' for k in AGES if k != n)),
        ("p", f"Число {n} отдельно: <a href=\"/chisla/{n}\">{n} на английском — {w}</a>. "
              f"Все числа — «{HUB}». Подробный разбор темы — «{AGE_HUB}»."),
        ("html", CTA),
    ]
    faq = [(f"Как сказать «мне {n} {ry}» по-английски?", f"I am {w} years old или коротко I'm {w}."),
           (f"Как сказать «ему {n} {ry}» и «ей {n} {ry}»?", f"He is {w}. She is {w}."),
           (f"Как будет «{n}-летний» по-английски?", f"{w}-year-old, например {article} {w}-year-old girl.")]
    return {
        "type": "article", "feed_alias": "blog-mne-10-let-na-anglijskom", "feed_label": "Возраст по-английски",
        "alias": age_alias(n),
        "title": f"Мне {n} {ry} на английском: I am {w} years old",
        "description": f"Как сказать «мне {n} {ry}» по-английски: I am {w} years old [aɪ æm {pp} jɪəz əʊld]. "
                       f"Ему и ей {n} {ry}, {n} с половиной {ry}, {n}-летний — с примерами.",
        "category": "Учим английский", "date": "2026-10-30", "reading_time": "3 минуты чтения",
        "hero_grad": "linear-gradient(135deg,#1f4e8c 0%,#392852 55%,#c24712 100%)",
        "body": body, "faq": faq,
        "related": [("Возраст по-английски", "/blog-mne-10-let-na-anglijskom"),
                    ("Числа 1–100", "/blog-schot-na-anglijskom"),
                    ("Бесплатная диагностика", "/diagnostika")],
    }


ALIASES = [f"chisla/{n}" for n in NUMBERS] + [age_alias(n) for n in AGES]


GRID_CSS = ('<style>.fxb-numgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(64px,1fr));gap:6px;'
            'margin:12px 0 20px;padding:0;list-style:none}.fxb-numgrid a{display:block;text-align:center;padding:8px 4px;'
            'border-radius:10px;background:#f4effa;color:#392852;font-weight:700;text-decoration:none}'
            '.fxb-numgrid a:hover{background:#662d92;color:#fff}.fxb-numgrid small{display:block;font-weight:500;'
            'font-size:11px;opacity:.75}</style>')


NUMBER_REFERENCE_CSS = ('<style>'
    '#fxb-page .fxb-number-reference{display:grid;gap:10px;margin:12px 0 24px}'
    '#fxb-page .fxb-number-reference details{border:1px solid #e6daf3;border-radius:14px;background:#faf7fd;overflow:hidden}'
    '#fxb-page .fxb-number-reference summary{padding:12px 14px;cursor:pointer;font-weight:800;color:var(--purple-2)}'
    '#fxb-page .fxb-number-reference summary:focus-visible{outline:2px solid var(--purple-2);outline-offset:-3px}'
    '#fxb-page.fxb-blog-page .fxb-article-body .fxb-number-reference table{display:table;table-layout:fixed;width:100%;margin:0;box-shadow:none;border-radius:0}'
    '#fxb-page.fxb-blog-page .fxb-article-body .fxb-number-reference th,#fxb-page.fxb-blog-page .fxb-article-body .fxb-number-reference td{padding:8px 10px;overflow-wrap:anywhere}'
    '#fxb-page .fxb-number-reference tbody th{background:#fff;color:var(--ink);font-weight:700;border-top:1px solid rgba(57,40,82,.08)}'
    '@media(max-width:450px){#fxb-page.fxb-blog-page .fxb-article-body .fxb-number-reference th,#fxb-page.fxb-blog-page .fxb-article-body .fxb-number-reference td{padding:8px 6px;font-size:13px;line-height:1.5}}'
    '</style>')


def _hub_items():
    sections = []
    for lo, hi in ((0, 10), (11, 20), (21, 40), (41, 60), (61, 80), (81, 100)):
        rows = ''.join(
            f'<tr data-fxb-number="{n}"><th scope="row">{n}</th>'
            f'<td><a href="/chisla/{n}" lang="en">{word(n)}</a></td>'
            f'<td><span lang="en-GB-fonipa">[{ipa(n)}]</span></td></tr>'
            for n in range(lo, hi + 1))
        label = f'Числа {lo}–{hi}'
        expanded = ' open' if lo == 0 else ''
        sections.append(f'<details{expanded}><summary>{label}</summary>'
            f'<table aria-label="{label}"><colgroup><col style="width:17%"><col style="width:43%"><col style="width:40%"></colgroup>'
            '<thead><tr><th scope="col">Число</th><th scope="col">По-английски</th><th scope="col">Транскрипция</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></details>')
    return [("h2", "Все числа от 0 до 100: таблица с транскрипцией"),
            ("p", "Выберите диапазон и найдите нужное число. В таблице дано британское произношение. По ссылке откроются примеры, порядковая форма и объяснение написания."),
            ("html", NUMBER_REFERENCE_CSS + '<div class="fxb-number-reference">' + ''.join(sections) + '</div>')]


def _age_items():
    grid = GRID_CSS + '<ul class="fxb-numgrid">' + "".join(
        f'<li><a href="/{age_alias(n)}">{n}<small>{rus_years(n)}</small></a></li>' for n in AGES) + "</ul>"
    return [("h2", "Фраза для вашего возраста"),
            ("p", "Выберите возраст — откроется готовая фраза с транскрипцией, вариантами «ему / ей», «с половиной», «почти» и мини-рассказом о себе."),
            ("html", grid)]


def _append(PAGES, alias, items):
    key = "page_" + alias.replace("/", "_").replace("-", "_") + ".html"
    p = PAGES.get(key)
    if not p or "body" not in p:
        return False
    body = list(p["body"])
    # Таблицу чисел показываем до объяснений; остальные справочники оставляем перед заключением.
    headings = [i for i, b in enumerate(body) if b[0] == "h2"]
    idx = (min(headings) if alias == "blog-schot-na-anglijskom" else max(headings)) if headings else len(body)
    body[idx:idx] = items
    p["body"] = body
    return True


def register(PAGES):
    for p in [number_page(n) for n in NUMBERS] + [age_page(n) for n in AGES]:
        PAGES["page_" + p["alias"].replace("/", "_").replace("-", "_") + ".html"] = p
    _append(PAGES, "blog-schot-na-anglijskom", _hub_items())
    _append(PAGES, "blog-mne-10-let-na-anglijskom", _age_items())


if __name__ == "__main__":
    for n in (0, 1, 3, 9, 12, 13, 15, 16, 21, 40, 45, 59, 99, 100):
        print(n, word(n), ipa(n), ordinal(n), short_ord(n))
    import json
    p = number_page(16)
    print(p["title"]); print(p["description"])
    for b in p["body"]:
        print(b[0], b[1] if isinstance(b[1], str) else " | ".join(b[1]))
    a = age_page(9)
    print(a["title"], a["alias"]); print(a["description"])
    print(age_alias(3), age_alias(4), len(ALIASES))
