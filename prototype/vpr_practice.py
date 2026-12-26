"""Original reading and grammar practice on the existing fourth-grade VPR article.

The same questions and answer explanations remain readable without JavaScript.
Interactive answers and scores stay in the page; only the established anonymous
blog_check goals may be reported, after analytics consent.
"""
from html import escape

READING = (
    "Tom is ten. On Saturday he goes to his grandma's house by bus. "
    "He takes a book in his blue bag. Grandma has a small garden. "
    "Tom helps her water the flowers in the morning. "
    "In the afternoon they make sandwiches."
)
# All tasks are original, not taken from an official VPR variant.
QUESTIONS = (
    ("grammar", "Ben and Anna ___ friends.", ("am", "is", "are"), 2,
     "Ben and Anna — это they. С they употребляем are: Ben and Anna are friends."),
    ("grammar", "Mia ___ her homework after school.", ("does", "doing", "do"), 0,
     "Mia — это she. В Present Simple у глагола do форма does: Mia does her homework."),
    ("grammar", "My little brother can ___ very well.", ("swims", "swim", "swimming"), 1,
     "После can глагол употребляется без окончания и без to: can swim."),
    ("grammar", "There are three ___ in the box.", ("penciles", "pencil", "pencils"), 2,
     "Three — три, поэтому нужно множественное число: pencil + s = pencils."),
    ("reading", "When does Tom go to his grandma's house?", ("On Monday.", "On Saturday.", "On Sunday."), 1,
     "В первом абзаце сказано: On Saturday he goes… Значит, в субботу."),
    ("reading", "How does Tom get to his grandma's house?", ("By bus.", "By train.", "On foot."), 0,
     "В тексте есть слова by bus — на автобусе."),
    ("reading", "Where is Tom's book?", ("On the desk.", "In a red box.", "In his blue bag."), 2,
     "He takes a book in his blue bag. Книга лежит в его синей сумке."),
    ("reading", "What do Tom and his grandma do in the afternoon?", ("They read a book.", "They make sandwiches.", "They water the flowers."), 1,
     "In the afternoon they make sandwiches — после полудня они делают бутерброды."),
)

