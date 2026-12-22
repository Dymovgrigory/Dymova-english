# -*- coding: utf-8 -*-
"""Волна 39 (2026-10-31): сезонный спрос (Новый год, зима, каникулы, экзамены «за полгода»)
и онлайн-направление на всю Россию (онлайн-английский по возрастам 5–12 лет).

Факты о школе — только с сайта: онлайн-группа 9 000 ₽/мес, 2×60 минут, до 7 человек,
ступени Старт (5 лет) → My Level 1–4 (6–11 лет) → Get Involved (11–17 лет);
индивидуально 2 500 ₽/час; лицензия Л035-01255-50/01387611.
Каникулы в школах Долгопрудного 16–22.11.2026 — со слов владельца (31.10.2026).

Подключение: build_subpages.py — `import pages_wave39; pages_wave39.register(PAGES)`;
build_static_site.py — ALIASES.
"""
import sys as _sys

DATE = "2026-10-31"
GRAD_WINTER = "linear-gradient(135deg,#123a6b 0%,#2c4f8f 50%,#662d92 100%)"
GRAD_EXAM = "linear-gradient(135deg,#1f4e8c 0%,#392852 60%,#662d92 100%)"
GRAD_ONLINE = "linear-gradient(135deg,#0f5560 0%,#392852 55%,#662d92 100%)"

CSS = ('<style>.fxb-answer{background:linear-gradient(135deg,#f6f0fc,#fff7ef);border:1px solid #e6daf3;'
       'border-left:5px solid #662d92;border-radius:16px;padding:18px 22px!important;margin:4px 0 26px;font-size:1.08em}'
       '.fxb-answer p{margin:0 0 6px}.fxb-answer p:last-child{margin:0}'
       '.fxb-letter{background:#fffdf6;border:1px dashed #d9c38a;border-radius:16px;padding:18px 22px!important;'
       'font-family:Georgia,serif;line-height:1.7;margin:10px 0 20px}'
       '.fxb-plan td:first-child{white-space:nowrap;font-weight:700;color:#392852}</style>')

CTA_KIDS = ('<p><b>Хотите, чтобы английский звучал дома не только на праздники?</b> Приходите на бесплатную '
            '<a href="/diagnostika">диагностику</a>: очно в Долгопрудном или <a href="/online-zanyatiya">онлайн</a> '
            'из любого города России. Мини-группы до 7 человек, 2 занятия в неделю по 60 минут.</p>')
CTA_ONLINE = ('<p><b>Начать можно с бесплатной онлайн-диагностики:</b> педагог 20–30 минут общается с ребёнком, '
              'определяет уровень и называет ступень — Старт, My Level или Get Involved. '
              '<a href="/online-zanyatiya">Онлайн-группы</a> — 9 000 ₽ в месяц, 2 урока в неделю по 60 минут, до 7 детей. '
              'Лицензия Л035-01255-50/01387611: доступен налоговый вычет 13%.</p>'
              '<p>Первый пробный онлайн-урок бесплатный. Администратор согласует время и формат.</p><a class="fxb-btn-main" data-fxb-zayavka data-fxb-subject="Первое бесплатное пробное занятие онлайн" data-fxb-window="Онлайн по возрасту" role="button" tabindex="0">Записаться на первый бесплатный пробный онлайн-урок</a>')


def tbl(head, rows, cls=""):
    c = ' class="%s"' % cls if cls else ""
    return ("<table%s><tr>" % c + "".join("<th>%s</th>" % h for h in head) + "</tr>" +
            "".join("<tr>" + "".join("<td>%s</td>" % x for x in r) + "</tr>" for r in rows) + "</table>")


def words_table(rows):
    return tbl(["Слово", "Перевод", "Пример"],
               [("<b>%s</b><br><small>[%s]</small>" % (w, t), ru, "<i>%s</i><br>%s" % (en, ex_ru)) for w, t, ru, en, ex_ru in rows])


def post(alias, title, desc, category, body, faq, related, grad, rt="6 минут чтения"):
    return {"feed_alias": "blog", "feed_label": "Блог", "type": "article", "alias": alias, "title": title,
            "description": desc, "category": category, "date": DATE, "reading_time": rt,
            "hero_grad": grad, "body": body, "faq": faq, "related": related}


# ======================================================================== 1. Поздравления
GREET = [
    ("Happy New Year!", "С Новым годом!", "универсально"),
    ("Merry Christmas and a Happy New Year!", "Счастливого Рождества и Нового года!", "открытка, друзья"),
    ("Happy New Year 2027!", "С Новым 2027 годом!", "соцсети, чат"),
    ("Wishing you a happy and healthy New Year!", "Желаю счастливого и здорового Нового года!", "родственники"),
    ("May the New Year bring you joy, love and success.", "Пусть Новый год принесёт радость, любовь и успех.", "открытка"),
    ("All the best for 2027!", "Всего наилучшего в 2027 году!", "коллеги"),
    ("Season's greetings!", "Поздравляю с праздниками!", "официально, нейтрально"),
    ("Best wishes for the holiday season.", "Наилучшие пожелания в праздничный сезон.", "деловое письмо"),
    ("Warm wishes for a peaceful New Year.", "Тёплые пожелания мирного Нового года.", "открытка"),
    ("Cheers to a great year ahead!", "За отличный год впереди!", "тост, друзья"),
    ("Let's make 2027 our best year yet!", "Пусть 2027-й станет нашим лучшим годом!", "друзья, команда"),
    ("Thank you for this year — see you in 2027!", "Спасибо за этот год — до встречи в 2027-м!", "учителю, тренеру"),
    ("Happy holidays!", "Счастливых праздников!", "нейтрально, без привязки к Рождеству"),
    ("I wish you lots of snow, presents and happy days!", "Желаю много снега, подарков и счастливых дней!", "ребёнку"),
    ("Have a magical New Year!", "Волшебного Нового года!", "ребёнку, подруге"),
]
TEACHER = [
    ("Dear Ms Smith, thank you for your patience and kind lessons. Happy New Year!",
     "Дорогая миссис Смит, спасибо за терпение и добрые уроки. С Новым годом!"),
    ("Happy New Year to the best teacher! Thank you for helping me learn English.",
     "С Новым годом лучшего учителя! Спасибо, что помогаете мне учить английский."),
    ("Wishing you a restful holiday and a wonderful New Year!",
     "Желаю хорошо отдохнуть в праздники и чудесного Нового года!"),
]

