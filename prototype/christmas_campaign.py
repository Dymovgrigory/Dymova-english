"""The December 2026 programme and its public website pages."""

from dataclasses import dataclass
from datetime import date
from html import escape


BASE = "/novogodnie-vecherinki"
CAMPAIGN_ROUTES = {
    "all": BASE,
    "santa": f"{BASE}/santa-vs-grinch",
    "reindeer": f"{BASE}/reindeer-party",
    "snowfall": f"{BASE}/posledniy-snegopad",
}
LEGACY_ROUTES = {
    f"{BASE}/{suffix}": CAMPAIGN_ROUTES["santa"]
    for suffix in ("6-8-let", "7-9-let", "9-11-let")
}
STYLE = '<link rel="stylesheet" href="/assets/christmas/campaign.css?v=9">'
SCRIPT = '<script src="/assets/christmas/campaign.js?v=9" defer></script>'
ADDRESS = "Лихачёвский проспект, 76к1"
WEEKDAYS = ("Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье")


@dataclass(frozen=True)
class Session:
    day: int
    time: str
    age: str


@dataclass(frozen=True)
class Programme:
    title: str
    age: str
    price: int
    dates: str
    cover: str
    teaser: str
    intro: str
    details: tuple[tuple[str, str], ...]
    includes: tuple[str, ...]
    scenes: tuple[tuple[str, str, str, str], ...]
    sessions: tuple[Session, ...]