CSS = """<style>
#fxb-page .vpr-practice{box-sizing:border-box;min-width:0;margin:22px 0 34px;padding:clamp(18px,4vw,32px);border:1px solid #dfd1e9;border-radius:24px;color:#302040;background:linear-gradient(145deg,#f6f0fa,#fffdf8)}
#fxb-page .vpr-practice *,#fxb-page .vpr-practice *::before,#fxb-page .vpr-practice *::after{box-sizing:border-box}
#fxb-page .vpr-practice [hidden]{display:none!important}
#fxb-page #vpr-practice{scroll-margin-top:100px}
#fxb-page .vpr-practice .vpr-kicker{font-size:13px;font-weight:750;color:#68408b;letter-spacing:.035em;margin:0 0 6px}
#fxb-page .vpr-practice h3{font-size:clamp(23px,3vw,31px);line-height:1.25;color:#392852;margin:0 0 10px}
#fxb-page .vpr-practice p{font-size:16px;line-height:1.55;margin:0 0 12px}
#fxb-page .vpr-practice fieldset{border:0;padding:0;margin:18px 0;min-width:0}
#fxb-page .vpr-practice legend{font-size:clamp(18px,2.5vw,23px);line-height:1.4;font-weight:750;color:#302040;white-space:normal;overflow-wrap:anywhere;max-width:100%;margin-bottom:12px}
#fxb-page .vpr-practice .vpr-options{display:grid;gap:9px}
#fxb-page .vpr-practice button{min-height:48px;padding:11px 14px;border:1px solid #dacbe5;border-radius:12px;background:#fff;color:#302040;font:inherit;font-weight:650;text-align:left;white-space:normal;overflow-wrap:anywhere;cursor:pointer}
#fxb-page .vpr-practice button:hover:not(:disabled){background:#f9f4fc;border-color:#8351b4}
#fxb-page .vpr-practice button:disabled{opacity:1;cursor:default}
#fxb-page .vpr-practice button.vpr-correct{background:#e8f4eb;color:#245b32;border-color:#39774a}
#fxb-page .vpr-practice button.vpr-incorrect{background:#fff1ed;color:#833c2d;border-color:#b75136}
#fxb-page .vpr-practice :where(button,a,summary,legend,h3):focus-visible{outline:3px solid #7446a0;outline-offset:3px}
#fxb-page .vpr-practice .vpr-progress-row{display:flex;justify-content:space-between;gap:8px 14px;flex-wrap:wrap;font-size:14px;color:#584569;font-weight:700;margin:18px 0 8px}
#fxb-page .vpr-practice progress{width:100%;height:8px;accent-color:#7446a0;display:block}
#fxb-page .vpr-practice .vpr-reading{border:1px solid #dfd1e9;background:#fff;border-radius:14px;padding:clamp(13px,3vw,20px);margin:24px 0 14px;overflow-wrap:anywhere;max-width:100%}
#fxb-page .vpr-practice .vpr-reading p{margin:0}
#fxb-page .vpr-practice .vpr-reading strong{display:block;color:#392852;font-size:15px;margin-bottom:7px}
#fxb-page .vpr-practice details{margin:12px 0;color:#584569}
#fxb-page .vpr-practice summary{min-height:44px;padding:10px 0;font-weight:700;cursor:pointer}
#fxb-page .vpr-practice .vpr-feedback{background:#fff;border-radius:12px;padding:14px 16px;border:1px solid #e4dbea;margin-top:12px;line-height:1.55}
#fxb-page .vpr-practice .vpr-feedback:empty{display:none}
#fxb-page .vpr-practice .vpr-next{background:#63378d;color:#fff;border-color:#63378d;text-align:center;margin-top:14px;min-width:180px}
#fxb-page .vpr-practice .vpr-next:hover:not(:disabled){background:#4d286d;color:#fff}
#fxb-page .vpr-practice .vpr-result{margin:24px 0 10px;border-top:1px solid #e2d8eb;padding-top:20px}
#fxb-page .vpr-practice .vpr-result h3{font-size:clamp(27px,4vw,37px)}
#fxb-page .vpr-practice .vpr-result .vpr-parts{display:grid;gap:5px;margin-bottom:14px;color:#392852;font-weight:650}
#fxb-page .vpr-practice .vpr-cta{border-top:1px solid #dfd1e9;margin-top:20px;padding-top:19px}
#fxb-page .vpr-practice .vpr-cta p{margin-bottom:9px}
#fxb-page .vpr-practice .vpr-actions{display:flex;flex-wrap:wrap;gap:10px;align-items:stretch}
#fxb-page .vpr-practice .vpr-actions>*{flex:1 1 190px;min-width:0}
#fxb-page .vpr-practice .vpr-actions .vpr-link{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:10px 14px;border-radius:12px;background:#63378d;color:#fff;font-weight:750;text-decoration:none;text-align:center;white-space:normal}
#fxb-page .vpr-practice .vpr-actions button{text-align:center}
@media(max-width:480px){#fxb-page .vpr-practice .vpr-next,#fxb-page .vpr-practice .vpr-result button{width:100%}}
</style>"""