P1 = post(
    "blog-pozdravleniya-s-novym-godom-na-anglijskom",
    "Поздравления с Новым годом на английском: 25 фраз с переводом",
    "Как поздравить с Новым годом по-английски: короткие и красивые фразы с переводом — друзьям, учителю, коллегам и ребёнку. Подписи для открыток и сообщений.",
    "Учим английский",
    [
        ("html", CSS + '<div class="fxb-answer"><p><b>«С Новым годом!» по-английски — Happy New Year!</b> '
                 '[ˈhæpi njuː ˈjɪə]. Вместе с Рождеством: <b>Merry Christmas and a Happy New Year!</b></p>'
                 '<p>Ниже — готовые фразы для открытки, сообщения и тоста, с переводом и подсказкой, кому они подходят.</p></div>'),
        ("h2", "Короткие поздравления на все случаи"),
        ("html", tbl(["По-английски", "Перевод", "Кому подходит"], [("<b>%s</b>" % a, b, c) for a, b, c in GREET])),
        ("h2", "Поздравление учителю английского"),
        ("p", "Учителю приятно получить открытку на языке, который он преподаёт. Достаточно двух предложений: обращение и благодарность."),
        ("html", tbl(["По-английски", "Перевод"], [("<b>%s</b>" % a, b) for a, b in TEACHER])),
        ("p", "Обращение: <b>Dear Ms Smith</b> — к женщине, <b>Dear Mr Smith</b> — к мужчине. Если фамилию по-английски писать странно, можно <b>Dear teacher</b> или по имени: <b>Dear Anna</b>."),
        ("h2", "Как подписать открытку"),
        ("ul", ["<b>With love,</b> — с любовью (родным и близким);",
                "<b>Best wishes,</b> — с наилучшими пожеланиями (универсально);",
                "<b>Warm regards,</b> — с теплом (коллегам, учителю);",
                "<b>Your student, Masha</b> — ваша ученица Маша."]),
        ("p", "После подписи ставится запятая, имя — с новой строки. Это правило английских писем и открыток."),
        ("h2", "Три частые ошибки"),
        ("ul", ["<b>Happy New Year</b> пишется с заглавных букв: это название праздника.",
                "<b>Merry Christmas</b> — именно merry, а не happy: так сложилось в языке. Happy Christmas тоже встречается в Британии, но реже.",
                "«С наступающим!» дословно не переводится. Перед праздником говорят <b>Have a happy New Year!</b> или <b>Happy New Year in advance!</b>"]),
        ("h2", "Мини-диалог 31 декабря"),
        ("ul", ["— Happy New Year, Tom! — С Новым годом, Том!",
                "— Happy New Year! What's your New Year's resolution? — С Новым годом! Какое у тебя обещание на новый год?",
                "— To speak English every day! — Говорить по-английски каждый день!"]),
        ("p", 'Ещё по теме: <a href="/blog-pismo-dedu-morozu-na-anglijskom">письмо Деду Морозу на английском</a>, '
              '<a href="/blog-rozhdestvo-na-anglijskom">слова про Рождество и Новый год</a>, '
              '<a href="/blog-zimnie-slova-na-anglijskom">зимние слова</a>.'),
        ("html", CTA_KIDS),
    ],
    [("Как сказать «С Новым годом» по-английски?", "Happy New Year! Вместе с Рождеством — Merry Christmas and a Happy New Year!"),
     ("Как поздравить учителя с Новым годом на английском?", "Например: Dear Ms Smith, thank you for your kind lessons. Happy New Year! Подпись: Your student, Masha."),
     ("Как сказать «С наступающим» по-английски?", "Have a happy New Year! или Happy New Year in advance! Дословного перевода нет.")],
    [("Письмо Деду Морозу на английском", "/blog-pismo-dedu-morozu-na-anglijskom"),
     ("Рождество и Новый год: слова", "/blog-rozhdestvo-na-anglijskom"),
     ("Бесплатная диагностика", "/diagnostika")],
    GRAD_WINTER, "5 минут чтения")

# ======================================================================== 2. Письмо Деду Морозу
LETTER = ('<div class="fxb-letter">Dear Santa / Dear Father Frost,<br><br>'
          'My name is Masha. I am eight years old. I live in Russia.<br>'
          'This year I was a good girl. I helped my mum and I learned a lot of English words.<br>'
          'For New Year I would like a puppy and a big box of paints.<br>'
          'I wish my family good health and lots of happy days.<br><br>'
          'Merry Christmas and Happy New Year!<br>'
          'Love,<br>Masha</div>')
P2 = post(
    "blog-pismo-dedu-morozu-na-anglijskom",
    "Письмо Деду Морозу на английском: образец с переводом и фразы",
    "Как написать письмо Деду Морозу или Санта-Клаусу на английском: готовый образец с переводом, план из 5 шагов и фразы для детей 6–12 лет.",
    "Учим английский",
    [
        ("html", CSS + '<div class="fxb-answer"><p><b>Письмо начинают словами Dear Santa</b> [dɪə ˈsæntə] или <b>Dear Father Frost</b> '
                 '(так по-английски называют Деда Мороза). Дальше — кто ты, как прошёл год, что хочешь в подарок и пожелание. '
                 'Заканчивают словами <b>Love,</b> и своим именем.</p></div>'),
        ("h2", "Образец письма"), ("html", LETTER),
        ("h2", "Перевод"),
        ("p", "Дорогой Санта / Дорогой Дед Мороз! Меня зовут Маша. Мне восемь лет. Я живу в России. В этом году я была хорошей девочкой: "
              "помогала маме и выучила много английских слов. На Новый год я хочу щенка и большую коробку красок. "
              "Желаю моей семье здоровья и много счастливых дней. С Рождеством и Новым годом! С любовью, Маша."),
        ("h2", "План письма из пяти шагов"),
        ("ul", ["<b>Обращение:</b> Dear Santa, / Dear Father Frost,",
                "<b>О себе:</b> My name is… I am … years old. I live in…",
                "<b>Каким был год:</b> This year I was good. I helped… I learned…",
                "<b>Желание:</b> For New Year I would like… / I want… / Could you bring me…?",
                "<b>Пожелание и подпись:</b> I wish… Merry Christmas! Love, (имя)"]),
        ("h2", "Полезные фразы"),
        ("html", tbl(["По-английски", "Перевод"], [
            ("<b>I was a good boy / a good girl.</b>", "Я был хорошим мальчиком / хорошей девочкой."),
            ("<b>I tried to be kind and helpful.</b>", "Я старался быть добрым и помогать."),
            ("<b>I would like … for New Year.</b>", "Я бы хотел(а) … на Новый год."),
            ("<b>Please bring … to my little brother.</b>", "Пожалуйста, принеси … моему младшему брату."),
            ("<b>How are your reindeer?</b>", "Как поживают твои олени?"),
            ("<b>Thank you for the presents!</b>", "Спасибо за подарки!"),
            ("<b>I wish everyone peace and happiness.</b>", "Желаю всем мира и счастья."),
        ])),
        ("h2", "По возрасту: сколько писать"),
        ("ul", ["<b>6–7 лет:</b> 3–4 предложения. Родитель пишет, ребёнок обводит или копирует, рисует подарок.",
                "<b>8–9 лет:</b> 5–6 предложений по плану выше — это уровень 2–3 класса.",
                "<b>10–12 лет:</b> 8–10 предложений: добавьте, чем запомнился год, и вопрос Санте (How are your elves?)."]),
        ("p", 'Ещё по теме: <a href="/blog-pozdravleniya-s-novym-godom-na-anglijskom">поздравления с Новым годом на английском</a>, '
              '<a href="/blog-rozhdestvo-na-anglijskom">слова про Рождество</a>, <a href="/blog-mesyacy-na-anglijskom">месяцы на английском</a>.'),
        ("html", CTA_KIDS),
    ],
    [("Как по-английски «Дед Мороз»?", "Father Frost. Западный аналог — Santa Claus. В письме можно написать Dear Santa или Dear Father Frost."),
     ("Как закончить письмо Деду Морозу на английском?", "Merry Christmas and Happy New Year! Затем Love, и имя на новой строке."),
     ("Сколько предложений писать ребёнку 8–9 лет?", "5–6 простых предложений: о себе, о годе, о желании и пожелание.")],
    [("Поздравления с Новым годом", "/blog-pozdravleniya-s-novym-godom-na-anglijskom"),
     ("Зимние слова на английском", "/blog-zimnie-slova-na-anglijskom"),
     ("Бесплатная диагностика", "/diagnostika")],
    GRAD_WINTER, "5 минут чтения")

