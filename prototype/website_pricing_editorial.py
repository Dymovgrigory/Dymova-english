"""Editorial pricing page, preserving every existing product price, benefit, link and modal."""
import re
from website_online_hub import CSS,esc,heading,action,MODAL

PRICE_CSS="""<style>
#fxb-page.foxi-pricing-v2 .fh-pricing-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
#fxb-page.foxi-pricing-v2 .fh-pricing-grid.fh-pricing-grid-four{grid-template-columns:repeat(2,minmax(0,1fr))}
#fxb-page.foxi-pricing-v2 .fh-payment-grid>.fh-proof:last-child:nth-child(odd){grid-column:1/-1}
#fxb-page.foxi-pricing-v2 .fh-pricing-grid .fh-price{display:flex;flex-direction:column;gap:12px}
#fxb-page.foxi-pricing-v2 .fh-pricing-grid .fh-price h3{font-size:17px;margin:0}
#fxb-page.foxi-pricing-v2 .fh-pricing-grid .fh-price-links{margin-top:auto;padding-top:10px;border-top:1px solid #e6e0eb;font-weight:700}
#fxb-page.foxi-pricing-v2 .fh-pricing-grid .fh-price-links a{text-decoration:underline;text-underline-offset:3px}
#fxb-page.foxi-pricing-v2 .fh-pricing-menu{display:flex;flex-wrap:wrap;gap:8px;list-style:none}
#fxb-page.foxi-pricing-v2 .fh-pricing-menu a{display:block;border:1px solid #ded2e7;padding:11px 14px;border-radius:10px;font-weight:700;text-decoration:none;background:#fff}
#fxb-page.foxi-pricing-v2 .fh-pricing-summary{display:grid;gap:12px;padding:24px;border:1px solid #ded2e7;border-radius:20px;background:#fff}#fxb-page.foxi-pricing-v2 .fh-pricing-summary h2{font-size:22px}#fxb-page.foxi-pricing-v2 .fh-pricing-summary .fh-price-number{font-size:clamp(27px,3vw,40px)}#fxb-page.foxi-pricing-v2 .fh-pricing-summary-row{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:5px;border-top:1px solid #e6e0eb;padding-top:13px}
@media(max-width:950px){#fxb-page.foxi-pricing-v2 .fh-pricing-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:660px){#fxb-page.foxi-pricing-v2 .fh-pricing-grid,#fxb-page.foxi-pricing-v2 .fh-pricing-grid.fh-pricing-grid-four{grid-template-columns:1fr}}
</style>"""

def _body(tag,html,pattern):
    m=re.search(pattern,html,re.S)
    if not m:raise ValueError("Missing pricing field "+tag)
    return m.group(1)