SCRIPT = """<script data-vpr-practice-script>
(function () {
  const root = document.querySelector('[data-vpr-practice]');
  if (!root || root.dataset.ready === '1') return;
  const panel = root.querySelector('[data-vpr-panel]');
  const reading = root.querySelector('[data-vpr-reading]');
  const steps = Array.from(root.querySelectorAll('[data-vpr-step]'));
  const fallback = root.querySelector('[data-vpr-fallback]');
  const controls = root.querySelector('[data-vpr-controls]');
  const progress = root.querySelector('progress');
  const counter = root.querySelector('[data-vpr-counter]');
  const part = root.querySelector('[data-vpr-part]');
  const feedback = root.querySelector('[data-vpr-feedback]');
  const next = root.querySelector('[data-vpr-next]');
  const result = root.querySelector('[data-vpr-result]');
  const scoreText = root.querySelector('[data-vpr-score]');
  const grammarText = root.querySelector('[data-vpr-grammar]');
  const readingText = root.querySelector('[data-vpr-reading-score]');
  const restart = root.querySelector('[data-vpr-restart]');
  const cta = root.querySelector('[data-vpr-cta]');
  const diagnosis = root.querySelector('[data-vpr-diagnosis]');
  if (steps.length !== 8 || !panel || !reading || !fallback || !controls ||
      !progress || !counter || !part || !feedback || !next || !result ||
      !scoreText || !grammarText || !readingText || !restart || !cta || !diagnosis) return;
  const items = steps.map(step => ({
    step,
    legend: step.querySelector('legend'),
    options: Array.from(step.querySelectorAll('button')),
    explain: step.querySelector('[data-vpr-explanation]'),
    answer: step.querySelector('[data-vpr-answer]'),
    part: step.dataset.part
  }));
  if (items.some(item => !item.legend || !item.explain || !item.answer ||
      item.options.length !== 3 || item.options.filter(option => option.dataset.correct === 'true').length !== 1 ||
      (item.part !== 'grammar' && item.part !== 'reading'))) return;
  const reported = new Set();
  // Only the existing anonymous blog-check goals, with consent; no answer/score payload.
  function goal(name) {
    try {
      const consent = window.FXBConsent && window.FXBConsent.get();
      if (!reported.has(name) && consent && consent.v === 'accept' && typeof window.ym === 'function') {
        reported.add(name);
        window.ym(109945462, 'reachGoal', name);
      }
    } catch (_) {}
  }
  let index = 0, answered = false, finished = false;
  let scores = {grammar: 0, reading: 0};
  function show(moveFocus) {
    const item = items[index];
    items.forEach((entry, i) => { entry.step.hidden = i !== index; });
    reading.hidden = item.part !== 'reading';
    counter.textContent = 'Задание ' + (index + 1) + ' из ' + items.length;
    part.textContent = item.part === 'grammar' ? 'Грамматика и лексика' : 'Чтение';
    progress.value = index;
    feedback.textContent = '';
    next.hidden = true;
    answered = false;
    if (moveFocus) item.legend.focus();
  }
  function reset(moveFocus) {
    index = 0; answered = false; finished = false;
    scores = {grammar: 0, reading: 0};
    items.forEach(item => {
      item.explain.hidden = true;
      item.options.forEach(option => {
        option.disabled = false;
        option.classList.remove('vpr-correct', 'vpr-incorrect');
      });
    });
    result.hidden = true; panel.hidden = false; controls.hidden = false;
    show(moveFocus);
  }
  items.forEach((item, i) => item.options.forEach(option => {
    option.addEventListener('click', () => {
      if (answered || finished || index !== i) return;
      answered = true;
      goal('blog_check_start');
      const correct = option.dataset.correct === 'true';
      if (correct) scores[item.part]++;
      item.options.forEach(other => {
        other.disabled = true;
        if (other.dataset.correct === 'true') other.classList.add('vpr-correct');
      });
      if (!correct) option.classList.add('vpr-incorrect');
      feedback.textContent = (correct ? 'Верно! ' : 'Пока не совсем. ') + item.answer.textContent;
      progress.value = index + 1;
      next.textContent = index + 1 === items.length ? 'Посмотреть результат' : 'Следующее задание';
      next.hidden = false;
      next.focus();
    });
  }));
  next.addEventListener('click', () => {
    if (!answered || finished) return;
    if (index + 1 < items.length) { index++; show(true); return; }
    finished = true; answered = false;
    panel.hidden = true; controls.hidden = true; result.hidden = false;
    scoreText.textContent = (scores.grammar + scores.reading) + ' из ' + items.length + ' верных ответов';
    grammarText.textContent = 'Грамматика и лексика: ' + scores.grammar + ' из 4';
    readingText.textContent = 'Чтение: ' + scores.reading + ' из 4';
    scoreText.focus();
    goal('blog_check_done');
  });
  cta.addEventListener('click', () => goal('blog_check_cta'));
  diagnosis.addEventListener('click', () => goal('blog_check_cta'));
  restart.addEventListener('click', () => reset(true));
  root.dataset.ready = '1';
  fallback.hidden = true;
  reset(false);
})();
</script>"""