# ======================================================================== 3. Зимние слова
WINTER = [
    ("winter", "ˈwɪntə", "зима", "I love winter.", "Я люблю зиму."),
    ("snow", "snəʊ", "снег", "There is a lot of snow today.", "Сегодня много снега."),
    ("snowflake", "ˈsnəʊfleɪk", "снежинка", "A snowflake fell on my nose.", "Снежинка упала мне на нос."),
    ("snowman", "ˈsnəʊmæn", "снеговик", "Let's build a snowman!", "Давай слепим снеговика!"),
    ("snowball", "ˈsnəʊbɔːl", "снежок", "We had a snowball fight.", "Мы играли в снежки."),
    ("ice", "aɪs", "лёд", "The ice on the lake is thick.", "Лёд на озере толстый."),
    ("icicle", "ˈaɪsɪkl", "сосулька", "Don't stand under the icicles.", "Не стой под сосульками."),
    ("frost", "frɒst", "мороз, иней", "There is frost on the window.", "На окне иней."),
    ("cold", "kəʊld", "холодный", "It's very cold outside.", "На улице очень холодно."),
    ("freezing", "ˈfriːzɪŋ", "морозный, ледяной", "My hands are freezing!", "У меня руки замёрзли!"),
    ("snowy", "ˈsnəʊi", "снежный", "It was a snowy day.", "Был снежный день."),
    ("slippery", "ˈslɪpəri", "скользкий", "The road is slippery.", "Дорога скользкая."),
    ("blizzard", "ˈblɪzəd", "метель", "We stayed home because of the blizzard.", "Мы остались дома из-за метели."),
    ("sledge", "sledʒ", "санки", "My sledge is red.", "Мои санки красные."),
    ("skis", "skiːz", "лыжи", "Where are my skis?", "Где мои лыжи?"),
    ("skates", "skeɪts", "коньки", "I got new skates.", "Мне подарили новые коньки."),
    ("skating rink", "ˈskeɪtɪŋ rɪŋk", "каток", "Let's go to the skating rink.", "Пойдём на каток."),
    ("hat", "hæt", "шапка", "Put on your hat.", "Надень шапку."),
    ("scarf", "skɑːf", "шарф", "This scarf is warm.", "Этот шарф тёплый."),
    ("mittens", "ˈmɪtnz", "варежки", "I lost my mittens.", "Я потерял варежки."),
    ("gloves", "ɡlʌvz", "перчатки", "Wear your gloves.", "Надень перчатки."),
    ("coat", "kəʊt", "пальто, куртка", "Take your coat.", "Возьми куртку."),
    ("boots", "buːts", "сапоги, ботинки", "My boots are wet.", "У меня мокрые ботинки."),
    ("hot chocolate", "hɒt ˈtʃɒklət", "горячий шоколад", "A cup of hot chocolate, please.", "Чашку горячего шоколада, пожалуйста."),
    ("blanket", "ˈblæŋkɪt", "плед, одеяло", "I'm reading under a blanket.", "Я читаю под пледом."),
    ("winter holidays", "ˈwɪntə ˈhɒlədeɪz", "зимние каникулы", "Winter holidays start in December.", "Зимние каникулы начинаются в декабре."),
]
VERBS = [("to ski", "skiː", "кататься на лыжах"), ("to skate", "skeɪt", "кататься на коньках"),
         ("to sledge", "sledʒ", "кататься на санках"), ("to build a snowman", "bɪld ə ˈsnəʊmæn", "лепить снеговика"),
         ("to have a snowball fight", "ˈsnəʊbɔːl faɪt", "играть в снежки"), ("to freeze", "friːz", "мёрзнуть, замерзать")]
P3 = post(
    "blog-zimnie-slova-na-anglijskom",
    "Зимние слова на английском с транскрипцией: 26 слов и фразы для детей",
    "Зима на английском: снег, снеговик, санки, каток и другие зимние слова с транскрипцией, переводом и примерами. Глаголы и игры для детей.",
    "Учим английский",
    [
        ("html", CSS + '<div class="fxb-answer"><p><b>«Зима» по-английски — winter</b> [ˈwɪntə], «снег» — <b>snow</b> [snəʊ], '
                 '«снеговик» — <b>snowman</b> [ˈsnəʊmæn]. Ниже — 26 главных зимних слов с примерами: их проходят в 2–4 классах.</p></div>'),
        ("h2", "26 зимних слов"), ("html", words_table(WINTER)),
        ("h2", "Зимние глаголы"),
        ("html", tbl(["Глагол", "Транскрипция", "Перевод"], [("<b>%s</b>" % a, "[%s]" % b, c) for a, b, c in VERBS])),
        ("h2", "Как говорить о погоде зимой"),
        ("ul", ["<b>It's snowing.</b> — Идёт снег.", "<b>It's cold / freezing.</b> — Холодно / морозно.",
                "<b>It's minus ten.</b> — Минус десять.", "<b>The sun is shining, but it's cold.</b> — Солнце светит, но холодно."]),
        ("h2", "Три игры, чтобы слова запомнились"),
        ("ul", ["<b>Одеваемся на прогулку по-английски.</b> Ребёнок называет вещь, прежде чем её надеть: hat, scarf, mittens.",
                "<b>Снежный «Я вижу».</b> На прогулке: I can see… a snowman! Кто больше назовёт.",
                "<b>Рисуем и подписываем.</b> Зимняя картинка, к каждому предмету — английская подпись."]),
        ("p", 'Ещё: <a href="/english-words/pogoda">слова про погоду</a>, <a href="/english-words/odezhda">одежда на английском</a>, '
              '<a href="/blog-vremena-goda-na-anglijskom">времена года</a>, <a href="/blog-rozhdestvo-na-anglijskom">Рождество и Новый год</a>.'),
        ("html", CTA_KIDS),
    ],
    [("Как будет «зима» по-английски?", "Winter [ˈwɪntə]. Зимой — in winter."),
     ("Как по-английски «снеговик» и «санки»?", "Snowman [ˈsnəʊmæn] и sledge [sledʒ]; в американском английском санки — sled."),
     ("Чем отличаются mittens и gloves?", "Mittens — варежки (без пальцев), gloves — перчатки.")],
    [("Времена года на английском", "/blog-vremena-goda-na-anglijskom"),
     ("Слова по темам", "/english-words"), ("Бесплатная диагностика", "/diagnostika")],
    GRAD_WINTER, "5 минут чтения")

