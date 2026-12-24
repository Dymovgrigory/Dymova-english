"""Editorial trial lesson landing. Preserves exact existing schema, modal, links and media."""
import re,json
from website_online_hub import CSS,esc,heading,action,trial_action,MODAL

TRIAL_CSS = """<style>
#fxb-page.foxi-trial-v2 .fh-trial-choice{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
#fxb-page.foxi-trial-v2 .fh-trial-choice .fh-price{display:flex;flex-direction:column;align-items:flex-start}
#fxb-page.foxi-trial-v2 .fh-trial-choice .fh-button{margin-top:auto}
#fxb-page.foxi-trial-v2 .fh-trial-gallery{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
#fxb-page.foxi-trial-v2 .fh-trial-gallery a{display:block;overflow:hidden;border-radius:12px}
#fxb-page.foxi-trial-v2 .fh-trial-gallery img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}
#fxb-page.foxi-trial-v2 .fh-trial-stills{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
#fxb-page.foxi-trial-v2 .fh-trial-stills img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:12px}
#fxb-page.foxi-trial-v2 .fh-video-main video{max-height:420px;object-fit:contain;background:#302040}
@media(max-width:950px){#fxb-page.foxi-trial-v2 .fh-trial-gallery{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:660px){#fxb-page.foxi-trial-v2 .fh-trial-choice{grid-template-columns:1fr}}
</style>"""

