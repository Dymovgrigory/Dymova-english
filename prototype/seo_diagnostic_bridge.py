"""Keep home/diagnostic form contents out of replay; clarify online entry."""
MAIN_ENROLL = '<form class="fxb-form" id="fxbEnrollForm">'
MAIN_MODAL = '<div class="fxb-modal fxb-zmodal" id="fxb-zayavka-modal"'
MAIN_FORM = '<form class="fxb-zform" id="fxbZform"'
DIAG_FORM = '<form id="fxd-form" novalidate>'
DIAG_ANCHOR = '<p class="fxb-sub">Определим уровень ребёнка, подберём программу и группу, ответим на вопросы. Выберите филиал и удобное время — заявка сразу уходит методисту.</p>'
ONLINE_BRIDGE = ('<p class="fxb-sub" data-seo-online-diagnostic="1">Если вы из другого города и ищете английский онлайн для ребёнка 5–17 лет, '
                 'на странице <a href="/online-zanyatiya">онлайн-программ</a> можно оставить заявку на бесплатную диагностику без выбора очного филиала.</p>')

def _one(html, old, new):
    if html.count(old) != 1:
        raise ValueError("Home/diagnostic form anchor changed")
    return html.replace(old,new,1)

def inject(alias,content):
    if alias=="index":
        content=_one(content,MAIN_ENROLL,'<form class="fxb-form ym-hide-content ym-disable-submit" id="fxbEnrollForm">')
        content=_one(content,MAIN_MODAL,'<div class="fxb-modal fxb-zmodal ym-hide-content" id="fxb-zayavka-modal"')
        content=_one(content,MAIN_FORM,'<form class="fxb-zform ym-disable-submit" id="fxbZform"')
    elif alias=="diagnostika":
        content=_one(content,DIAG_FORM,'<form class="ym-hide-content ym-disable-submit" id="fxd-form" novalidate>')
        content=_one(content,DIAG_ANCHOR,DIAG_ANCHOR+"\n"+ONLINE_BRIDGE)
    return content