# ======================================================================== 4. Рождество
XMAS = [
    ("Christmas", "ˈkrɪsməs", "Рождество", "We celebrate Christmas on 7 January.", "Мы празднуем Рождество 7 января."),
    ("New Year", "njuː ˈjɪə", "Новый год", "New Year is my favourite holiday.", "Новый год — мой любимый праздник."),
    ("New Year's Eve", "njuː jɪəz ˈiːv", "канун Нового года, 31 декабря", "We stay up late on New Year's Eve.", "31 декабря мы ложимся поздно."),
    ("Christmas tree", "ˈkrɪsməs triː", "ёлка", "Let's decorate the Christmas tree!", "Давай нарядим ёлку!"),
    ("decorations", "ˌdekəˈreɪʃnz", "украшения", "The decorations are in the box.", "Украшения в коробке."),
    ("bauble", "ˈbɔːbl", "ёлочный шар", "This bauble is gold.", "Этот шар золотой."),
    ("tinsel", "ˈtɪnsl", "мишура", "Put the tinsel on the tree.", "Повесь мишуру на ёлку."),
    ("fairy lights", "ˈfeəri laɪts", "гирлянда (огоньки)", "Turn on the fairy lights.", "Включи гирлянду."),
    ("star", "stɑː", "звезда", "There's a star on the top.", "Наверху звезда."),
    ("present / gift", "ˈpreznt / ɡɪft", "подарок", "This present is for you.", "Этот подарок для тебя."),
    ("Santa Claus", "ˈsæntə klɔːz", "Санта-Клаус", "Santa Claus has a red coat.", "У Санта-Клауса красная шуба."),
    ("Father Frost", "ˈfɑːðə frɒst", "Дед Мороз", "Father Frost comes with the Snow Maiden.", "Дед Мороз приходит со Снегурочкой."),
    ("Snow Maiden", "snəʊ ˈmeɪdn", "Снегурочка", "The Snow Maiden is his granddaughter.", "Снегурочка — его внучка."),
    ("reindeer", "ˈreɪndɪə", "северный олень", "Santa's reindeer can fly.", "Олени Санты умеют летать."),
    ("sleigh", "sleɪ", "сани", "The sleigh is full of presents.", "Сани полны подарков."),
    ("stocking", "ˈstɒkɪŋ", "рождественский носок", "Children hang stockings by the fireplace.", "Дети вешают носки у камина."),
    ("wreath", "riːθ", "венок", "There's a wreath on the door.", "На двери венок."),
    ("gingerbread", "ˈdʒɪndʒəbred", "имбирный пряник", "We baked gingerbread men.", "Мы испекли имбирных человечков."),
    ("fireworks", "ˈfaɪəwɜːks", "фейерверк, салют", "We watched the fireworks at midnight.", "В полночь мы смотрели салют."),
    ("midnight", "ˈmɪdnaɪt", "полночь", "The clock strikes midnight.", "Часы бьют полночь."),
    ("to celebrate", "ˈselɪbreɪt", "праздновать", "How do you celebrate New Year?", "Как вы празднуете Новый год?"),
    ("to make a wish", "meɪk ə wɪʃ", "загадать желание", "Make a wish at midnight!", "Загадай желание в полночь!"),
]
P4 = post(
    "blog-rozhdestvo-na-anglijskom",
    "Рождество и Новый год на английском: 22 слова и чем традиции отличаются",
    "Ёлка, подарки, Дед Мороз и Санта-Клаус по-английски: 22 праздничных слова с транскрипцией и примерами. Как празднуют Рождество в Британии и у нас.",
    "Учим английский",
    [
        ("html", CSS + '<div class="fxb-answer"><p><b>Рождество — Christmas</b> [ˈkrɪsməs], <b>Новый год — New Year</b> [njuː ˈjɪə], '
                 '<b>ёлка — Christmas tree</b>, <b>Дед Мороз — Father Frost</b>. В Британии главный праздник — Рождество 25 декабря, '
                 'у нас — Новый год, а Рождество отмечают 7 января.</p></div>'),
        ("h2", "22 праздничных слова"), ("html", words_table(XMAS)),
        ("h2", "Чем отличаются традиции"),
        ("html", tbl(["", "Британия и США", "Россия"], [
            ("Главный праздник", "Christmas, 25 декабря", "Новый год, 1 января"),
            ("Кто приносит подарки", "Santa Claus, ночью кладёт в stocking", "Дед Мороз, под ёлку"),
            ("Когда дарят", "Утром 25 декабря", "В новогоднюю ночь или утром 1 января"),
            ("Праздничная еда", "roast turkey, Christmas pudding", "салаты, мандарины, пироги"),
        ])),
        ("h2", "Что спросить и рассказать на уроке"),
        ("ul", ["<b>What do you want for New Year?</b> — Что ты хочешь на Новый год?",
                "<b>We decorate the tree on 30 December.</b> — Мы наряжаем ёлку 30 декабря.",
                "<b>At midnight we make a wish.</b> — В полночь мы загадываем желание."]),
        ("p", 'Ещё по теме: <a href="/blog-pozdravleniya-s-novym-godom-na-anglijskom">поздравления с Новым годом</a>, '
              '<a href="/blog-pismo-dedu-morozu-na-anglijskom">письмо Деду Морозу</a>, '
              '<a href="/english-words/prazdniki">праздники на английском</a>, '
              '<a href="/blog-halloween-rozhdestvo-foxinburg">как праздники проходят у нас в школе</a>.'),
        ("html", CTA_KIDS),
    ],
    [("Как будет «ёлка» по-английски?", "Christmas tree [ˈkrɪsməs triː]. Нарядить ёлку — to decorate the Christmas tree."),
     ("Как по-английски Дед Мороз и Снегурочка?", "Father Frost и Snow Maiden."),
     ("Когда Рождество в Британии?", "25 декабря. В России Рождество отмечают 7 января.")],
    [("Письмо Деду Морозу", "/blog-pismo-dedu-morozu-na-anglijskom"),
     ("Зимние слова", "/blog-zimnie-slova-na-anglijskom"), ("Бесплатная диагностика", "/diagnostika")],
    GRAD_WINTER, "5 минут чтения")

# ======================================================================== 5–7. Месяцы, дни недели, времена года
MONTHS = [("January", "ˈdʒænjuəri", "январь"), ("February", "ˈfebruəri", "февраль"), ("March", "mɑːtʃ", "март"),
          ("April", "ˈeɪprəl", "апрель"), ("May", "meɪ", "май"), ("June", "dʒuːn", "июнь"), ("July", "dʒuˈlaɪ", "июль"),
          ("August", "ˈɔːɡəst", "август"), ("September", "sepˈtembə", "сентябрь"), ("October", "ɒkˈtəʊbə", "октябрь"),
          ("November", "nəʊˈvembə", "ноябрь"), ("December", "dɪˈsembə", "декабрь")]
P5 = post(
    "blog-mesyacy-na-anglijskom",
    "Месяцы на английском с транскрипцией и переводом: как писать даты",
    "Все 12 месяцев по-английски с транскрипцией, сокращения Jan, Feb, предлоги in и on, как написать дату и день рождения. Таблица и примеры для детей.",
    "Учим английский",
    [
        ("html", CSS + '<div class="fxb-answer"><p><b>Месяцы по-английски:</b> January, February, March, April, May, June, July, '
                 'August, September, October, November, December. Пишутся <b>всегда с заглавной буквы</b>; '
                 '«в январе» — <b>in January</b>, «1 января» — <b>on the 1st of January</b>.</p></div>'),
        ("h2", "12 месяцев: таблица"),
        ("html", tbl(["№", "Месяц", "Транскрипция", "Перевод", "Сокращение"],
                     [(str(i + 1), "<b>%s</b>" % m, "[%s]" % t, r, m[:3] + ("" if len(m) <= 4 else ".")) for i, (m, t, r) in enumerate(MONTHS)])),
        ("h2", "Предлоги: in или on"),
        ("ul", ["<b>in</b> + месяц: in May — в мае, in December — в декабре;",
                "<b>on</b> + дата: on the 5th of May / on May 5 — 5 мая;",
                "<b>in</b> + год: in 2027 — в 2027 году."]),
        ("h2", "Как написать и прочитать дату"),
        ("html", tbl(["Британский вариант", "Американский вариант", "Как читают"], [
            ("31 December 2026", "December 31, 2026", "the thirty-first of December / December thirty-first"),
            ("1 January 2027", "January 1, 2027", "the first of January / January first"),
            ("31/12/2026", "12/31/2026", "в США сначала месяц, потом день"),
        ])),
        ("h2", "Мой день рождения"),
        ("ul", ["<b>My birthday is in March.</b> — Мой день рождения в марте.",
                "<b>My birthday is on the 8th of March.</b> — Мой день рождения 8 марта.",
                "<b>When is your birthday?</b> — Когда у тебя день рождения?"]),
        ("h2", "Как запомнить быстрее"),
        ("ul", ["Учите по сезонам, по три месяца: winter — December, January, February.",
                "Каждое утро называйте дату по-английски: Today is the 1st of November.",
                'Порядковые числа (first, second, third) — в статье <a href="/blog-schot-na-anglijskom">числа на английском</a>.'
                ]),
        ("p", 'Ещё: <a href="/blog-dni-nedeli-na-anglijskom">дни недели на английском</a>, '
              '<a href="/blog-vremena-goda-na-anglijskom">времена года</a>, <a href="/english-words/vremya-i-chisla">время и числа</a>.'),
        ("html", CTA_KIDS),
    ],
    [("Месяцы на английском пишутся с большой буквы?", "Да, всегда: January, May, December."),
     ("Как сказать «в январе» по-английски?", "In January. А с датой — on the 1st of January."),
     ("Как сокращают месяцы?", "Тремя буквами: Jan, Feb, Mar, Apr, Aug, Sep (или Sept), Oct, Nov, Dec. May, June и July часто пишут полностью.")],
    [("Дни недели на английском", "/blog-dni-nedeli-na-anglijskom"),
     ("Числа на английском", "/blog-schot-na-anglijskom"), ("Бесплатная диагностика", "/diagnostika")],
    GRAD_EXAM, "4 минуты чтения")

