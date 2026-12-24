"""Contextual, fixed links from measured parent resources to online programmes.

No new pages, prices, tracking, form fields, or external services.
Age bands are navigational guidance, not automatic placement.
"""
PAGES = {
    "blog-vpr-po-anglijskomu-4-klass": (
        '<h2>Если база заметно слабее программы</h2>',
        '<p data-seo-online="vpr-4">Если вы живёте не в Долгопрудном, а ребёнку нужно укрепить не только формат ВПР, но и общий английский, '
        'посмотрите <a href="/onlajn-anglijskij-7-10-let">онлайн-программу для детей 7–10 лет</a>. '
        'На бесплатной диагностике методист поможет определить реальный уровень, а не только школьный класс.</p>'),
    "blog-present-simple-detyam": (
        '<h2>Как это выглядит у нас на занятиях</h2>',
        '<p data-seo-online="present-simple">Если ребёнок знает правило, но всё ещё путает формы в речи, '
        'ему может помочь регулярная практика с педагогом. Из любого города доступны '
        '<a href="/onlajn-anglijskij-7-10-let">онлайн-занятия для 7–10 лет</a> и '
        '<a href="/onlajn-anglijskij-11-14-let">онлайн-занятия для 11–14 лет</a>; программу подбираем по уровню на бесплатной диагностике.</p>'),
    "spotlight-5-klass": (
        '<h2 class="fxb-h2">Все модули учебника — <span class="fxb-accent">по порядку</span></h2>',
        '<p class="fxb-lead" data-seo-online="spotlight-5">Если вы из другого города и хотите дополнительно укрепить общий английский, '
        'помимо повторения Spotlight, сравните наши программы '
        '<a href="/onlajn-anglijskij-7-10-let">для 7–10 лет</a> и '
        '<a href="/onlajn-anglijskij-11-14-let">для 11–14 лет онлайн</a>. '
        'Это отдельные программы; методист поможет подобрать подходящий уровень.</p>'),
    "blog-kak-prohodit-urok-onlajn": (
        '<h2>Роль родителя</h2>',
        '<p data-seo-online="lesson">Перед выбором группы полезно посмотреть задачи по возрасту: '
        '<a href="/onlajn-anglijskij-5-6-let">5–6 лет</a>, <a href="/onlajn-anglijskij-7-10-let">7–10 лет</a>, '
        '<a href="/onlajn-anglijskij-11-14-let">11–14 лет</a> или <a href="/onlajn-anglijskij-15-17-let">15–17 лет</a>. '
        'После этого на бесплатной диагностике методист определит уровень и поможет выбрать ступень.</p>'),
    "online-zanyatiya": (
        '<p class="fxo-sub">Для каждого возраста своя программа. Точную ступень назовёт методист на бесплатной диагностике.</p>',
        '<p class="fxo-sub" data-seo-online="hub">Хотите начать из другого города? Выберите возраст и согласуйте время. '
        'Для школьников от 9–10 лет есть <a href="/test-uroven">бесплатный онлайн-тест по английскому</a>. '
        'Он не заменяет диагностику с методистом.</p>'),
}

# Parent guides already contain suitable programme links. Reuse them;
# don't add another advertising block or change forms, URLs, or CRM routing.
PARENT_LINKS = {
    "blog-present-simple-dlya-roditelej": (
        ('<a class="fh-button fh-button-primary" href="/online-zanyatiya">Посмотреть онлайн-программы</a>',
         '<a class="fh-button fh-button-primary" data-seo-online="parent-present-hero" href="/online-zanyatiya">Посмотреть онлайн-программы</a>'),
        ('<a href="/online-zanyatiya">Английский онлайн — по всей России <span aria-hidden="true">→</span></a>',
         '<a data-seo-online="parent-present-related" href="/online-zanyatiya">Английский онлайн — по всей России <span aria-hidden="true">→</span></a>'),
        ('<h2>Попробуйте живой онлайн-урок бесплатно</h2><p>Если нужно определить уровень ребёнка, методист поможет подобрать программу на бесплатной диагностике.</p>',
         '<h2>Первый онлайн-урок бесплатно</h2><p>Выберите программу по возрасту ребёнка. Если не знаете, с чего начать, приходите на бесплатную диагностику с методистом.</p>'),
        ('<a class="fh-button fh-button-primary" href="/online-zanyatiya">Узнать об онлайн-занятиях</a>',
         '<a class="fh-button fh-button-primary" data-seo-online="parent-present-final" href="/online-zanyatiya">Программы и бесплатный урок</a>'),
    ),
    "blog-domashka-po-anglijskomu-roditel-bez-yazyka": (
        ('<a href="/online-zanyatiya">Английский онлайн — по всей России</a>',
         '<a data-seo-online="parent-homework-related" href="/online-zanyatiya">Онлайн-занятия: первый урок бесплатно</a>'),
    ),
}

