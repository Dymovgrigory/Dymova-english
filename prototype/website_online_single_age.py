"""Editorial single-age article, retaining existing verified facts, schema, media and modal."""
import re
from website_online_hub import CSS, esc, action, trial_action, heading, MODAL

SINGLE_CSS = """<style>
#fxb-page.foxi-single-age-v2 .fh-single-facts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
#fxb-page.foxi-single-age-v2 .fh-single-facts .fh-proof{background:#fff}
#fxb-page.foxi-single-age-v2 .fh-single-setup{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;list-style:none}
#fxb-page.foxi-single-age-v2 .fh-single-setup li{border:1px solid var(--fh-line);border-radius:12px;padding:14px 16px;background:#fff}
#fxb-page.foxi-single-age-v2 .fh-single-video-stills{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:14px}
#fxb-page.foxi-single-age-v2 .fh-single-video-stills img{width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:12px}
@media(max-width:660px){#fxb-page.foxi-single-age-v2 .fh-single-facts,#fxb-page.foxi-single-age-v2 .fh-single-setup{grid-template-columns:1fr}}
</style>"""

def cap(text):
    return text[:1].upper()+text[1:]

def render(legacy,n,a,article):
    if 'foxi-single-age-v2' in legacy:
        return legacy
    if legacy.count(MODAL)!=1:
        raise ValueError("Expected one application modal")
    old,modal=legacy.split(MODAL)
    schemas=re.findall(r'<script type="application/ld\+json">.*?</script>',old,re.S)
    if len(schemas)!=4:
        raise ValueError(f"Expected four original schema blocks, got {len(schemas)}")
    media=re.search(r'<div class="fxb-lm"><h2>.*?</div><script type="application/ld\+json">',old,re.S)
    if not media:
        raise ValueError("Missing original media block")
    media=media.group()
    stills=re.search(r'<div class="fxb-lm-grid">(.*?)</div>',media,re.S)
    clip=re.search(r'<video\b.*?</video><p>(.*?)</p>',media,re.S)
    if not stills or not clip:
        raise ValueError("Missing original media assets")
    video=re.search(r'<video\b.*?</video>',media,re.S).group()
    caption=clip.group(1).replace('<small>','<br><small>')
    art="age56b" if n<=6 else "age710" if n<=10 else "age1114"
    others="".join(f'<li><a href="/onlajn-anglijskij-dlya-detej-{k}-let">{k} лет</a></li>' for k in range(5,13) if k!=n)
    related="".join(f'<a href="{esc(link)}">{esc(label)} <span aria-hidden="true">→</span></a>' for label,link in article["related"])
    faq="".join(f'<details class="fh-detail"><summary>{esc(q)}</summary><div class="fh-detail-body"><p>{esc(ans)}</p></div></details>' for q,ans in article["faq"])
    # Existing data's tip optionally includes only its original school-program link.
    tip=cap(a["tip"])
    if "<" in tip and not re.fullmatch(r'[^<>]*<a href="/[a-z0-9-]+">[^<>]+</a>[^<>]*',tip):
        raise ValueError("Unexpected age tip markup")
    setup=["Компьютер или планшет с камерой и микрофоном: на телефоне хуже видно доску.","Наушники, если дома шумно.","Тихий угол и стабильный интернет.",f"В {n} лет "+("взрослый рядом на первых занятиях." if n<=6 else "ребёнок обычно подключается сам.")]
    setup_html="".join(f'<li>{esc(t)}</li>' for t in setup)
    return '<div id="fxb-page" class="foxi-hub-v2 foxi-single-age-v2">'+CSS+SINGLE_CSS+f'''<main class="fh">
<section class="fh-hero" id="fh-hero"><div class="fh-wrap">
<nav class="fh-crumbs" aria-label="Навигация"><a href="/">Главная</a><span aria-hidden="true">/</span><a href="/blog">Блог</a><span aria-hidden="true">/</span><span>{n} лет</span></nav>
<div class="fh-hero-grid"><div><span class="fh-label">Онлайн из любого города · {n} лет</span><h1>{esc(article["title"])}</h1><p class="fh-lead">Живые уроки в Zoom. Ориентир по программе — {esc(a["step"])}. Точную ступень определит методист на бесплатной диагностике.</p>
<div class="fh-facts"><div class="fh-fact"><strong>До 7</strong><span>детей в группе</span></div><div class="fh-fact"><strong>2 × 60</strong><span>минут в неделю</span></div><div class="fh-fact"><strong>9 000 ₽</strong><span>в месяц, группа</span></div></div>
<div class="fh-actions">{trial_action("Онлайн по возрасту: первый экран")}{action("Бесплатная диагностика","Бесплатная диагностика",False,"Блог")}</div><p class="fh-note">Первый пробный онлайн-урок бесплатный. Время и формат согласует администратор.</p></div>
<figure class="fh-hero-art"><img src="/article-images/online/{art}.webp" alt="Иллюстрация: учебный уголок для онлайн-занятий" fetchpriority="high" decoding="async"><figcaption>Живое обучение с педагогом Фоксинбурга.</figcaption></figure></div></div></section>
<section class="fh-section"><div class="fh-wrap">{heading("Что важно в этом возрасте","Учебный маршрут в "+str(n)+" лет","Уровень у всех разный: ориентируемся на знания, а не только возраст.")}<div class="fh-proof-grid">
<article class="fh-proof"><span class="fh-proof-tag">Ориентир · {esc(a["school"])}</span><h3>Что ребёнок уже умеет</h3><p>{esc(cap(a["can"]))}.</p></article>
<article class="fh-proof"><span class="fh-proof-tag">Урок с педагогом</span><h3>На чём сосредоточимся</h3><p>{esc(cap(a["focus"]))}.</p></article>
<article class="fh-proof"><span class="fh-proof-tag">Следующий шаг</span><h3>Ступень программы</h3><p>{esc(a["step"])}. Подберём по результатам диагностики.</p></article>
<article class="fh-proof"><span class="fh-proof-tag">Дома</span><h3>Короткая практика</h3><p>{esc(cap(a["home"]))}.</p></article></div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Родителям","Как помочь ребёнку")}<div class="fh-single-facts"><article class="fh-proof"><span class="fh-proof-tag">Частая ошибка</span><h3>Чего лучше избегать</h3><p>{esc(cap(a["risk"]))}.</p></article><article class="fh-proof"><span class="fh-proof-tag">Полезный совет</span><h3>Что поддержит интерес</h3><p>{tip}.</p></article></div></div></section>
<section class="fh-section"><div class="fh-wrap">{heading("Настоящий урок","Посмотрите, как мы учим")}<div class="fh-video-grid"><figure class="fh-video-main">{video}<figcaption>{caption}</figcaption></figure><div><div class="fh-single-video-stills">{stills.group(1)}</div><p class="fh-note"><a href="/video">Все видео с уроков школы →</a></p></div></div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Подготовка","Что нужно для онлайн-занятий")}<ul class="fh-single-setup">{setup_html}</ul></div></section>
<section class="fh-section"><div class="fh-wrap">{heading("Вопросы и ответы","Частые вопросы")}<div class="fh-faq">{faq}</div><p class="fh-note">Лицензия Л035-01255-50/01387611; доступен налоговый вычет. Диагностика занимает 20–30 минут.</p></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Другие программы","Английский по возрасту")}<ul class="fh-pills">{others}</ul><div class="fh-useful" style="margin-top:24px">{related}</div></div></section>
<section class="fh-final" id="fxb-cta"><div class="fh-wrap fh-final-layout"><div><h2>Начните с первого бесплатного онлайн-урока</h2><p>Методист определит уровень, администратор согласует удобное время и формат.</p></div><div class="fh-actions">{trial_action("Онлайн по возрасту: финальный блок")}<a class="fh-contact" href="https://max.ru/id611904726658_bot" target="_blank" rel="noopener">Написать в Max</a></div></div></section>
</main></div>'''+''.join(schemas)+MODAL+modal