DAYS = [("Monday", "ˈmʌndeɪ", "понедельник", "Mon"), ("Tuesday", "ˈtjuːzdeɪ", "вторник", "Tue"),
        ("Wednesday", "ˈwenzdeɪ", "среда", "Wed"), ("Thursday", "ˈθɜːzdeɪ", "четверг", "Thu"),
        ("Friday", "ˈfraɪdeɪ", "пятница", "Fri"), ("Saturday", "ˈsætədeɪ", "суббота", "Sat"),
        ("Sunday", "ˈsʌndeɪ", "воскресенье", "Sun")]
P6 = post(
    "blog-dni-nedeli-na-anglijskom",
    "Дни недели на английском с транскрипцией: таблица, сокращения и предлог on",
    "Понедельник, вторник, среда по-английски: все 7 дней недели с транскрипцией и переводом, сокращения Mon, Tue, предлог on и фразы для расписания.",
    "Учим английский",
    [
        ("html", CSS + '<div class="fxb-answer"><p><b>Дни недели по-английски:</b> Monday, Tuesday, Wednesday, Thursday, Friday, '
                 'Saturday, Sunday. Пишутся с заглавной буквы, «в понедельник» — <b>on Monday</b>. '
                 'Самое трудное слово — <b>Wednesday</b>: читается [ˈwenzdeɪ], первая d не произносится.</p></div>'),
        ("h2", "7 дней недели"),
        ("html", tbl(["День", "Транскрипция", "Перевод", "Сокращение"], [("<b>%s</b>" % a, "[%s]" % b, c, d) for a, b, c, d in DAYS])),
        ("h2", "Предлог on и другие фразы"),
        ("ul", ["<b>on Monday</b> — в понедельник;", "<b>on Mondays</b> — по понедельникам;",
                "<b>at the weekend</b> (брит.) / <b>on the weekend</b> (амер.) — на выходных;",
                "<b>every Friday</b> — каждую пятницу (без предлога);", "<b>next Tuesday / last Sunday</b> — в следующий вторник / в прошлое воскресенье."]),
        ("h2", "Расписание на английском"),
        ("ul", ["<b>I have English on Tuesdays and Thursdays.</b> — У меня английский по вторникам и четвергам.",
                "<b>What day is it today? — It's Friday.</b> — Какой сегодня день? — Пятница.",
                "<b>See you on Monday!</b> — Увидимся в понедельник!"]),
        ("h2", "Подсказки для запоминания"),
        ("ul", ["<b>Sunday</b> — день солнца (sun), <b>Monday</b> — день луны (moon).",
                "<b>Saturday</b> связан с Сатурном.",
                "Thursday и Tuesday путают чаще всего: в <b>Th</b>ursday — звук [θ], как в слове <b>th</b>ree."]),
        ("p", 'Ещё: <a href="/blog-mesyacy-na-anglijskom">месяцы на английском</a>, <a href="/blog-vremena-goda-na-anglijskom">времена года</a>, '
              '<a href="/english-words/vremya-i-chisla">время и числа</a>.'),
        ("html", CTA_KIDS),
    ],
    [("Как правильно произносится Wednesday?", "[ˈwenzdeɪ] — «уэнздэй», первая буква d не читается."),
     ("Какой предлог с днями недели?", "On: on Monday — в понедельник, on Mondays — по понедельникам."),
     ("С какой буквы пишут дни недели?", "Всегда с заглавной: Monday, Friday.")],
    [("Месяцы на английском", "/blog-mesyacy-na-anglijskom"),
     ("Слова по темам", "/english-words"), ("Бесплатная диагностика", "/diagnostika")],
    GRAD_EXAM, "4 минуты чтения")

P7 = post(
    "blog-vremena-goda-na-anglijskom",
    "Времена года на английском: winter, spring, summer, autumn — с транскрипцией",
    "Зима, весна, лето, осень по-английски с транскрипцией, месяцы каждого сезона, предлог in, погода и фразы для рассказа «Моё любимое время года».",
    "Учим английский",
    [
        ("html", CSS + '<div class="fxb-answer"><p><b>Времена года по-английски:</b> winter [ˈwɪntə] — зима, spring [sprɪŋ] — весна, '
                 'summer [ˈsʌmə] — лето, autumn [ˈɔːtəm] — осень (в США — <b>fall</b> [fɔːl]). '
                 '«Зимой» — <b>in winter</b>, с маленькой буквы.</p></div>'),
        ("h2", "Сезоны и месяцы"),
        ("html", tbl(["Сезон", "Транскрипция", "Перевод", "Месяцы"], [
            ("<b>winter</b>", "[ˈwɪntə]", "зима", "December, January, February"),
            ("<b>spring</b>", "[sprɪŋ]", "весна", "March, April, May"),
            ("<b>summer</b>", "[ˈsʌmə]", "лето", "June, July, August"),
            ("<b>autumn / fall</b>", "[ˈɔːtəm] / [fɔːl]", "осень", "September, October, November"),
        ])),
        ("h2", "Погода в каждом сезоне"),
        ("ul", ["<b>Winter:</b> It's cold and snowy. — Холодно и снежно.",
                "<b>Spring:</b> It's warm, the snow melts. — Тепло, снег тает.",
                "<b>Summer:</b> It's hot and sunny. — Жарко и солнечно.",
                "<b>Autumn:</b> It's rainy and windy. — Дождливо и ветрено."]),
        ("h2", "Рассказ «Моё любимое время года»"),
        ("p", "<i>My favourite season is winter. It is cold and snowy. In winter I go skating and build a snowman with my friends. "
              "I like New Year and winter holidays. I love winter!</i>"),
        ("p", "Моё любимое время года — зима. Холодно и снежно. Зимой я катаюсь на коньках и леплю снеговика с друзьями. "
              "Я люблю Новый год и зимние каникулы. Я люблю зиму!"),
        ("h2", "Ошибки"),
        ("ul", ["Названия сезонов пишут <b>с маленькой буквы</b>, в отличие от месяцев.",
                "«Зимой» — <b>in winter</b>, без артикля. In the winter тоже встречается, но в школе учат первый вариант."]),
        ("p", 'Ещё: <a href="/blog-zimnie-slova-na-anglijskom">зимние слова</a>, <a href="/blog-mesyacy-na-anglijskom">месяцы</a>, '
              '<a href="/english-words/pogoda">погода на английском</a>.'),
        ("html", CTA_KIDS),
    ],
    [("Как по-английски «осень»?", "Autumn [ˈɔːtəm] в британском английском и fall [fɔːl] в американском."),
     ("Времена года пишутся с большой буквы?", "Нет, с маленькой: winter, spring. С большой пишут месяцы и дни недели."),
     ("Как сказать «летом»?", "In summer.")],
    [("Месяцы на английском", "/blog-mesyacy-na-anglijskom"),
     ("Зимние слова", "/blog-zimnie-slova-na-anglijskom"), ("Бесплатная диагностика", "/diagnostika")],
    GRAD_EXAM, "4 минуты чтения")

