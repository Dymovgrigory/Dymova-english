"""One parent-facing guide: concrete illustrative 60-minute lesson and trial checklist."""
ALIAS = "blog-kak-prohodit-urok-onlajn"
TOC = '<details class="fh-article-toc"><summary>В этой статье</summary><ol>'
ANCHOR = '<span id="read-1" class="fh-reading-anchor" aria-hidden="true"></span>'
OLD_LINK = '<p>Подробнее о формате и уровнях — на странице <a href="/online-zanyatiya">онлайн-занятий английским для детей</a>, там же можно записаться на диагностику.</p>'
PLAN = '''<style>
#fxb-page.foxi-article-v2 #fox-lesson-example .fh-proof h3{margin:0;font-size:20px;line-height:1.25}
#fxb-page.foxi-article-v2 #fox-lesson-example .fh-proof p{margin:0;font-size:15px;line-height:1.55}
#fxb-page.foxi-article-v2 #fox-lesson-example .fh-proof{padding:clamp(20px,3vw,28px);gap:10px}
</style><div id="fox-lesson-example">
<span id="read-plan" class="fh-reading-anchor" aria-hidden="true"></span><h2>Пример урока на 60 минут</h2>
<p>Покажем один возможный сценарий на примере темы «Животные». Педагог распределяет время по уровню и возрасту детей, поэтому план конкретного занятия может отличаться.</p>
<div class="fh-proof-grid">
<div class="fh-proof"><span class="fh-proof-tag">0–10 минут</span><h3>Вспоминаем знакомые слова</h3><p>Дети здороваются и называют знакомых животных по картинкам. Педагог помогает тем, кто пока отвечает одним словом.</p></div>
<div class="fh-proof"><span class="fh-proof-tag">10–25 минут</span><h3>Осваиваем новые выражения</h3><p>Учимся отвечать на вопрос <span lang="en">What can you see?</span> (Что ты видишь?): сначала по образцу, затем с другими картинками.</p></div>
<div class="fh-proof"><span class="fh-proof-tag">25–45 минут</span><h3>Разговариваем и играем</h3><p>Ребёнок выбирает картинки на доске, задаёт одноклассникам вопросы, отвечает своими фразами и применяет новое правило.</p></div>
<div class="fh-proof"><span class="fh-proof-tag">45–60 минут</span><h3>Закрепляем изученное</h3><p>Повторяем фразы без подсказки, разбираем сложные места и обсуждаем, что можно потренировать после урока.</p></div>
</div></div>'''
CHECKLIST = '''<div id="fox-lesson-parent-checklist"><h3>О чём спросить после пробного урока</h3>
<ul><li>Какие задания ребёнок выполнял самостоятельно, а где нужна помощь?</li><li>Какая программа подходит его уровню и что будем изучать дальше?</li><li>Как согласовать расписание и что понадобится для регулярных занятий?</li></ul>
<p>Посмотрите <a href="/online-zanyatiya">онлайн-программы и стоимость</a>. Если хотите увидеть урок своими глазами, <a href="/probnoe-zanyatie">запишитесь на первое бесплатное пробное онлайн-занятие</a>. Пробный урок и диагностика знаний — разные встречи.</p></div>'''
def one(s,a,b):
    if s.count(a)!=1:
        raise ValueError("Online lesson guide source changed")
    return s.replace(a,b,1)
def inject(alias,content):
    if alias!=ALIAS:
        return content
    if content.count(PLAN)==1 and content.count(CHECKLIST)==1 and OLD_LINK not in content:
        return content
    if 'id="fox-lesson-example"' in content or 'id="fox-lesson-parent-checklist"' in content:
        raise ValueError("Partial lesson guide already present")
    content=one(content,TOC,TOC+'<li><a href="#read-plan">Пример урока на 60 минут</a></li>')
    content=one(content,ANCHOR,PLAN+'\n'+ANCHOR)
    return one(content,OLD_LINK,CHECKLIST)