def render(legacy):
    if 'foxi-trial-v2' in legacy:return legacy
    if legacy.count(MODAL)!=1:raise ValueError("Unexpected trial modal")
    old,modal=legacy.split(MODAL)
    schemas=re.findall(r'<script type="application/ld\+json">.*?</script>',old,re.S)
    if len(schemas)!=4:raise ValueError("Expected four trial schema blocks")
    faq_data=next(json.loads(re.search(r'>(.*)</script>',s,re.S).group(1)) for s in schemas if '"FAQPage"' in s)
    faq="".join(f'<details class="fh-detail"><summary>{esc(x["name"])}</summary><div class="fh-detail-body"><p>{esc(x["acceptedAnswer"]["text"])}</p></div></details>' for x in faq_data["mainEntity"])
    figures=re.findall(r'<figure data-fxb-lb="([^"]+)"[^>]*>(<img[^>]+>)</figure>',old)
    if len(figures)!=4:raise ValueError(f"Expected 4 gallery photos, got {len(figures)}")
    gallery="".join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{img}</a>' for u,img in figures)
    stills=re.search(r'<div class="fxb-lm-grid">(.*?)</div>',old,re.S)
    clip=re.search(r'(<video\b.*?</video>)<p>(.*?)</p>',old,re.S)
    if not stills or not clip:raise ValueError("Missing original lesson media")
    video,caption=clip.groups();caption=caption.replace('<small>','<br><small>')
    programs=[("Дошкольники","/doshkolniki"),("Младшие школьники","/mladshie-shkolniki"),("Подростки","/podrostki"),("Английский для взрослых","/anglijskij-dlya-vzroslyh"),("Подготовка к школе","/preparation"),("Русский и математика","/russkij-i-matematika"),("ОГЭ","/oge-anglijskij"),("ЕГЭ","/ege-anglijskij"),("Китайский","/kitajskij-yazyk"),("Немецкий","/nemeckij-yazyk"),("Испанский","/ispanskij-yazyk")]
    useful=[("Цены и абонементы","/tseny"),("Индивидуальные занятия","/repetitor"),("Как выбрать курсы","/blog-kak-vybrat-kursy"),("Контакты и адреса","/kontakty"),("Онлайн-занятия для детей","/online-zanyatiya")]
    def links(items):return "".join(f'<a href="{esc(u)}">{esc(t)} <span aria-hidden="true">→</span></a>' for t,u in items)
    steps=[("Знакомство","5–10 минут: педагог выяснит цель и опыт."),("Разминка","Короткая игра помогает включиться в язык."),("Новый материал","Лексика, грамматика или чтение — по уровню."),("Практика","Ребёнок или взрослый уже говорит на английском."),("Итог","Обратная связь, домашнее задание по желанию и план следующих занятий.")]
    step_html="".join(f'<li><span class="fh-step-number">{i:02d}</span><div><strong>{esc(t)}</strong><p>{esc(p)}</p></div></li>' for i,(t,p) in enumerate(steps,1))
    offline=action("Записаться на очное занятие","Запись на пробное занятие",False,"Блок героя")
    return '<div id="fxb-page" class="foxi-hub-v2 foxi-trial-v2">'+CSS+TRIAL_CSS+f'''<main class="fh"><section class="fh-hero"><div class="fh-wrap"><nav class="fh-crumbs" aria-label="Навигация"><a href="https://dymova-english.ru/">Главная</a><span aria-hidden="true">/</span><span>Пробное занятие</span></nav><div class="fh-hero-grid"><div><span class="fh-label">Первый шаг · Фоксинбург</span><h1>Пробное занятие <span>в Фоксинбурге</span></h1><p class="fh-lead">60 минут с педагогом, живая практика и обратная связь. В Долгопрудном очно или онлайн из любого города.</p><div class="fh-facts"><div class="fh-fact"><strong>0 ₽</strong><span>первый онлайн-урок</span></div><div class="fh-fact"><strong>1 125 ₽</strong><span>очное пробное</span></div><div class="fh-fact"><strong>60 мин</strong><span>живого занятия</span></div></div><div class="fh-actions">{trial_action("Первый экран")}{offline}</div><p class="fh-note">Бесплатная диагностика уровня. Пробное занятие не обязывает покупать абонемент.</p><p class="fh-note"><a href="#fxb-program">Как проходит урок ↓</a></p></div><figure class="fh-hero-art"><img src="/article-images/online/hero.webp" alt="Иллюстрация: домашнее место для онлайн-урока" fetchpriority="high" decoding="async"><figcaption>Выберите удобный формат первого занятия.</figcaption></figure></div></div></section>
<section class="fh-section"><div class="fh-wrap">{heading("Выберите формат","Стоимость первого занятия")}<div class="fh-trial-choice"><article class="fh-price fh-price-prime"><span class="fh-proof-tag">Онлайн</span><h3>Первый пробный урок</h3><strong class="fh-price-number">0 ₽</strong><p>60 минут с педагогом. Администратор согласует формат и время.</p>{trial_action("Стоимость первого занятия")}</article><article class="fh-price"><span class="fh-proof-tag">В Долгопрудном</span><h3>Очное пробное занятие</h3><strong class="fh-price-number">1 125 ₽</strong><p>60 минут в мини-группе или индивидуально.</p>{offline}</article></div><div class="fh-free-box"><div><h3>Диагностика уровня бесплатна</h3><p>30 минут с методистом, карта уровня и рекомендации по дальнейшему обучению.</p></div><a class="fh-button fh-button-secondary" href="/diagnostika">Записаться на диагностику</a></div><p class="fh-note">Если решите продолжить: английский в группе 9 000 ₽/мес., индивидуально 2 500 ₽/час. Оплата материнским капиталом и налоговый вычет 13% — подробнее <a href="/tseny">на странице цен</a>.</p></div></section>
<section class="fh-section fh-tinted" id="fxb-program"><div class="fh-wrap fh-lesson"><figure class="fh-media-art"><img src="/article-images/online/how.webp" alt="Иллюстрация: материалы для занятия" loading="lazy" decoding="async"></figure><div>{heading("Живая практика","Как проходит пробный урок")}<ol class="fh-lesson-list">{step_html}</ol><p class="fh-note">Для детей 2–6 лет занятие проходит через игру, песни, движение и карточки.</p></div></div></section>
<section class="fh-section"><div class="fh-wrap">{heading("Настоящие занятия","Загляните к нам на урок")}<div class="fh-video-grid"><figure class="fh-video-main">{video}<figcaption>{caption}</figcaption></figure><div><div class="fh-trial-stills">{stills.group(1)}</div><p class="fh-note"><a href="/video">Все видео с уроков школы →</a></p></div></div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Жизнь школы","Фотографии занятий")}<div class="fh-trial-gallery">{gallery}</div></div></section>
<section class="fh-section"><div class="fh-wrap">{heading("Наши программы","На какие направления можно записаться")}<div class="fh-useful">{links(programs)}</div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Что дальше","От записи до решения")}<ol class="fh-start-grid"><li class="fh-start-card"><span class="fh-step-number">01</span><h3>Оставьте заявку</h3><p>Администратор уточнит возраст, цель и удобное время.</p></li><li class="fh-start-card"><span class="fh-step-number">02</span><h3>Пройдите урок</h3><p>Если уровень неизвестен, перед уроком проведём бесплатную диагностику.</p></li><li class="fh-start-card"><span class="fh-step-number">03</span><h3>Получите рекомендации</h3><p>Педагог расскажет о сильных сторонах и пробелах. Вы сможете спокойно решить, продолжать ли занятия.</p></li></ol><div class="fh-useful" style="margin-top:24px">{links(useful)}</div></div></section>
<section class="fh-section"><div class="fh-wrap">{heading("Вопросы и ответы","Частые вопросы про пробное")}<div class="fh-faq">{faq}</div></div></section>
<section class="fh-final" id="fxb-cta"><div class="fh-wrap fh-final-layout"><div><h2>Начните с пробного занятия</h2><p>Выберите онлайн или очный формат. Получите обратную связь без обязательств.</p></div><div class="fh-actions">{trial_action("Финальный блок")}{action("Записаться очно","Запись на пробное занятие",False,"Финальный блок")}<a class="fh-contact" href="https://max.ru/id611904726658_bot" target="_blank" rel="noopener">Написать в Max</a></div></div></section></main></div>'''+''.join(schemas)+MODAL+modal