# ======================================================================== 8–9. ОГЭ/ЕГЭ за полгода
def exam_post(kind):
    oge = kind == "oge"
    name = "ОГЭ" if oge else "ЕГЭ"
    alias = "blog-%s-po-anglijskomu-za-polgoda" % kind
    plan = [
        ("Январь", "Диагностика и пробник «как есть». Слабые разделы — в план. Ежедневно 15 минут слов из кодификатора."),
        ("Февраль", "Грамматика и лексика: формы глаголов и словообразование — разделы, где теряют больше всего баллов."
),
        ("Март", "Письмо: " + ("электронное письмо другу по критериям" if oge else "электронное письмо и развёрнутое письменное высказывание по критериям") +
                 ". Каждая работа — с разбором педагога."),
        ("Апрель", "Устная часть: чтение вслух, диалог, монолог — под таймер, с записью и разбором."),
        ("Май", "Полные пробники в формате экзамена раз в неделю, работа над ошибками, стратегия по времени."),
        ("Июнь", "Экзамен. Последняя неделя — лёгкое повторение и сон, без новых тем."),
    ]
    body = [
        ("html", CSS + '<div class="fxb-answer"><p><b>Подготовиться к %s по английскому за полгода реально</b>, если стартовать в январе '
                 'с базой хотя бы A2 и заниматься 2–3 раза в неделю плюс 15–20 минут дома ежедневно. '
                 'План по месяцам — ниже.</p></div>' % name),
        ("h2", "Кому хватит полугода"),
        ("ul", ["Тем, кто учит английский в школе без больших пробелов и понимает простые тексты.",
                "Тем, кто готов к регулярности: два-три занятия в неделю важнее одного марафона перед экзаменом.",
                "Если база слабая (не читает, путает времена), начинать нужно раньше или ставить реалистичную цель — например, уверенная «4»."
                if oge else "Если цель — 80+ баллов, а база ниже B1, полгода хватит на сильный рост, но не на чудо: честно оцените старт на диагностике."]),
        ("h2", "План подготовки по месяцам"),
        ("html", tbl(["Месяц", "Что делаем"], plan, "fxb-plan")),
        ("h2", "Структура экзамена — коротко"),
        ("p", ("ОГЭ по английскому состоит из письменной части (аудирование, чтение, грамматика и лексика, письмо) и устной части "
               "(чтение вслух, условный диалог, монологическое высказывание). Подробно — в разборе "
               '<a href="/blog-struktura-oge-anglijskij">структуры ОГЭ</a>.')
              if oge else
              ("ЕГЭ по английскому состоит из письменной части (аудирование, чтение, грамматика и лексика, письменная часть с двумя заданиями) "
               "и устной части (чтение вслух, вопросы, интервью, монолог). Подробно — в разборе "
               '<a href="/blog-struktura-ege-anglijskij">структуры ЕГЭ</a>.')),
        ("p", "Сроки основного периода утверждает Рособрнадзор: экзамены проходят в конце мая — июне. Следите за официальным расписанием."),
        ("h2", "Где теряют баллы чаще всего"),
        ("ul", ["Грамматика и словообразование: знают правило, но ошибаются в форме слова.",
                "Письмо: не выполняют все пункты задания и теряют баллы по критериям, а не за язык.",
                "Устная часть: молчат под таймером. Это тренируется только практикой вслух."]),
        ("h2", "Как готовим в Фоксинбурге"),
        ("p", ('<a href="/%s">Подготовка к %s</a> — в мини-группе и индивидуально (2 500 ₽ за час), очно в Долгопрудном или онлайн. '
               'Старт — бесплатная диагностика с пробником: после неё вы получите план на оставшиеся месяцы.')
              % ("oge-anglijskij" if oge else "ege-anglijskij", name)),
        ("p", 'Ещё по теме: <a href="/blog-kogda-nachinat-gotovitsya-k-oge">когда начинать готовиться к ОГЭ</a>, '
              '<a href="/blog-onlajn-podgotovka-k-oge-anglijskij">подготовка к ОГЭ онлайн</a>, '
              '<a href="/blog-ustnaya-chast-%s">устная часть %s</a>.' % ("oge" if oge else "ege", name)),
    ]
    faq = [("Можно ли подготовиться к %s по английскому за полгода?" % name,
            "Да, если база не ниже A2 и вы занимаетесь 2–3 раза в неделю плюс немного каждый день. С нуля полгода мало."),
           ("Когда начинать, чтобы успеть?", "Лучше всего — в начале января: остаётся время на все разделы и 4–6 пробников."),
           ("Сколько стоит подготовка в Фоксинбурге?", "Индивидуально — 2 500 ₽ за час. Диагностика с пробником бесплатная.")]
    return post(alias,
                "Подготовка к %s по английскому за полгода: план с января по июнь" % name,
                "Как подготовиться к %s по английскому за 6 месяцев: кому хватит полугода, план по месяцам, где теряют баллы. Подготовка очно в Долгопрудном и онлайн." % name,
                "Экзамены", body, faq,
                [("Подготовка к %s" % name, "/%s" % ("oge-anglijskij" if oge else "ege-anglijskij")),
                 ("Бесплатная диагностика", "/diagnostika"), ("Онлайн-занятия", "/online-zanyatiya")],
                GRAD_EXAM, "6 минут чтения")


P8, P9 = exam_post("oge"), exam_post("ege")