PROGRAMMES = {
    "santa": Programme(
        title="SANTA vs GRINCH", age="6–11", price=3000, dates="18–26 декабря", cover="duel",
        teaser="Командные игры, танцевальная битва и собственный светодиодный светильник.",
        intro="Дед Мороз и Гринч встречаются на одной сцене. У каждой команды свой герой, а у всех ребят одна задача — вернуть празднику свет.",
        details=(
            ("Музыка и командные игры", "Две команды начинают с музыкальных заданий. Ребята слушают, подхватывают общий ритм и выполняют задания вместе со своим героем."),
            ("Танцевальная битва", "У Деда Мороза и Гринча разные танцевальные ходы. Ребята могут повторить их движения и придумать свой ответ для команды."),
            ("Мастерская и дискотека", "Каждый участник сделает новогодний светодиодный светильник и заберёт его домой. В финале обе команды встречаются на дискотеке, а ребята получают секретный подарок от Фоксинбурга."),
        ),
        includes=("Музыкальные задания и командные игры", "Танцевальная битва и дискотека", "Мастерская: светодиодный светильник", "Секретный подарок каждому"),
        scenes=(
            ("faceoff", "faceoff", "SANTA vs GRINCH", "Дед Мороз готов зажечь ёлку, но у Гринча на праздник свои планы. Кто вернёт свет к финалу?"),
            ("town", "town", "На площади погас свет", "Только что на ёлке горели огни. Теперь в снегу блестит тонкий след. Он ведёт к крыше."),
            ("heist", "heist", "На крыше осталась звезда", "Полосатый шарф зацепился за трубу. Под ним лежит звезда, которую Гринч снял с ёлки."),
            ("santa", "santa", "Дед Мороз собирает команду", "По одному след легко потерять. Значит, пора звать ребят и проверить, как хорошо они слышат друг друга."),
            ("team-props", "workshop", "На столе два набора", "Дед Мороз и Гринч готовятся к состязанию. Ребята знакомятся со своими командами и готовятся к первому заданию."),
            ("team-drums", "dance", "У каждой команды свой ритм", "В музыкальных заданиях ребята передают ритм и помогают товарищам подхватить следующий ход."),
            ("dance", "faceoff", "Два прожектора", "На сцене зажигается красный свет, затем зелёный. Танцевальный вызов принят."),
            ("team-steps", "heist", "Первый шаг", "На сцене встречаются два рисунка танца. Ребята запоминают движения, которыми можно ответить соперникам."),
            ("duel", "duel", "Танцевальная битва", "Гринч отвечает на движение Деда Мороза. Теперь очередь ребят придумать, чем удивить соперников."),
            ("workshop", "workshop", "Время зажечь свой свет", "В мастерской светильников каждый сделает свой светильник. Этот огонёк ребёнок заберёт с собой."),
            ("spark-prism", "heist", "Первый огонёк", "У каждого светильника теперь есть свой маленький свет. Самое время вернуться к большой ёлке."),
            ("truce", "truce", "Звезда возвращается", "Дед Мороз и Гринч поднимают её вместе. На ёлке один за другим загораются огни."),
            ("finale", "finale", "Обе команды на танцполе", "В финале — праздничная дискотека и секретный подарок от Фоксинбурга каждому участнику."),
        ),
        sessions=(
            Session(18, "18:30", "6–8"), Session(19, "15:30", "7–9"), Session(19, "17:30", "9–11"),
            Session(25, "18:30", "6–8"), Session(26, "15:30", "7–9"), Session(26, "17:30", "9–11"),
        ),
    ),
    "reindeer": Programme(
        title="Reindeer Party", age="4–6", price=2000, dates="12 декабря · 16:30", cover="reindeer-cover",
        teaser="Сказочный лес с оленёнком Руди, ледяной эксперимент и встреча с Дедом Морозом.",
        intro="Оленёнок Руди заметил, что огоньки на лесной тропе погасли. Чтобы лес снова засиял, ребята пройдут эстафету, заглянут в ледяную лабораторию и сделают собственный светильник.",
        details=(
            ("Звёздная эстафета", "Руди ведёт ребят по лесной тропе. В эстафете нужно действовать сообща, а между испытаниями будет время для танцев и подвижных игр."),
            ("Эксперимент «Замороженные звёзды»", "На столе у Руди лежат звёзды, спрятанные в прозрачном льду. Ребята рассмотрят их вблизи и увидят, как меняется лёд во время опыта."),
            ("Светильник на память", "На мастер-классе каждый ребёнок сделает собственную светодиодную лампу. Готовый светильник отправится домой вместе с ним."),
            ("Встреча с Дедом Морозом", "Дед Мороз заглянет в лес в финале, поздравит ребят с наступающим Новым годом и вручит подарок каждому."),
        ),
        includes=("Звёздная эстафета, танцы и игры", "Эксперимент «Замороженные звёзды»", "Мастер-класс и собственная светодиодная лампа", "Встреча с Дедом Морозом и подарок"),
        scenes=(
            ("reindeer-cover", "faceoff", "Reindeer Party", "У оленёнка Руди погасли все огоньки. Кто поможет ему снова осветить лесную тропу?"),
            ("reindeer-path", "town", "Тропа без огней", "Там, где ещё вчера висели светящиеся звёзды, теперь темно. Руди отправляется дальше и зовёт ребят с собой."),
            ("reindeer-steps", "heist", "Чьи следы на снегу?", "Руди уже впереди. На снегу рядом с отпечатками его копыт видны маленькие следы Фокси. По ним легко отыскать поляну."),
            ("reindeer-relay", "duel", "Звёздная эстафета", "Первые звёзды ждут на поляне. Чтобы пройти эстафету, ребятам пригодятся ловкость и поддержка команды."),
            ("reindeer-pass", "santa", "Передай звезду дальше", "Руди передаёт звезду Фокси. В эстафете важно дождаться своей очереди и помочь следующему участнику."),
            ("reindeer-dance", "dance", "Танцы на поляне", "На поляне становится оживлённее. Руди предлагает передохнуть от поисков, потанцевать и поиграть."),
            ("reindeer-ice", "heist", "Замороженные звёзды", "На столе лежат прозрачные льдинки. Внутри видны звёзды. Ребята рассмотрят их и узнают, что с ними случилось."),
            ("reindeer-thaw", "heist", "Что скрывалось подо льдом", "Лёд меняется прямо на глазах. Можно заглянуть поближе и заметить детали, которые в начале опыта были скрыты."),
            ("reindeer-lamp", "workshop", "Светильник для дома", "В мастерской каждый сделает свою светодиодную лампу. Когда она загорится, частичку этой истории можно будет унести домой."),
            ("reindeer-window", "heist", "В окне появился свет", "На подоконнике светится первая лампа. Теперь из леса снова видно, где ждут гостей."),
            ("reindeer-santa", "santa", "Кто идёт по тропе?", "Между елями появляется Дед Мороз. Он пришёл поздравить ребят с наступающим Новым годом."),
            ("reindeer-gift", "truce", "Сюрприз от Деда Мороза", "Дед Мороз принёс подарки для ребят, которые помогли лесу снова засиять."),
            ("reindeer-finale", "finale", "Лес снова сияет", "На ёлке горят звёзды, рядом лежат подарки. Дед Мороз вручит подарок каждому маленькому гостю."),
        ),
        sessions=(Session(12, "16:30", "4–6"),),
    ),
    "snowfall": Programme(
        title="Последний снегопад", age="10–15", price=3000, dates="19 декабря · 19:30", cover="snowfall-cover",
        teaser="Детективный квест с секретными ролями, поиском улик и праздничным фуршетом.",
        intro="Часы остановились, а Сердце Нового года исчезло. Виновник скрывается среди участников. Чтобы найти его, придётся сопоставить показания и понять, какая улика ведёт к тайнику.",
        details=(
            ("Секретные роли и личные задания", "У каждого участника своя роль и индивидуальное задание. Значимая информация может быть у любого, поэтому в расследовании важно разговаривать друг с другом."),
            ("Улики и показания", "Ребята ищут следы, задают вопросы и сравнивают версии. Если чьи-то слова расходятся с найденной уликой, пора вернуться к этому разговору."),
            ("Шифры и тайник", "Чтобы добраться до разгадки, нужно решить загадки, расшифровать подсказки и найти тайник. Развязка остаётся сюрпризом до финала."),
            ("Подарок и фуршет", "После расследования можно обсудить, какая улика оказалась решающей, и отпраздновать разгадку за фуршетом. Угощение и подарок каждому участнику включены."),
        ),
        includes=("Детективный квест с секретными ролями", "Поиск улик, допросы, загадки и шифры", "Праздничный фуршет", "Подарок каждому участнику"),
        scenes=(
            ("snowfall-cover", "faceoff", "Последний снегопад", "Сердце Нового года пропало. Виновник среди участников, и у каждого может быть своя версия произошедшего."),
            ("snowfall-clock", "town", "Часы остановились", "Праздничные огни погасли. Остановка часов — первая деталь, которую нужно запомнить."),
            ("snowfall-ribbon", "heist", "Пустая подставка", "На месте Сердца осталась только лента. Что её оборвало и кто заметил это раньше остальных?"),
            ("snowfall-role", "santa", "Ваш конверт", "У каждого своя секретная роль и индивидуальное задание. В конверте может оказаться то, чего пока не знает никто другой."),
            ("snowfall-clue", "heist", "Улика под лупой", "Присмотритесь к следам. На первый взгляд они могут показаться неважными, но стоит сверить их с тем, что уже известно."),
            ("snowfall-interview", "workshop", "Показания расходятся", "На допросах ребята уточняют детали и проверяют версии. Иногда важен даже порядок, в котором участники рассказывают о событиях."),
            ("snowfall-notes", "heist", "Сверить детали", "У двух подсказок есть общая деталь. Детективам нужно понять, совпадение это или связь с тайником."),
            ("snowfall-cipher", "heist", "Шифр ведёт дальше", "Отдельные знаки ничего не объясняют. Если сложить их правильно, появится подсказка, где искать тайник."),
            ("snowfall-key", "workshop", "За закрытой дверцей", "Ключ подходит. Осталось открыть тайник и проверить, что именно спрятал виновник."),
            ("snowfall-cache", "truce", "Тайник найден", "Тайник — ещё не вся разгадка. Пора сопоставить улики и понять, кто мог спрятать Сердце Нового года."),
            ("snowfall-heart", "santa", "Огни возвращаются", "Финал расследования покажет, что случилось с Сердцем. Когда оно вернётся на место, Новый год снова сможет наступить."),
            ("snowfall-ticking", "truce", "Снова слышно тиканье", "Стрелки пошли. Участники могут сравнить свои версии с разгадкой и вспомнить, где впервые заметили решающую улику."),
            ("snowfall-finale", "finale", "Дело закрыто", "После квеста — праздничный фуршет, возможность обсудить разгадку и подарок каждому участнику."),
        ),
        sessions=(Session(19, "19:30", "10–15"),),
    ),
}


