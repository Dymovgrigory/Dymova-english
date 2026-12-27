"""Original OGE speaking practice with an optional local-only timer."""
from html import escape

ORAL = "blog-ustnaya-chast-oge"
PLAN = "blog-onlajn-podgotovka-k-oge-anglijskij"
ANCHOR = "<h2>Типичные ошибки на устной части</h2>"
QUESTIONS = (
    ("What subject do you enjoy most at school?", "I enjoy English most because I like learning how to communicate with people."),
    ("How do you usually spend your time after school?", "I usually finish my homework and then go for a walk with my friends."),
    ("How often do you play sports?", "I play volleyball twice a week."),
    ("Why do teenagers need time for hobbies?", "Hobbies help teenagers relax after school and discover what they are good at."),
    ("What would you recommend to a friend who wants to improve their English?", "I would recommend reading short stories and practising speaking every day."),
    ("Would you prefer to study in a group or alone, and why?", "I would prefer a small group because I could practise speaking with other students."),
)

CSS = """<style>
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-practice{box-sizing:border-box;margin:28px 0;padding:clamp(16px,3vw,28px);border:1px solid #dcd2ea;border-radius:24px;background:linear-gradient(145deg,#fcfaff,#f1ecf8);color:#251c38;box-shadow:0 10px 26px rgba(65,37,97,.08);overflow-wrap:anywhere}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-practice h2{margin:0 0 12px;font-size:clamp(22px,4vw,30px);line-height:1.25}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-practice p{line-height:1.55;margin:8px 0 14px}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-practice [hidden]{display:none!important}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-timer{display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:14px 0}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-timer output{font-variant-numeric:tabular-nums;min-width:72px;font-size:28px;font-weight:800;color:#48266c;text-align:center}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-timer button{font:inherit;font-size:16px;font-weight:700;min-height:44px;border:1px solid #5b3382;border-radius:13px;padding:10px 14px;color:#fff;background:#5b3382;cursor:pointer}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-timer button[data-oge-stop]{color:#48266c;background:#fff}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-timer button:disabled{opacity:.6;cursor:default}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-practice :is(button,summary,a):focus-visible{outline:3px solid #7842af;outline-offset:3px}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-questions{list-style:none;padding:0;margin:14px 0 20px;display:grid;gap:12px}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-question{box-sizing:border-box;min-width:0;margin:0;padding:16px 18px;border:1px solid #e1d7ec;border-radius:16px;background:#fff}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-question .fxb-oge-number{display:block;color:#61418a;font-size:14px;font-weight:700;margin-bottom:7px}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-question p{margin:0 0 10px;font-size:clamp(16px,2.4vw,19px);line-height:1.45;font-weight:600}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-question details{padding:0;margin:0;border:0;background:transparent}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-question summary{cursor:pointer;color:#522982;font-weight:700;line-height:1.4;min-height:44px;padding:10px 0;box-sizing:border-box}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-question details p{font-size:16px;font-weight:400;color:#362b49;margin:8px 0 0}
#fxb-page.fxb-blog-page .fxb-article-body .fxb-oge-practice .fxb-oge-note{color:#514762;font-size:14px;line-height:1.5}
</style>"""

JS = """<script>
(function(){
  "use strict";
  var root=document.querySelector("[data-fxb-oge-practice]");
  if(!root) return;
  var controls=root.querySelector("[data-oge-timer]"), start=root.querySelector("[data-oge-start]"),
      stop=root.querySelector("[data-oge-stop]"), display=root.querySelector("[data-oge-seconds]"),
      status=root.querySelector("[data-oge-status]"), interval=null, deadline=0;
  function clear(){if(interval!==null){clearInterval(interval);interval=null;}}
  function tick(){
    var seconds=Math.max(0,Math.ceil((deadline-Date.now())/1000));
    display.textContent="0:"+String(seconds).padStart(2,"0");
    if(seconds===0){clear();stop.disabled=true;status.textContent="Время вышло. Можно проверить свой ответ.";}
  }
  start.addEventListener("click",function(){
    clear();deadline=Date.now()+40000;stop.disabled=false;
    status.textContent="Таймер запущен. Отвечайте вслух.";tick();interval=setInterval(tick,250);
  });
  stop.addEventListener("click",function(){
    clear();display.textContent="0:40";stop.disabled=true;status.textContent="Таймер остановлен.";
  });
  controls.hidden=false;
})();
</script>"""