# ======================================================================== 10. Взрослым с января
P10 = post(
    "blog-anglijskij-s-yanvarya-dlya-vzroslyh",
    "Английский с января: как взрослому начать и не бросить к февралю",
    "Новогоднее обещание выучить английский: почему его бросают и как сделать иначе. Реалистичный план на первые 3 месяца для взрослых, группы и индивидуально.",
    "Родителям",
    [
        ("html", CSS + '<div class="fxb-answer"><p><b>Главная причина, почему английский «с понедельника» бросают, — нет расписания и человека, '
                 'который ждёт.</b> Приложение не обидится, если вы пропустите. Группа и педагог — да. '
                 'Поэтому лучший старт с января — 2 занятия в неделю в фиксированное время плюс 10 минут в день.</p></div>'),
        ("h2", "Почему цель «выучить английский» не работает"),
        ("ul", ["Она не измерима: непонятно, когда «выучил».",
                "Нет даты: «когда-нибудь» проигрывает любым делам.",
                "Нет внешней опоры: в одиночку мотивация заканчивается к середине января."]),
        ("h2", "Как сформулировать цель на 3 месяца"),
        ("ul", ["«К апрелю могу 5 минут рассказать о себе и работе без пауз».",
                "«К апрелю понимаю серию сериала с английскими субтитрами».",
                "«К апрелю пишу рабочее письмо без переводчика»."]),
        ("h2", "План на январь–март"),
        ("html", tbl(["Месяц", "Фокус"], [
            ("Январь", "Диагностика уровня, группа по уровню, привычка: 2 урока в неделю + 10 минут слов ежедневно."),
            ("Февраль", "Говорение на бытовые и рабочие темы, базовые времена, первые письма."),
            ("Март", "Проверка цели: рассказ, письмо или фильм. Новая цель на весну."),
        ], "fxb-plan")),
        ("h2", "Группа или индивидуально"),
        ("p", "В группе дешевле и есть ритм, который держит. Индивидуально — быстрее под конкретную задачу: собеседование, переезд, экзамен. "
              'У нас есть <a href="/anglijskij-dlya-vzroslyh">мини-группы для взрослых</a> утром и вечером и '
              '<a href="/repetitor">индивидуальные занятия</a> — 2 500 ₽ за час, очно в Долгопрудном или онлайн.'),
        ("p", 'Ещё по теме: <a href="/blog-pozdno-li-uchit-anglijskij">поздно ли учить английский</a>, '
              '<a href="/blog-onlajn-anglijskij-dlya-vzroslyh">онлайн-английский для взрослых</a>, '
              '<a href="/blog-yazykovoj-barer">языковой барьер</a>.'),
        ("p", "<b>Начните с бесплатной диагностики</b> — определим уровень и подберём группу, чтобы в январе вы уже занимались, а не искали курсы."),
    ],
    [("Сколько раз в неделю заниматься взрослому?", "Минимум 2 занятия по 60 минут плюс 10 минут самостоятельно каждый день."),
     ("За сколько можно заговорить с нуля?", "Первые простые диалоги на бытовые темы обычно появляются через 2–3 месяца регулярных занятий."),
     ("Сколько стоят индивидуальные занятия?", "2 500 ₽ за час, очно или онлайн. Диагностика бесплатная.")],
    [("Английский для взрослых", "/anglijskij-dlya-vzroslyh"), ("Индивидуальные занятия", "/repetitor"),
     ("Бесплатная диагностика", "/diagnostika")],
    GRAD_EXAM, "5 минут чтения")

# ======================================================================== 11. Каникулы в Долгопрудном
P11 = post(
    "blog-kanikuly-v-dolgoprudnom-noyabr-2026",
    "Каникулы в Долгопрудном 16–22 ноября 2026: чем занять ребёнка",
    "Ноябрьские каникулы в школах Долгопрудного — с 16 по 22 ноября 2026 года. Идеи, как провести неделю с пользой, и как не растерять английский за каникулы.",
    "Родителям",
    [
        ("html", CSS + '<div class="fxb-answer"><p><b>Ближайшие каникулы в школах Долгопрудного — с 16 по 22 ноября 2026 года.</b> '
                 'Неделя — хороший момент подтянуть то, что «поехало» в первой четверти, без нагрузки школьного расписания.</p></div>'),
        ("h2", "Как не потерять английский за неделю"),
        ("ul", ["10–15 минут в день важнее двух часов в воскресенье: язык держится на повторе.",
                "Один мультфильм или серия на английском с субтитрами — каждый день.",
                "Пять новых слов в день по теме, которая нравится ребёнку.",
                "Одна короткая устная история вечером: что я сегодня делал — по-английски."]),
        ("h2", "Если в четверти появились пробелы"),
        ("p", "Каникулы — время спокойно закрыть пробел, пока он маленький. Бесплатная диагностика покажет, где именно проблема: "
              "слова, грамматика, чтение или говорение. Подробнее — в статьях о "
              '<a href="/blog-probely-po-anglijskomu">пробелах по английскому</a> и '
              '<a href="/blog-anglijskij-na-kanikulah">английском на каникулах</a>.'),
        ("h2", "Программа Фоксинбурга на каникулы"),
        ("p", "Мы готовим программу для детей на каникулы — подробности и даты опубликуем в "
              '<a href="/novosti">новостях</a> и в карточках школы на Яндекс.Картах. '
              "Чтобы узнать первыми, оставьте заявку на диагностику или позвоните: "
              '<a href="tel:+79167323169">8 916 732-31-69</a> (Ракетостроителей, 9к3), '
              '<a href="tel:+79939232309">8 993 923-23-09</a> (Лихачёвский, 76к1).'),
        ("p", 'Прошлые программы: <a href="/letnyaya-akademiya">Летняя академия</a>, '
              '<a href="/vesennyaya-akademiya-2026">Весенняя академия 2026</a>.'),
    ],
    [("Когда каникулы в школах Долгопрудного в ноябре 2026?", "С 16 по 22 ноября 2026 года."),
     ("Как не забыть английский за каникулы?", "Заниматься понемногу каждый день: 10–15 минут слов, мультфильм на английском, короткий рассказ вслух."),
     ("Будет ли у Фоксинбурга программа на каникулы?", "Да, детали опубликуем в новостях и на Яндекс.Картах. Оставьте заявку, чтобы узнать первыми.")],
    [("Английский на каникулах", "/blog-anglijskij-na-kanikulah"), ("Летняя академия", "/letnyaya-akademiya"),
     ("Бесплатная диагностика", "/diagnostika")],
    GRAD_WINTER, "3 минуты чтения")