def render():
    markup = []
    for number, (part, prompt, choices, correct, explanation) in enumerate(QUESTIONS, 1):
        if number == 5:
            markup.append(
                '<div class="vpr-reading" data-vpr-reading><strong>Прочитай текст для заданий 5–8</strong>'
                f'<p lang="en">{escape(READING)}</p></div>'
            )
        options = "".join(
            f'<button type="button" lang="en" disabled data-correct="{str(i == correct).lower()}">{escape(choice)}</button>'
            for i, choice in enumerate(choices)
        )
        markup.append(
            f'<fieldset data-vpr-step data-part="{part}"><legend tabindex="-1">{number}. '
            f'<span lang="en">{escape(prompt)}</span></legend><div class="vpr-options">{options}</div>'
            '<details data-vpr-explanation><summary>Посмотреть ответ и объяснение</summary>'
            f'<p data-vpr-answer>{escape(explanation)}</p></details></fieldset>'
        )
    return CSS + '''
<aside class="fxb-chk" id="vpr-practice" aria-labelledby="vpr-practice-heading">
<div class="vpr-practice ym-hide-content" data-vpr-practice>
<p class="vpr-kicker">4 класс · 8 заданий · бесплатно</p>
<h3 id="vpr-practice-heading">Тренажёр по английскому: подготовка к ВПР</h3>
<p>Сначала выбери подходящее слово в четырёх предложениях, затем прочитай текст и ответь ещё на четыре вопроса. Это авторские упражнения Фоксинбурга, не официальный вариант ВПР.</p>
<p data-vpr-fallback>Если кнопки не работают, прочитай варианты, а затем открой ответ и объяснение под заданием.</p>
<div data-vpr-controls hidden><div class="vpr-progress-row"><span data-vpr-counter></span><span data-vpr-part></span></div><progress max="8" value="0" aria-label="Выполненные задания"></progress></div>
<div data-vpr-panel>''' + "".join(markup) + '''
<div class="vpr-feedback" data-vpr-feedback role="status" aria-live="polite"></div>
<button type="button" class="vpr-next" data-vpr-next hidden>Следующее задание</button></div>
<div class="vpr-result" data-vpr-result hidden><h3 data-vpr-score tabindex="-1"></h3>
<div class="vpr-parts"><p data-vpr-grammar></p><p data-vpr-reading-score></p></div>
<p>Этот результат относится только к восьми письменным заданиям. Он не определяет общий уровень английского, не оценивает аудирование и устную речь и не предсказывает отметку за ВПР.</p>
<button type="button" data-vpr-restart>Пройти ещё раз</button></div>
<div class="vpr-cta"><p><strong>Родителям:</strong> хотите разобрать школьные темы с преподавателем? Первый пробный онлайн-урок английского в Фоксинбурге бесплатный.</p>
<div class="vpr-actions"><a class="vpr-link" data-vpr-cta href="/online-zanyatiya">Попробовать онлайн-урок</a>
<button type="button" data-vpr-diagnosis data-fxb-zayavka data-fxb-subject="Онлайн-диагностика" data-fxb-window="Проверка в статье: ВПР 4 класс" aria-haspopup="dialog">Записаться на диагностику</button></div>
<p><a href="/vpr-anglijskij">Как мы готовим к ВПР</a></p></div>
</div></aside>''' + SCRIPT

def enhance(content):
    """Insert before the unchanged paper examples; fail closed if source drifts."""
    anchor = '<p>Ниже — наши тренировочные задания в духе работы (не из официального варианта).'
    if content.count(anchor) != 1:
        raise ValueError("VPR exercise source changed")
    hero = '<a class="fh-button fh-button-secondary" href="#article-reading">Читать статью ↓</a>'
    if content.count(hero) != 1:
        raise ValueError("VPR article navigation changed")
    jump = '<a class="fh-button fh-button-secondary" href="#vpr-practice">Решить 8 заданий ↓</a>'
    return content.replace(hero, hero + jump, 1).replace(anchor, render() + "\n" + anchor, 1)