def price_text(value):
    return f"{value:,}".replace(",", "&nbsp;") + " ₽"


def picture(art, eager=False):
    src = f"/assets/christmas/party-{art}"
    mobile = f'<source media="(max-width: 700px)" srcset="{src}-mobile.webp">'
    loading = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<picture>{mobile}<img {loading} src="{src}.webp" alt=""></picture>'


def session_start(slot):
    return f"2026-12-{slot.day:02d}T{slot.time}:00+03:00"


def programme_cards(exclude=None):
    cards = []
    for key, programme in PROGRAMMES.items():
        if key == exclude:
            continue
        route = CAMPAIGN_ROUTES[key]
        last_start = max(session_start(slot) for slot in programme.sessions)
        cards.append(f'''
    <article class="ny-programme ny-programme--{key}" data-party-program="{key}" data-party-end="{last_start}">
      <div class="ny-programme__art" aria-hidden="true">{picture(programme.cover)}</div>
      <p class="ny-programme__age">{programme.age} лет</p>
      <div class="ny-programme__body">
        <p class="ny-programme__meta"><span>{programme.dates}</span><span>{price_text(programme.price)}</span></p>
        <h3>{programme.title}</h3>
        <p>{programme.teaser}</p>
        <div class="ny-programme__actions">
          <a class="ny-button" href="{route}#booking" data-party-booking-link aria-label="Записаться — {programme.title}">Записаться</a>
          <a class="ny-read" href="{route}" aria-label="Подробнее — {programme.title}">Подробнее <span aria-hidden="true">↗</span></a>
        </div>
      </div>
    </article>''')
    return "".join(cards)