# ======================================================================== 12. Онлайн по возрастам 5–12
AGE = {
    5: dict(ry="лет", school="детский сад, старшая группа", step="Старт онлайн (Pre-A1)",
            can="узнаёт на слух слова по картинкам, повторяет короткие фразы, поёт песенки, реагирует на простые команды",
            focus="слух, первые слова через игру и движение, привычка к уроку у экрана",
            home="5–10 минут: песня или мультфильм и пара слов в течение дня",
            risk="перегрузить «учёбой»: письмо и правила в этом возрасте отбивают интерес",
            tip="садитесь рядом на первых уроках, но не подсказывайте — педагогу важно слышать ребёнка"),
    6: dict(ry="лет", school="подготовительная группа", step="My Level 1 (Pre-A1)",
            can="называет цвета, животных, игрушки, считает до 10, отвечает одним словом или короткой фразой",
            focus="звуки и буквы через фонику, первые фразы о себе, готовность к чтению",
            home="10 минут: карточки и одна короткая песня",
            risk="учить буквы «по-русски» — потом трудно перейти к правильному чтению",
            tip="хвалите за попытку сказать фразу целиком, а не за правильность каждого слова"),
    7: dict(ry="лет", school="1 класс, в большинстве школ английского ещё нет", step="My Level 1 (Pre-A1 → A1)",
            can="знает буквы, читает простые слова по фонике, рассказывает о себе 2–3 фразами",
            focus="чтение по Read with Richie, первые предложения, опережение школьной программы 2 класса",
            home="10–15 минут: чтение пары строк вслух и слова",
            risk="ждать до 2 класса: в школе на английский всего 2 урока в неделю, и ребёнок начнёт с нуля вместе со всеми",
            tip="год до школьного английского — лучшее время, чтобы прийти во 2 класс уверенным"),
    8: dict(ry="лет", school="2 класс, первый год школьного английского", step="My Level 1–2 (A1)",
            can="читает короткие тексты, говорит о семье, школе, любимых вещах, понимает простые вопросы",
            focus="чтение с Richie's Adventures, словарь и первая грамматика, поддержка школьного Spotlight 2",
            home="15 минут: слова, чтение, задание к уроку",
            risk="школьный темп быстрый: если не понял алфавит и чтение в начале года, пробел растёт к весне",
            tip='сравнивайте школьные темы с <a href="/spotlight-2-klass">программой Spotlight 2</a> и спрашивайте педагога, что подтянуть'),
    9: dict(ry="лет", school="3 класс", step="My Level 2–3 (A1)",
            can="отвечает фразами, читает тексты на полстраницы, пишет короткие предложения",
            focus="грамматика без зубрёжки (to be, Present Simple), лексика по Move It 1, уверенное чтение",
            home="15 минут: чтение, слова, устный ответ на вопрос дня",
            risk="перейти на перевод каждого слова: ребёнок перестаёт понимать текст целиком",
            tip='держите связь со школой — <a href="/spotlight-3-klass">Spotlight 3</a> и наши уроки должны помогать друг другу'),
    10: dict(ry="лет", school="4 класс", step="My Level 3–4 (A1 → A2)",
             can="рассказывает о дне, хобби, планах, понимает адаптированные тексты, пишет 5–6 предложений",
             focus="тексты и грамматика по Move It 2, подготовка к переходу в 5 класс и к Get Involved",
             home="15–20 минут: чтение, письмо, слова",
             risk="в 5 классе программа резко усложняется — пробелы 4 класса становятся двойками",
             tip='загляните в <a href="/spotlight-4-klass">программу Spotlight 4</a> и закройте пробелы до лета'),
    11: dict(ry="лет", school="5 класс", step="My Level 4 или Get Involved A1+",
             can="говорит связно на знакомые темы, читает адаптированные книги, пишет короткое письмо",
             focus="переход на Get Involved: больше говорения, грамматика 5 класса, словарь для школы и ВПР",
             home="20 минут: чтение, письмо, устная практика",
             risk="подростковое «не хочу» — помогает формат, где ребёнок много говорит, а не только пишет",
             tip='сверьтесь с <a href="/spotlight-5-klass">Spotlight 5</a>: наши группы закрывают школьные темы на опережение'),
    12: dict(ry="лет", school="6 класс", step="Get Involved A2",
             can="поддерживает разговор, понимает видео для подростков с субтитрами, пишет письмо другу",
             focus="говорение и аудирование, система времён, письмо — фундамент под ОГЭ",
             home="20 минут: видео, слова, письменное задание",
             risk="откладывать до 9 класса: к ОГЭ без базы A2 приходят с паникой",
             tip='база к ОГЭ закладывается в 6–7 классе — посмотрите, <a href="/blog-kogda-nachinat-gotovitsya-k-oge">когда начинать готовиться</a>'),
}
ONLINE_ALIASES = ["onlajn-anglijskij-dlya-detej-%d-let" % n for n in AGE]


def age_word(n):
    return "лет"


def online_page(n):
    a = AGE[n]
    others = " · ".join('<a href="/onlajn-anglijskij-dlya-detej-%d-let">%d лет</a>' % (k, k) for k in AGE if k != n)
    body = [
        ("html", CSS + '<div class="fxb-answer"><p><b>Онлайн-английский для ребёнка %d лет</b> — это живой урок с педагогом в мини-группе '
                 'до 7 детей, 2 раза в неделю по 60 минут. Подходящая ступень в Фоксинбурге — <b>%s</b>. '
                 'Заниматься можно из любого города России.</p></div>' % (n, a["step"])),
        ("h2", "Что обычно умеет ребёнок в %d лет" % n),
        ("p", "Ориентир для этого возраста — %s: %s. Уровень у всех разный, поэтому группу подбираем по диагностике, а не по возрасту." % (a["school"], a["can"])),
        ("h2", "На чём сосредоточен онлайн-урок"),
        ("p", a["focus"][0].upper() + a["focus"][1:] + "."),
        ("html", tbl(["Параметр", "Как у нас"], [
            ("Ступень", a["step"]), ("Формат", "Живой урок в Zoom, педагог видит и слышит каждого"),
            ("Группа", "До 7 детей одного уровня"), ("Ритм", "2 раза в неделю по 60 минут"),
            ("Стоимость", "9 000 ₽ в месяц; диагностика бесплатно"), ("Дома", a["home"]),
        ])),
        ("h2", "Частая ошибка родителей"),
        ("p", a["risk"][0].upper() + a["risk"][1:] + "."),
        ("h2", "Совет"),
        ("p", a["tip"][0].upper() + a["tip"][1:] + "."),
        ("h2", "Что нужно для онлайн-занятий"),
        ("ul", ["компьютер или планшет с камерой и микрофоном (телефон — неудобно, мало видно доску);",
                "наушники, если дома шумно;", "тихий угол и стабильный интернет;",
                "в %d лет %s." % (n, "взрослый рядом на первых занятиях" if n <= 6 else "ребёнок обычно подключается сам")]),
        ("p", 'Другие возрасты: %s. Все программы — на странице <a href="/online-zanyatiya">онлайн-занятий</a>.' % others),
        ("html", CTA_ONLINE),
    ]
    faq = [("С какого возраста можно заниматься английским онлайн?",
            "С 5 лет — если урок живой, с педагогом и короткими сменами заданий. Запись уроков для этого возраста почти бесполезна."),
           ("Какая программа подходит ребёнку %d лет?" % n, "%s. Точную ступень определяем на бесплатной диагностике." % a["step"]),
           ("Сколько стоит онлайн-английский для ребёнка %d лет?" % n, "9 000 ₽ в месяц за 8 занятий по 60 минут в мини-группе до 7 детей. Доступен налоговый вычет 13%.")]
    return {"feed_alias": "blog", "feed_label": "Блог", "type": "article",
            "alias": "onlajn-anglijskij-dlya-detej-%d-let" % n,
            "title": "Онлайн-английский для ребёнка %d лет: программа, формат, цена" % n,
            "description": "Английский онлайн для детей %d лет из любого города: живой урок с педагогом, мини-группа до 7 детей, %s. Что умеет ребёнок в %d лет и как заниматься." % (n, a["step"], n),
            "category": "Онлайн", "date": DATE, "reading_time": "4 минуты чтения", "hero_grad": GRAD_ONLINE,
            "body": body, "faq": faq,
            "related": [("Онлайн-занятия", "/online-zanyatiya"), ("Онлайн-английский с 5 лет", "/blog-onlajn-anglijskij-dlya-detej-s-5-let"),
                        ("Бесплатная диагностика", "/diagnostika")]}


POSTS = [P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11]
ALIASES = [p["alias"] for p in POSTS] + ONLINE_ALIASES


def register(PAGES):
    added = []
    online = [online_page(n) for n in AGE]
    for p in POSTS + online:
        fname = "page_" + p["alias"].replace("-", "_") + ".html"
        PAGES[fname] = p
        added.append(fname)
    blog = PAGES.get("page_blog.html")
    if blog and isinstance(blog.get("articles"), list):
        have = {x.get("alias") for x in blog["articles"]}
        blog["articles"][:0] = [p for p in POSTS + online if p["alias"] not in have]
    # ссылки с онлайн-страницы на возрастные страницы
    oz = PAGES.get("page_online_zanyatiya.html")
    if oz is not None:
        links = " · ".join('<a href="/onlajn-anglijskij-dlya-detej-%d-let">%d лет</a>' % (k, k) for k in AGE)
        sec = ('<section class="fxb-section"><div class="fxb-wrap"><div class="fxb-article-body">'
               "<h2>Онлайн-английский по возрасту</h2><p>Что умеет ребёнок, какая ступень подходит и как заниматься дома: %s.</p>"
               "</div></div></section>" % links)
        ex = oz.get("extra_sections")
        if isinstance(ex, list) and sec not in ex:
            ex.append(sec)
        elif ex is None:
            oz["extra_sections"] = [sec]
    return len(added)
