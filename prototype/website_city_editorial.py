"""Online regional landing redesign: no local branch claims; preserve real media, lead routing and schema."""
import json,re
from website_online_hub import CSS,esc,heading,action,trial_action,MODAL
GENITIVE={"moskva":"Москвы","sankt-peterburg":"Санкт-Петербурга","novosibirsk":"Новосибирска","ekaterinburg":"Екатеринбурга","kazan":"Казани","nizhnij-novgorod":"Нижнего Новгорода","chelyabinsk":"Челябинска","samara":"Самары","omsk":"Омска","rostov-na-donu":"Ростова-на-Дону"}
CITY_CSS="""<style>
#fxb-page.foxi-city-v2 .fh-city-time{display:grid;gap:14px;padding:26px;border:1px solid #ded2e7;border-radius:20px;background:white}
#fxb-page.foxi-city-v2 .fh-city-time h2{font-size:24px}
#fxb-page.foxi-city-v2 .fh-city-time-row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
#fxb-page.foxi-city-v2 .fh-city-time-cell{padding:16px 12px;background:#f5f1fa;border-radius:12px;display:grid;gap:4px}
#fxb-page.foxi-city-v2 .fh-city-time-cell strong{font-size:clamp(22px,4vw,36px);color:#302040}
#fxb-page.foxi-city-v2 .fh-city-team{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
#fxb-page.foxi-city-v2 .fh-city-teacher{display:grid;grid-template-rows:auto 1fr;border:1px solid #e6dfeb;border-radius:16px;overflow:hidden;background:#fff}
#fxb-page.foxi-city-v2 .fh-city-teacher img{display:block;aspect-ratio:4/3;width:100%;height:auto;object-fit:cover;object-position:50% 30%}
#fxb-page.foxi-city-v2 .fh-city-teacher-content{padding:16px;display:flex;flex-direction:column;gap:8px}
#fxb-page.foxi-city-v2 .fh-city-teacher-content h3{font-size:20px}
#fxb-page.foxi-city-v2 .fh-city-teacher-links{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}
#fxb-page.foxi-city-v2 .fh-city-teacher-links a{font-size:13px;line-height:1.3;font-weight:700;min-height:44px;display:inline-flex;align-items:center;padding:8px 10px;border:1px solid #e1d5e9;border-radius:8px;text-decoration:none}
#fxb-page.foxi-city-v2 .fh-city-stills{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
#fxb-page.foxi-city-v2 .fh-city-stills img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:12px}
@media(max-width:950px){#fxb-page.foxi-city-v2 .fh-city-team{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:660px){#fxb-page.foxi-city-v2 .fh-city-team{grid-template-columns:1fr}#fxb-page.foxi-city-v2 .fh-city-teacher{grid-template-columns:110px 1fr;grid-template-rows:auto}#fxb-page.foxi-city-v2 .fh-city-teacher img{width:110px;height:100%;aspect-ratio:auto;min-height:146px}#fxb-page.foxi-city-v2 .fh-city-teacher-content{padding:12px}#fxb-page.foxi-city-v2 .fh-city-teacher-content h3{font-size:17px}}
</style>"""