def render_home(template):
    return template.replace("{{tickets}}", programme_cards()) + SCRIPT


def render_hub():
    return f'''
<main class="ny-film ny-film--premiere ny-hub" data-party-film>
  <header class="ny-city ny-city--hub" data-party-stage>
    <nav class="ny-nav" aria-label="Навигация"><a href="/">← Фоксинбург</a></nav>
    <div class="ny-city__art">{picture("town", eager=True)}</div>
    <img class="ny-city__branch" src="/assets/christmas/party-branch.webp" alt="">
    <canvas class="ny-city__snow" aria-hidden="true"></canvas>
    <div class="ny-city__copy">
      <p class="ny-kicker">12–26 декабря · Долгопрудный</p>
      <h1>Новый год<br>в Фоксинбурге</h1>
      <p>В лесу погасли звёзды. На площади объявился Гринч. А из закрытой комнаты исчезло Сердце Нового года. Посмотрите афишу и расписание декабрьских вечеринок.</p>
      <a class="ny-button" href="#programmes">Смотреть афишу <span aria-hidden="true">↓</span></a>
    </div>
  </header>
  <section class="ny-lineup" id="programmes" aria-labelledby="ny-lineup-title">
    <div class="ny-lineup__heading"><h2 id="ny-lineup-title">Выберите приключение</h2><p>Три программы для ребят от 4 до 15 лет</p></div>
    <div class="ny-lineup__grid">{programme_cards()}</div>
    <p class="ny-lineup__place">Место проведения вечеринок<br><strong>{ADDRESS}, Долгопрудный</strong></p>
  </section>
</main>
''' + SCRIPT


def render_scene(programme, scene, index):
    art, camera, title, copy = scene
    heading = "h1" if index == 0 else "h2"
    if index == 0:
        actions = (
            f'<p class="ny-scene__event">{programme.age} лет · {programme.dates}</p>'
            '<div class="ny-scene__actions"><a class="ny-button" href="#booking">Записаться</a>'
            '<a class="ny-read" href="#story-2">Смотреть историю ↓</a></div>'
        )
    elif index == len(programme.scenes) - 1:
        actions = '<div class="ny-scene__actions"><a class="ny-button" href="#programme">Подробности и запись ↓</a></div>'
    else:
        actions = ""
    split = '<span class="ny-faceoff-split" aria-hidden="true"></span>' if art == "faceoff" else ""
    return f'''
    <article class="ny-scene" id="story-{index + 1}" data-party-scene="{art}" data-party-camera="{camera}">
      <figure class="ny-scene__art">{picture(art, eager=index == 0)}{split}</figure>
      <div class="ny-scene__copy"><{heading}>{title}</{heading}><p>{copy}</p>{actions}</div>
    </article>'''


