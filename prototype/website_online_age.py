"""Age landing page design draft, to be reviewed after the hub visual pilot."""
from website_online_hub import CSS, esc, action, trial_action, heading

AGE_COPY = {
    "5–6 лет": (
        ("Сначала слух и игра", "Карточки, движения и первые фразы помогают ребёнку привыкнуть к английской речи, даже если он ещё не читает."),
        ("Живой педагог", "Педагог видит ребёнка и часто меняет задания. Это не запись урока и не приложение, в котором малыш остаётся один."),
        ("Готовность к онлайн", "Бесплатная диагностика покажет, готов ли ребёнок к формату. Если пока рано, скажем честно; в Долгопрудном есть очные группы."),
    ),
    "7–10 лет": (
        ("Чтение и речь", "Программа My Level 1–4: ребёнок постепенно учится читать, понимать грамматику и говорить фразами."),
        ("Подбор по знаниям", "Класс в школе и уровень английского могут различаться. Методист определит подходящую ступень на бесплатной диагностике."),
        ("Активный урок", "Школьник читает, отвечает, играет с карточками и пишет на общей доске. Родители получают видео-отчёты."),
    ),
    "11–14 лет": (
        ("Уверенность в речи", "В мини-группе до 7 человек каждый успевает говорить; подросток получает практику без страха ошибиться."),
        ("Переход к Get Involved", "После My Level 4 ученик переходит на подростковую линейку. Точную ступень определяем на диагностике."),
        ("Подготовка к ОГЭ", "Экзаменационную подготовку ведём отдельно, индивидуально, по формату ОГЭ."),
    ),
    "15–17 лет": (
        ("Обсуждения и тексты", "На старших ступенях Get Involved ученики объясняют, спорят и развивают устную и письменную речь."),
        ("Маршрут до B2", "Методист смотрит речь и понимание на слух, помогает подобрать ступень B1, B1+ или B2."),
        ("ОГЭ и ЕГЭ отдельно", "Подготовка к экзаменам идёт индивидуально, по их формату и критериям."),
    ),
}
AGE_CSS = """<style>
#fxb-page.foxi-age-v2 .fh-proof-grid{grid-template-columns:repeat(3,minmax(0,1fr))}
#fxb-page.foxi-age-v2 .fh-age-levels{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
#fxb-page.foxi-age-v2 .fh-age-levels .fh-level{padding:20px;background:#fff}
#fxb-page.foxi-age-v2 .fh-age-levels .fh-level strong{font-size:18px}
#fxb-page.foxi-age-v2 .fh-age-videos{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
#fxb-page.foxi-age-v2 .fh-age-videos a{display:grid;grid-template-columns:120px minmax(0,1fr);gap:14px;align-items:center;padding:10px;border:1px solid var(--fh-line);border-radius:14px;text-decoration:none;color:var(--fh-ink);background:#fff}
#fxb-page.foxi-age-v2 .fh-age-videos img{width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:9px}
#fxb-page.foxi-age-v2 .fh-age-videos span{font-size:14px;font-weight:650;line-height:1.45}
#fxb-page.foxi-age-v2 .fh-age-videos a:hover{border-color:#bba4d3}
@media(max-width:760px){#fxb-page.foxi-age-v2 .fh-proof-grid{grid-template-columns:1fr}}
@media(max-width:660px){#fxb-page.foxi-age-v2 .fh-age-levels,#fxb-page.foxi-age-v2 .fh-age-videos{grid-template-columns:1fr}#fxb-page.foxi-age-v2 .fh-age-videos a{grid-template-columns:100px minmax(0,1fr)}}
</style>"""