# Further parent resources. Keep the original destinations and layout.
def _article_links(key, description):
    return (
        ('<a class="fh-button fh-button-primary" href="/online-zanyatiya">Посмотреть онлайн-программы</a>',
         '<a class="fh-button fh-button-primary" data-seo-online="parent-' + key + '-hero" href="/online-zanyatiya">Посмотреть онлайн-программы</a>'),
        ('<a href="/online-zanyatiya">Английский онлайн — по всей России <span aria-hidden="true">→</span></a>',
         '<a data-seo-online="parent-' + key + '-related" href="/online-zanyatiya">Английский онлайн — по всей России <span aria-hidden="true">→</span></a>'),
        ('<h2>Попробуйте живой онлайн-урок бесплатно</h2><p>Если нужно определить уровень ребёнка, методист поможет подобрать программу на бесплатной диагностике.</p>',
         '<h2>Первый онлайн-урок бесплатно</h2><p>' + description + '</p>'),
        ('<a class="fh-button fh-button-primary" href="/online-zanyatiya">Узнать об онлайн-занятиях</a>',
         '<a class="fh-button fh-button-primary" data-seo-online="parent-' + key + '-final" href="/online-zanyatiya">Программы и бесплатный урок</a>'),
    )

PARENT_LINKS.update({
    "blog-frazy-na-anglijskom-dlya-detej": _article_links("phrases",
        "Хотите, чтобы ребёнок начал использовать знакомые фразы в разговоре? Посмотрите онлайн-программы по возрасту. Если не уверены в уровне, приходите на бесплатную диагностику."),
    "blog-transkripciya-dlya-detej": _article_links("sounds",
        "Если ребёнок путается при чтении английских слов, познакомьтесь с онлайн-программами. На бесплатной диагностике педагог поможет определить, с чего начать."),
})

# The test is also used by adults and children. Keep its result and diagnostic
# action intact. This is a separate optional link for parents in the existing
# result link row, not a form, gate or transmission of the test score.
TEST_LINKS = (
    ('<a href="/online-zanyatiya">онлайн-занятия</a> с той же методикой.',
     '<a data-seo-online="test-article-online" href="/online-zanyatiya">онлайн-занятия для детей</a> с той же методикой.'),
    ('+ l.links.map(function(ln){ return \'<a href="\' + ln[0] + \'">\' + ln[1] + \'</a>\'; }).join(\'\')\n      + \'</div>\'',
     '+ l.links.map(function(ln){ return \'<a href="\' + ln[0] + \'">\' + ln[1] + \'</a>\'; }).join(\'\')\n      + \'<a data-seo-online="test-result-online" href="/online-zanyatiya">Родителям: первый онлайн-урок бесплатно</a>\'\n      + \'</div>\''),
)

def _reuse_parent_links(alias, content):
    for old, new in (TEST_LINKS if alias == "test-uroven" else PARENT_LINKS[alias]):
        if content.count(new) == 1 and old not in content:
            continue
        if new in content or content.count(old) != 1:
            raise ValueError(f"Reviewed parent CTA changed: {alias}; check before building")
        content = content.replace(old, new, 1)
    return content

def inject(alias, content):
    if alias in PARENT_LINKS or alias == "test-uroven":
        return _reuse_parent_links(alias, content)
    if alias not in PAGES:
        return content
    anchor, addition = PAGES[alias]
    if addition in content:
        if content.count(addition) != 1:
            raise ValueError(f"Duplicate online programme link: {alias}")
        return content
    if content.count(anchor) != 1:
        raise ValueError(f"Online programme link anchor changed for {alias}; review before building")
    return content.replace(anchor, anchor + "\n" + addition, 1)
