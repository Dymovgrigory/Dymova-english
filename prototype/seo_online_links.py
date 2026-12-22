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
        '<p class="fxo-sub" data-seo-online="hub">Как начать из другого города: выберите возраст ребёнка, '
        'оставьте заявку на бесплатную диагностику и согласуйте удобное время с методистом. '
        'Если хотите предварительно понять, какие темы знакомы ребёнку, попробуйте '
        '<a href="/test-uroven">бесплатный онлайн-тест по лексике и грамматике</a>; он не заменяет живую диагностику.</p>'),
}

def inject(alias, content):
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