def render(legacy):
    # The My Level textbook sets are purchased separately; leave other courses
    # and included materials as before. Also correct already-editorial sources.
    legacy = legacy.replace(
        "Учебники и материалы входят в стоимость, отдельно покупать ничего не надо.",
        "Учебные материалы входят в стоимость, за исключением комплектов учебников My Level: их приобретают отдельно.",
    ).replace("<h3>Материалы включены</h3>", "<h3>Учебные материалы</h3>").replace(
        ">Без доплат</span><h2>Что входит в стоимость",
        ">Условия</span><h2>Что входит в стоимость",
    )
    if "foxi-pricing-v2" in legacy:return legacy
    if legacy.count(MODAL)!=1:raise ValueError("Expected a single pricing modal")
    old,modal=legacy.split(MODAL)
    blocks=re.findall(r'<section\b.*?</section>',old,re.S)
    if len(blocks)!=8:raise ValueError("Expected eight original pricing sections")
    anchors=['fxb-prices','exams','languages','summer']
    links=[('Дети',anchors[0]),('Экзамены и взрослые',anchors[1]),('Языки и школа',anchors[2]),('Летние программы',anchors[3])]
    nav=''.join(f'<li><a href="#{key}">{esc(name)}</a></li>' for name,key in links)
    sections=[]
    for i,block in enumerate(blocks[1:5]):
        title=_body('heading',block,r'<h2 class="fxb-h2">(.*?)</h2>')
        label=_body('kicker',block,r'<span class="fxb-kicker"><span class="fxb-dot"></span>(.*?)</span>')
        lead=re.search(r'<p class="fxb-lead">(.*?)</p>',block,re.S)
        cards=re.findall(r'<article class="fxb-price-card[^"]*">(.*?)</article>',block,re.S)
        if len(cards)!=[3,4,4,4][i]:raise ValueError(f"Unexpected pricing card count {i}: {len(cards)}")
        items=[]
        for j,card in enumerate(cards):
            name=_body('card title',card,r'<span class="fxb-price-tag[^"]*">(.*?)</span>')
            price=_body('price',card,r'<h3>(.*?)</h3>').replace('<span>','<small>').replace('</span>','</small>')
            desc=_body('description',card,r'<p>(.*?)</p>')
            cardlinks=_body('links',card,r'<p class="fxb-tseny-links">(.*?)</p>')
            prime=' fh-price-prime' if i==0 and j==2 else ''
            items.append(f'<article class="fh-price{prime}"><h3>{name}</h3><strong class="fh-price-number">{price}</strong><p>{desc}</p><p class="fh-price-links">{cardlinks}</p></article>')
        sections.append(f'<section class="fh-section{" fh-tinted" if i%2 else ""}" id="{anchors[i]}"><div class="fh-wrap">{heading(label,title,lead.group(1) if lead else "")}<div class="fh-pricing-grid{" fh-pricing-grid-four" if len(cards)==4 else ""}">{"".join(items)}</div></div></section>')
    benefits=[]
    for card in re.findall(r'<article class="fxb-card">(.*?)</article>',blocks[5],re.S):
        benefits.append(f'<article class="fh-proof"><h3>{_body("benefit",card,r"<h3>(.*?)</h3>")}</h3><p>{_body("benefit description",card,r"<p>(.*?)</p>")}</p></article>')
    assert len(benefits)==4
    payments=[]
    for title,desc in re.findall(r'</svg></div><b>(.*?)</b><span>(.*?)</span></div>',blocks[6],re.S):
        payments.append(f'<article class="fh-proof"><h3>{title}</h3><p>{desc}</p></article>')
    assert len(payments)==7
    # The exact trial prices and distinct online/onsite offers are placed where they can be seen first.
    primary=action("Записаться на бесплатную диагностику","Бесплатная диагностика",True,"Блок героя")
    return '<div id="fxb-page" class="foxi-hub-v2 foxi-pricing-v2">'+CSS+PRICE_CSS+f'''<main class="fh"><section class="fh-hero"><div class="fh-wrap"><div class="fh-hero-grid"><div><span class="fh-label">Все программы · Фоксинбург</span><h1>Цены на занятия <span>без скрытых доплат</span></h1><p class="fh-lead">Выберите программу и формат. Можно платить ежемесячно или за учебный год со скидкой. Диагностика уровня бесплатна.</p><div class="fh-facts"><div class="fh-fact"><strong>0 ₽</strong><span>диагностика</span></div><div class="fh-fact"><strong>0 ₽</strong><span>первый онлайн-урок</span></div><div class="fh-fact"><strong>1 125 ₽</strong><span>очное пробное</span></div></div><div class="fh-actions">{primary}<a class="fh-button fh-button-secondary" href="#fxb-prices">Посмотреть цены</a></div></div><aside class="fh-pricing-summary"><span class="fh-proof-tag">Английский · мини-группа</span><h2>Два способа оплаты</h2><div class="fh-pricing-summary-row"><strong class="fh-price-number">9 000 ₽</strong><span>помесячно</span></div><div class="fh-pricing-summary-row"><strong class="fh-price-number">8 200 ₽</strong><span>в месяц при оплате за учебный год</span></div><p class="fh-note">2 раза в неделю по 60 минут, группа до 7 человек. Цены других программ ниже.</p></aside></div><div style="margin-top:28px"><ul class="fh-pricing-menu">{nav}</ul></div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap"><div class="fh-free-box"><div><h3>Первый пробный онлайн-урок бесплатно</h3><p>Очный пробный урок — 1 125 ₽ (60 минут). Диагностика уровня — бесплатно.</p></div><a class="fh-button fh-button-primary" href="/online-zanyatiya">Узнать об онлайн-занятиях</a></div></div></section>
{"".join(sections)}
<section class="fh-section"><div class="fh-wrap">{heading("Условия","Что входит в стоимость")}<div class="fh-proof-grid">{"".join(benefits)}</div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">{heading("Оплата","Как платить и как сэкономить")}<div class="fh-proof-grid fh-payment-grid">{"".join(payments)}</div></div></section>
<section class="fh-final" id="fxb-cta"><div class="fh-wrap fh-final-layout"><div><h2>Начните с бесплатной диагностики</h2><p>Определим уровень, подберём группу и назовём точную цену.</p></div><div class="fh-actions">{action("Оставить заявку","Цены — диагностика",True,"Финальный блок")}<a class="fh-contact" href="https://max.ru/id611904726658_bot" target="_blank" rel="noopener">Написать в Max</a></div></div></section></main></div>'''+MODAL+modal