def render_slot(programme, slot):
    weekday = WEEKDAYS[date(2026, 12, slot.day).weekday()]
    subject = f"{programme.title} · {slot.day}.12.2026 · {slot.time} · {slot.age} лет"
    start = session_start(slot)
    return f'''
    <button class="ny-slot" type="button" data-party-slot="{escape(subject)}"
      data-session-start="{start}" data-session-date="{slot.day} декабря, {slot.time}" data-session-price="{programme.price}"
      data-session-title="{escape(programme.title)} · {slot.age} лет" aria-haspopup="dialog">
      <time class="ny-slot__date" datetime="{start}"><strong>{slot.day}</strong> декабря</time>
      <span class="ny-slot__info"><strong>{slot.time} · {slot.age} лет</strong><span>{weekday}</span></span>
      <span class="ny-slot__action">Записаться <b aria-hidden="true">↗</b></span>
    </button>'''


def render_story(route):
    normalized = "/" + route.strip("/")
    if normalized == BASE:
        return render_hub()
    key = next(key for key, path in CAMPAIGN_ROUTES.items() if path == normalized)
    programme = PROGRAMMES[key]
    chapters = "".join(render_scene(programme, scene, index) for index, scene in enumerate(programme.scenes))
    details = "".join(f"<li><h3>{title}</h3><p>{copy}</p></li>" for title, copy in programme.details)
    slots = "".join(render_slot(programme, session) for session in programme.sessions)
    includes = "".join(f"<li>{item}</li>" for item in programme.includes)
    choose = "Выберите сеанс по возрасту ребёнка" if key == "santa" else "Сеанс и запись"
    return f'''
<main class="ny-film ny-film--{key}" data-party-film>
  <nav class="ny-nav" aria-label="Навигация по вечеринке">
    <a href="{BASE}#programmes">← Все вечеринки</a><a href="#programme">Программа</a>
  </nav>
  <section class="ny-story" aria-label="История вечеринки" data-party-story>
    <div class="ny-screen">
      <div class="ny-screen__frames" aria-hidden="true"></div>
      <img class="ny-screen__branch" src="/assets/christmas/party-branch.webp" alt="" loading="lazy">
      <canvas class="ny-screen__snow" aria-hidden="true"></canvas>
      <div class="ny-screen__titles"></div>
      <div class="ny-screen__timeline" aria-hidden="true"><span></span><div class="ny-screen__progress"><i></i></div></div>
    </div>
    <div class="ny-story__chapters">{chapters}</div>
  </section>
  <section class="ny-programme-guide" id="programme" aria-labelledby="ny-guide-title">
    <div class="ny-programme-guide__body">
      <div class="ny-programme-guide__intro"><h2 id="ny-guide-title">Как пройдёт вечеринка</h2><p>{programme.intro}</p></div>
      <ul>{details}</ul>
    </div>
  </section>
  <section class="ny-booking" id="booking" aria-labelledby="ny-booking-title">
    <div class="ny-booking__head"><p class="ny-kicker">Декабрь 2026 · Долгопрудный</p><h2 id="ny-booking-title">Расписание и запись</h2></div>
    <div class="ny-booking__body">
      <div class="ny-booking__sessions">
        <h3>{choose}</h3>
        <p data-party-booking-note>Выберите доступную дату. После заявки администратор свяжется с вами по телефону и подтвердит запись.</p>
        <div class="ny-booking__slots">{slots}</div>
      </div>
      <aside class="ny-pass" aria-label="Цена и программа">
        <div class="ny-pass__price"><strong>{price_text(programme.price)}</strong><span>за ребёнка</span></div>
        <h3>В стоимость входит</h3><ul>{includes}</ul>
        <p class="ny-pass__place"><strong>Место встречи</strong><br>{ADDRESS}, Долгопрудный</p>
      </aside>
    </div>
  </section>
  <section class="ny-lineup" aria-labelledby="ny-lineup-title">
    <div class="ny-lineup__heading"><h2 id="ny-lineup-title">Другие новогодние вечеринки</h2><a class="ny-read" href="{BASE}#programmes">Вся афиша <span aria-hidden="true">↗</span></a></div>
    <div class="ny-lineup__grid ny-lineup__grid--two">{programme_cards(exclude=key)}</div>
  </section>
</main>
''' + SCRIPT


def render_legacy_redirect(target):
    return f'''<!doctype html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta name="robots" content="noindex,follow">
<title>SANTA vs GRINCH — Фоксинбург</title>
<link rel="canonical" href="https://dymova-english.ru{target}">
<meta http-equiv="refresh" content="0;url={target}#booking">
<p>Расписание для всех возрастов теперь на общей странице <a href="{target}#booking">SANTA vs GRINCH</a>.</p></html>'''
