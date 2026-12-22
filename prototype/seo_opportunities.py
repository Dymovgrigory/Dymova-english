"""Measured CTR improvements on five existing public pages.
Static, site-owned copy only: no external data, no dates/offer/pricing changes.
The final site builder injects these additions so regenerated source fragments
stay intact. Each insertion is guarded against changed/duplicate anchors.
"""
PAGES = {
    "blog-vpr-po-anglijskomu-4-klass": (
        '<h2>Примеры заданий в формате ВПР</h2>',
        '<p data-seo-opportunity="vpr-4">Если ребёнок затрудняется с этими тренировочными заданиями, '
        'начните с <a href="/blog-present-simple-detyam">правила и упражнений Present Simple</a>. '
        'Затем можно пройти <a href="/test-uroven">бесплатный онлайн-тест по грамматике и лексике</a>. '
        'Он помогает сориентироваться в базе, но не заменяет тренировку формата ВПР.</p>'),
    "blog-vremena-dlya-shkolnikov": (
        '<h2>Три оси вместо двенадцати времён</h2>',
        '<p data-seo-opportunity="tenses">Начните с трёх примеров: <span lang="en">I read every day</span> '
        '— привычка, <span lang="en">I am reading now</span> — процесс, '
        '<span lang="en">I have read the book</span> — результат к настоящему моменту. '
        'Сравните их с ребёнком, а после разбора попробуйте '
        '<a href="/test-uroven">бесплатный тест по основам английской грамматики</a>. '
        'Он не проверяет разговорную речь и аудирование.</p>'
        '<table data-seo-opportunity-table="tenses"><caption>Три группы времён на примере настоящего времени</caption>'
        '<thead><tr><th scope="col">Группа</th><th scope="col">Когда употреблять</th><th scope="col">Пример</th></tr></thead>'
        '<tbody><tr><th scope="row">Simple</th><td>Факт или привычка</td><td lang="en">I read every day.</td></tr>'
        '<tr><th scope="row">Continuous</th><td>Процесс сейчас</td><td lang="en">I am reading now.</td></tr>'
        '<tr><th scope="row">Perfect</th><td>Результат к настоящему моменту</td><td lang="en">I have read the book.</td></tr>'
        '</tbody></table>'),
    "blog-present-simple-detyam": (
        '<h2>Проверь себя: 6 предложений</h2>',
        '<p data-seo-opportunity="present-simple">Перед упражнением запомните порядок: '
        'в утверждении <span lang="en">she plays</span>, в вопросе '
        '<span lang="en">does she play?</span>, в отрицании '
        '<span lang="en">she doesn\'t play</span>. Если ребёнок путает разные времена, '
        'посмотрите <a href="/blog-vremena-dlya-shkolnikov">схему Simple, Continuous и Perfect</a>.</p>'),
    "blog-transkripciya-dlya-detej": (
        '<h2>Упражнение: прочитайте слова по транскрипции</h2>',
        '<p data-seo-opportunity="phonetics">Сначала найдите знак ударения '
        '<span lang="en-GB-fonipa">[ˈ]</span>, затем прочитайте звуки по очереди. '
        'В нашем словаре по темам можно выбрать знакомые слова '
        'и сравнить написание с транскрипцией. Письменное упражнение не оценивает '
        'качество произношения; его лучше разобрать с педагогом на диагностике.</p>'),
    "spotlight-5-klass": (
        '<h2 class="fxb-h2">Все модули учебника — <span class="fxb-accent">по порядку</span></h2>',
        '<p class="fxb-lead" data-seo-opportunity="spotlight-5">Если ребёнок уже учится по Spotlight 5, '
        'сверьтесь с модулями ниже и определите, в какой теме возникли трудности. '
        'Для самостоятельного повторения есть <a href="/blog-vremena-dlya-shkolnikov">разбор английских времён</a> '
        'и <a href="/test-uroven">онлайн-тест грамматики и лексики</a>. '
        'Подобрать занятия по реальному уровню поможет <a href="/diagnostika">бесплатная диагностика с педагогом</a>.</p>'),
}
def inject(alias, content):
    if alias not in PAGES: return content
    anchor, addition = PAGES[alias]
    if addition in content: return content
    if content.count(anchor) != 1:
        raise ValueError(f"SEO opportunity anchor changed for {alias}; review source before build")
    return content.replace(anchor, anchor + "\n" + addition, 1)