def render(legacy,slug,prep,name,shift):
    if 'foxi-city-v2' in legacy:return legacy
    if legacy.count(MODAL)!=1:raise ValueError("Expected one geo modal")
    old,modal=legacy.split(MODAL)
    gen=GENITIVE[slug]
    schemas=re.findall(r'<script type="application/ld\+json">.*?</script>',old,re.S)
    if len(schemas)!=4:raise ValueError(f"Expected 4 geo schemas {slug}")
    schemas=[s.replace("из "+prep,"из "+gen).replace("Английский онлайн в "+name+" —","Английский онлайн в "+prep+" —").replace("Онлайн в "+name+"\"", "Онлайн в "+prep+"\"") for s in schemas]
    faq_data=next(json.loads(re.search(r'>(.*)</script>',s,re.S).group(1)) for s in schemas if '"FAQPage"' in s)
    faq="".join(f'<details class="fh-detail"><summary>{esc(x["name"])}</summary><div class="fh-detail-body"><p>{esc(x["acceptedAnswer"]["text"])}</p></div></details>' for x in faq_data["mainEntity"])
    team=re.search(r'<section id="fxb-team">(.*?)</section>',old,re.S)
    if not team:raise ValueError("Missing existing teacher section")
    teachers=[]
    for card in re.findall(r'<article class="fxb-card">(.*?)</article>',team.group(1),re.S):
        photo=re.search(r'background-image:url\((/team-media/[^)]+)\)',card).group(1)
        teacher=re.search(r'<h3>(.*?)</h3>',card,re.S).group(1)
        bio=re.search(r'<p>(.*?)</p>',card,re.S).group(1)
        buttons=re.findall(r'<button[^>]*data-video="([^"]+)"[^>]*>(.*?)</button>',card,re.S)
        videos="".join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(re.sub(r"<[^>]+>","",t).strip())} ↗</a>' for u,t in buttons)
        teachers.append(f'<article class="fh-city-teacher"><img src="{esc(photo)}" alt="{esc(teacher)}" loading="lazy" decoding="async"><div class="fh-city-teacher-content"><span class="fh-proof-tag">Педагог</span><h3>{teacher}</h3><p>{bio}</p><div class="fh-city-teacher-links">{videos}</div></div></article>')
    if len(teachers)!=6:raise ValueError(f"Unexpected teacher count {slug}: {len(teachers)}")
    stills=re.search(r'<div class="fxb-lm-grid">(.*?)</div>',old,re.S)
    clip=re.search(r'(<video\b.*?</video>)<p>(.*?)</p>',old,re.S)
    if not stills or not clip:raise ValueError("Missing original media")
    video,caption=clip.groups();caption=caption.replace('<small>','<br><small>')
    programs=[("Английский для детей с 5 лет","/online-zanyatiya"),("Английский для взрослых","/anglijskij-dlya-vzroslyh"),("Немецкий","/nemeckij-yazyk"),("Китайский","/kitajskij-yazyk"),("Испанский","/ispanskij-yazyk"),("Русский как иностранный","/russkij-kak-inostrannyj"),("Подготовка к школе","/preparation")]
    links="".join(f'<a href="{esc(u)}">{esc(t)} <span aria-hidden="true">→</span></a>' for t,u in programs)
    subj=f"Запись онлайн из {name} (geo-страница)"  # exact existing routing subject
    timing=f"В {prep} московское время." if shift==0 else f"В {prep} на {shift} ч. больше, чем в Москве."
    return '<div id="fxb-page" class="foxi-hub-v2 foxi-city-v2">'+CSS+CITY_CSS+f'''<main class="fh">
<section class="fh-hero" id="fh-hero"><div class="fh-wrap"><nav class="fh-crumbs" aria-label="Навигация"><a href="https://dymova-english.ru/">Главная</a><span aria-hidden="true">/</span><span>Онлайн · {esc(name)}</span></nav><div class="fh-hero-grid"><div><span class="fh-label">Языковая школа · онлайн</span><h1>Английский онлайн <span>в {esc(prep)}</span></h1><p class="fh-lead">Для детей от 5 лет и взрослых. Живые уроки с педагогом Фоксинбурга в Zoom, без поездок в филиал.</p><div class="fh-facts"><div class="fh-fact"><strong>До 7</strong><span>учеников в группе</span></div><div class="fh-fact"><strong>2 × 60</strong><span>минут в неделю</span></div><div class="fh-fact"><strong>9 000 ₽</strong><span>в месяц, группа</span></div></div><div class="fh-actions">{trial_action("Онлайн в регионе")}{action("Бесплатная диагностика",subj,False,"Блок героя")}</div><p class="fh-note">Первый пробный онлайн-урок бесплатный. Время согласует администратор.</p><p class="fh-note"><a href="#fxb-program">Подробнее о программе ↓</a></p></div><aside class="fh-city-time"><span class="fh-proof-tag">Удобство расписания</span><h2>Ваше местное время</h2><p>{esc(timing)} При записи учитываем часовой пояс.</p><div class="fh-city-time-row"><div class="fh-city-time-cell"><span>Москва</span><strong>15:00</strong></div><div class="fh-city-time-cell"><span>{esc(name)}</span><strong>{15+shift:02d}:00</strong></div></div><p class="fh-note">Пример пересчёта времени, не расписание конкретной группы.</p></aside></div></div></section>
<section class="fh-section" id="fxb-program"><div class="fh-wrap">{heading("Формат урока","Живое обучение из любого города")}<div class="fh-proof-grid"><article class="fh-proof"><span class="fh-proof-tag">Zoom</span><h3>Живая практика</h3><p>Педагог видит и слышит каждого, даёт задания на доске и исправляет речь.</p></article><article class="fh-proof"><span class="fh-proof-tag">До 7 учеников</span><h3>Небольшая группа</h3><p>Подбираем по уровню, чтобы каждый успевал говорить.</p></article><article class="fh-proof"><span class="fh-proof-tag">60 минут</span><h3>Удобный ритм</h3><p>Два урока в неделю и короткие домашние задания в любое удобное время.</p></article><article class="fh-proof"><span class="fh-proof-tag">С 5 лет</span><h3>Лицензия и опыт</h3><p>Опыт в образовании с 2020 года. У школы образовательная лицензия.</p></article></div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Программы","Что можно изучать онлайн")}<div class="fh-useful">{links}</div></div></section>
<section class="fh-section" id="fxb-team"><div class="fh-wrap">{heading("Педагоги","Познакомьтесь с преподавателями","Команда мини-групп и индивидуальных занятий.")}<div class="fh-city-team">{"".join(teachers)}</div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Стоимость","Цены без наценки за город")}<div class="fh-price-grid"><article class="fh-price fh-price-prime"><h3>Английский в группе</h3><strong class="fh-price-number">9 000 ₽ <small>/мес</small></strong><p>2 занятия в неделю по 60 минут, до 7 человек.</p></article><article class="fh-price"><h3>Индивидуально</h3><strong class="fh-price-number">2 500 ₽ <small>/час</small></strong><p>Личная программа и гибкий график.</p></article><article class="fh-price"><h3>Первый пробный онлайн</h3><strong class="fh-price-number">0 ₽</strong><p>Знакомство с педагогом, подбор формата.</p></article></div><div class="fh-free-box"><div><h3>Диагностика — бесплатно</h3><p>20–30 минут: определим уровень и подберём группу. Доступна оплата материнским капиталом и налоговый вычет 13%.</p></div><a class="fh-button fh-button-secondary" href="/diagnostika">Подробнее о диагностике</a></div></div></section>
<section class="fh-section"><div class="fh-wrap">{heading("Наши занятия","Посмотрите фрагмент настоящего урока")}<div class="fh-video-grid"><figure class="fh-video-main">{video}<figcaption>{caption}</figcaption></figure><div><div class="fh-city-stills">{stills.group(1)}</div><p class="fh-note"><a href="/video">Все видео с уроков школы →</a></p></div></div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Вопросы и ответы","Частые вопросы")}<div class="fh-faq">{faq}</div></div></section>
<section class="fh-final" id="fxb-cta"><div class="fh-wrap fh-final-layout"><div><h2>Попробуйте живой онлайн-урок бесплатно</h2><p>Определим уровень и подберём подходящую программу с учётом вашего часового пояса.</p></div><div class="fh-actions">{trial_action("Финальный блок")}{action("Бесплатная диагностика",subj,False,"Финальный блок")}<a class="fh-contact" href="https://max.ru/id611904726658_bot" target="_blank" rel="noopener">Написать в Max</a></div></div></section></main></div>'''+''.join(schemas)+MODAL+modal