def render():
    questions = "".join(
        f'<li class="fxb-oge-question" data-oge-question><span class="fxb-oge-number">Вопрос {i} из 6</span>'
        f'<p lang="en">{escape(question)}</p><details><summary>Показать пример ответа</summary>'
        f'<p lang="en">{escape(answer)}</p></details></li>'
        for i, (question, answer) in enumerate(QUESTIONS, 1)
    )
    return CSS + f'''<section class="fxb-oge-practice ym-hide-content" id="oge-speaking-practice" data-fxb-oge-practice aria-labelledby="oge-speaking-heading">
<h2 id="oge-speaking-heading">Тренировка устной части: шесть вопросов</h2>
<p>Тема: School and free time (учёба и свободное время). Сначала ответьте на вопрос вслух, затем откройте пример и сравните со своим ответом. На реальном ОГЭ по английскому в 2027 году в задании 2 отводится 40 секунд на каждый ответ.</p>
<div class="fxb-oge-timer" data-oge-timer hidden>
<output data-oge-seconds aria-label="Оставшееся время" aria-live="off">0:40</output>
<button type="button" data-oge-start>Начать 40 секунд</button><button type="button" data-oge-stop disabled>Остановить</button>
</div><p role="status" data-oge-status></p>
<ol class="fxb-oge-questions">{questions}</ol>
<p><strong>Проверьте себя:</strong> ответили ли вы на весь вопрос, использовали ли полное предложение и понятно ли выразили свою мысль?</p>
<p class="fxb-oge-note">Вопросы составлены для самостоятельной практики; это не задания ФИПИ и не полный пробный экзамен. На экзамене вопросы звучат в аудиозаписи. Этот тренажёр не включает микрофон, не записывает ответы и не выставляет баллы. <a href="https://fipi.ru/oge/demoversii-specifikacii-kodifikatory">Официальная демоверсия и критерии ФИПИ</a>.</p>
<p>Если хотите разобрать свои ошибки с преподавателем, познакомьтесь с <a href="/oge-anglijskij">программой подготовки к ОГЭ</a>.</p>
</section>''' + JS

PLAN_COPY = (
    ("План на весну и осень", "План подготовки на учебный год", 2),
    ('href="/online-zanyatiya">Посмотреть онлайн-программы</a>', 'href="/oge-anglijskij">Посмотреть программу подготовки к ОГЭ</a>', 1),
    ("Попробуйте живой онлайн-урок бесплатно", "Начните с бесплатной диагностики по ОГЭ", 1),
    ("Если нужно определить уровень ребёнка, методист поможет подобрать программу на бесплатной диагностике.",
     "Проверим знания школьника, определим сложные темы и подскажем, с чего начать подготовку.", 1),
    ('href="/online-zanyatiya">Узнать об онлайн-занятиях</a>', 'href="/diagnostika">Узнать о бесплатной диагностике</a>', 1),
    ("Важно записывать свои ответы и слушать их, чтобы замечать повторяющиеся ошибки.</p>",
     'Важно записывать свои ответы и слушать их, чтобы замечать повторяющиеся ошибки. Попробуйте <a href="/blog-ustnaya-chast-oge#oge-speaking-practice">тренировку с шестью вопросами</a>.</p>', 1),
)

def inject(alias, content):
    if alias == ORAL:
        widget = render()
        if widget in content:
            if content.count(widget) != 1: raise ValueError("Duplicate OGE practice")
            return content
        if content.count(ANCHOR) != 1: raise ValueError("OGE practice anchor changed")
        return content.replace(ANCHOR, widget + "\n" + ANCHOR, 1)
    if alias != PLAN:
        return content
    for old, new, count in PLAN_COPY:
        if content.count(new) == count and old not in content: continue
        if content.count(old) != count or new in content:
            raise ValueError("OGE plan copy anchor changed: " + old)
        content = content.replace(old, new, count)
    return content