def render(a, all_ages, steps, vs, schema_blocks, how):
    age = a["range"]
    copy = AGE_COPY[age]
    slug = a["slug"]
    card_rows = "".join(f'<article class="fh-proof"><span class="fh-proof-tag">{i:02d} / программа</span><h3>{esc(t)}</h3><p>{esc(p)}</p></article>'
                        for i,(t,p) in enumerate(copy,1))
    levels = "".join(f'<div class="fh-level"><strong>{esc(steps[k][0])}</strong><small>{esc(steps[k][1])}</small><p>{esc(steps[k][2])}</p></div>'
                     for k in a["steps"])
    videos = "".join(
        f'<a href="/{esc(v["alias"])}"><img src="/media/{esc(v["it"]["poster"])}" alt="" loading="lazy" decoding="async"><span>{esc(v["title"])}</span></a>'
        for v in vs[:4]
    )
    lesson_steps = "".join(f'<li><span class="fh-step-number">{i:02d}</span><div><strong>{esc(t)}</strong><p>{esc(p)}</p></div></li>' for i,(t,p) in enumerate(how,1))
    faq = "".join(f'<details class="fh-detail"><summary>{esc(q)}</summary><div class="fh-detail-body"><p>{esc(ans)}</p></div></details>' for q,ans in a["faq"])
    age_links = "".join(f'<li><a href="/{esc(x["slug"])}">{esc(x["range"])}</a></li>' for x in all_ages if x["slug"] != slug)
    links = [("/online-zanyatiya","Все программы онлайн"),("/diagnostika","Бесплатная диагностика"),("/video","Видео с занятий"),("/kursy-anglijskogo-dlya-detej","Курсы английского для детей")]
    links += a.get("extra_links",[])
    links += [("/onlajn-anglijskij-dlya-detej-%d-let"%n, "Английский онлайн в %d лет"%n) for n in a["years"]]
    links.append(a["local"])
    useful = "".join(f'<a href="{esc(u)}">{esc(t)} <span aria-hidden="true">→</span></a>' for u,t in links)
    return '<div id="fxb-page" class="foxi-hub-v2 foxi-age-v2">'+CSS+AGE_CSS+f'''<main class="fh">
<section class="fh-hero" id="fh-hero"><div class="fh-wrap">
<nav class="fh-crumbs" aria-label="Навигация по разделам"><a href="/">Главная</a><span aria-hidden="true">/</span><a href="/online-zanyatiya">Онлайн-школа</a><span aria-hidden="true">/</span><span>{esc(age)}</span></nav>
<div class="fh-hero-grid"><div><span class="fh-label">Онлайн из любого города</span><h1>{esc(a["h1"])}</h1><p class="fh-lead">{esc(a["lead"])}</p>
<div class="fh-facts"><div class="fh-fact"><strong>До 7</strong><span>детей в группе</span></div><div class="fh-fact"><strong>2 × 60</strong><span>минут в неделю</span></div><div class="fh-fact"><strong>9 000 ₽</strong><span>в месяц, группа</span></div></div>
<div class="fh-actions">{trial_action("Первый экран: "+age)}{action("Бесплатная диагностика","Онлайн "+age+": диагностика",False,"Первый экран: "+age)}</div><p class="fh-note">Первый пробный онлайн-урок бесплатный. Время согласует администратор.</p></div>
<figure class="fh-hero-art"><img src="/article-images/online/{esc(a["art"])}.webp" alt="Иллюстрация: домашний учебный уголок для онлайн-уроков английского" fetchpriority="high" decoding="async"><figcaption>Живое обучение с педагогом Фоксинбурга.</figcaption></figure></div></div></section>
<section class="fh-section"><div class="fh-wrap">{heading("По возрасту","Как мы учим в "+age)}<div class="fh-proof-grid">{card_rows}</div></div></section>
<section class="fh-section fh-tinted" id="program"><div class="fh-wrap">{heading("Программа","Подходящие ступени","Точный уровень определит методист, а не только возраст ребёнка.")}<div class="fh-age-levels">{levels}</div><p class="fh-note">Диагностика с методистом бесплатная.</p></div></section>
<section class="fh-section"><div class="fh-wrap fh-lesson"><figure class="fh-media-art"><img src="/article-images/online/how.webp" alt="Иллюстрация: ноутбук и карточки для онлайн-урока" loading="lazy" decoding="async"></figure><div>{heading("Формат занятия","Как проходит урок","60 минут вживую, педагог и небольшая группа.")}<ol class="fh-lesson-list">{lesson_steps}</ol></div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Живые уроки","Так проходят занятия","Фрагменты реальных онлайн-занятий нашей школы.")}<div class="fh-age-videos">{videos}</div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Первый шаг","Как начать заниматься онлайн")}<ol class="fh-start-grid"><li class="fh-start-card"><span class="fh-step-number">01</span><h3>Оставьте заявку</h3><p>Администратор уточнит город и удобное время.</p></li><li class="fh-start-card"><span class="fh-step-number">02</span><h3>Определим уровень</h3><p>На бесплатной диагностике методист подберёт программу.</p></li><li class="fh-start-card"><span class="fh-step-number">03</span><h3>Попробуйте урок</h3><p>Первый онлайн-урок бесплатный, продолжение — по вашему решению.</p></li></ol></div></section>
<section class="fh-section"><div class="fh-wrap">{heading("FAQ","Частые вопросы")}<div class="fh-faq">{faq}</div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Другие программы","Английский по возрасту")}<ul class="fh-pills">{age_links}</ul><div style="height:24px" aria-hidden="true"></div><div class="fh-useful">{useful}</div></div></section>
<section class="fh-final" id="fxb-cta"><div class="fh-wrap fh-final-layout"><div><h2>Начните с первого бесплатного онлайн-урока</h2><p>Познакомьтесь с педагогом и форматами занятий без оплаты при подаче заявки.</p></div><div class="fh-actions">{trial_action("Финальный блок: "+age)}<a class="fh-contact" href="https://max.ru/id611904726658_bot" target="_blank" rel="noopener">Написать в Max</a></div></div></section>
</main></div>''' + "".join(schema_blocks)
