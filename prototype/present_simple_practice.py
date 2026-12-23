"""Progressively enhanced Present Simple exercise, rendered on the existing article."""
from html import escape
import re

QUESTIONS = (
    ("My brother ___ TV every evening.", ("watch", "watches", "watchs"), 1,
     "My brother — это he. После watch добавляем -es: watches."),
    ("___ your mum ___ on Saturdays?", ("Does … work", "Do … work", "Does … works"), 0,
     "Your mum — это she, поэтому Does. После does глагол остаётся work."),
    ("We ___ cold milk. (не любим)", ("doesn't like", "don't likes", "don't like"), 2,
     "С we используем don't, после него — глагол like без окончания."),
    ("The baby ___ at night.", ("cries", "crys", "cry"), 0,
     "The baby — это he или she. Согласная + y меняется на -ies: cries."),
    ("He ___ two cats.", ("have", "haves", "has"), 2,
     "У have особая форма после he, she, it: has."),
    ("Tom ___ to school on Sunday. (не ходит)", ("don't go", "doesn't go", "doesn't goes"), 1,
     "Tom — это he. После doesn't глагол go остаётся без окончания."),
)

CSS = """<style>
#fxb-page .ps-practice {border:1px solid #dfd1e9;border-radius:24px;padding:clamp(18px,4vw,34px);background:linear-gradient(145deg,#f7f2fc,#fffaf4);margin:22px 0 30px;color:#302040;box-sizing:border-box}
#fxb-page .ps-practice [hidden]{display:none!important}
#fxb-page .ps-practice .ps-kicker{color:#68408b;font-size:13px;font-weight:750;letter-spacing:.04em;text-transform:uppercase;margin:0 0 8px}
#fxb-page .ps-practice .ps-heading{font-size:clamp(22px,3vw,30px);line-height:1.2;margin:0 0 14px;font-weight:800}
#fxb-page .ps-practice .ps-progress-row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:12px 0 6px;font-size:14px;font-weight:700}
#fxb-page .ps-practice progress{width:100%;height:8px;accent-color:#7446a0;display:block;margin-bottom:24px}
#fxb-page .ps-practice fieldset{min-width:0;border:0;margin:0;padding:0}
#fxb-page .ps-practice legend{font-size:clamp(19px,3vw,26px);font-weight:750;line-height:1.4;margin-bottom:16px;white-space:normal}
#fxb-page .ps-practice .ps-options{display:grid;gap:10px}
#fxb-page .ps-practice button{font:inherit;font-weight:700;text-align:left;border:1px solid #d7c8e4;border-radius:13px;background:#fff;color:#302040;padding:12px 16px;min-height:48px;cursor:pointer;line-height:1.4;overflow-wrap:anywhere}
#fxb-page .ps-practice button:not(:disabled):hover{border-color:#704399;background:#f6effb}
#fxb-page .ps-practice button:focus-visible,#fxb-page .ps-practice a:focus-visible{outline:3px solid #6e2b9b;outline-offset:3px}
#fxb-page .ps-practice button:disabled{opacity:1;cursor:default}
#fxb-page .ps-practice button.ps-correct{background:#e7f5e9;border-color:#347747;color:#205730}
#fxb-page .ps-practice button.ps-incorrect{background:#fff0e8;border-color:#bb6540;color:#803913}
#fxb-page .ps-practice .ps-feedback{background:#fff;border-radius:14px;padding:14px 16px;margin-top:15px;border:1px solid #e3d9ec;min-height:48px}
#fxb-page .ps-practice .ps-feedback:empty{display:none}
#fxb-page .ps-practice .ps-next{margin-top:16px;background:#63378d;color:#fff;border-color:#63378d;text-align:center;min-width:160px}
#fxb-page .ps-practice .ps-next:hover:not(:disabled){background:#4d286d;color:#fff}
#fxb-page .ps-practice .ps-result{display:grid;gap:12px}
#fxb-page .ps-practice .ps-result h3{margin:0;font-size:clamp(25px,4vw,36px)}
#fxb-page .ps-practice .ps-result .ps-link{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:10px 16px;background:#63378d;color:white;border-radius:13px;text-decoration:none;font-weight:750;text-align:center}
#fxb-page .ps-practice .ps-result .ps-actions{display:flex;flex-wrap:wrap;gap:10px}
#fxb-page .ps-practice .ps-result .ps-actions>*{flex:1 1 180px}
@media(max-width:480px){#fxb-page .ps-practice .ps-next{width:100%}}
</style>"""

SCRIPT = """<script>
(function () {
  const root = document.querySelector('[data-ps-practice]');
  if (!root) return;
  const panel = root.querySelector('[data-ps-panel]');
  const steps = Array.from(root.querySelectorAll('[data-ps-step]'));
  const live = root.querySelector('[data-ps-feedback]');
  const progress = root.querySelector('progress');
  const counter = root.querySelector('[data-ps-counter]');
  const next = root.querySelector('[data-ps-next]');
  const result = root.querySelector('[data-ps-result]');
  const scoreText = root.querySelector('[data-ps-score]');
  let index = 0, score = 0, answered = false;
  const reported = new Set();
  // Existing anonymous goals only, after consent; never send an answer or score.
  function goal(name) {
    try {
      const consent = window.FXBConsent && window.FXBConsent.get();
      if (!reported.has(name) && consent && consent.v === 'accept' && typeof window.ym === 'function') {
        reported.add(name);
        window.ym(109945462, 'reachGoal', name);
      }
    } catch (_) {}
  }
  function show(focus) {
    steps.forEach((step, i) => { step.hidden = i !== index; });
    counter.textContent = 'Задание ' + (index + 1) + ' из ' + steps.length;
    progress.value = index;
    live.textContent = '';
    next.hidden = true;
    answered = false;
    if (focus) steps[index].querySelector('legend').focus();
  }
  function reset(focus) {
    score = 0; index = 0;
    steps.forEach(step => step.querySelectorAll('button').forEach(button => {
      button.disabled = false;
      button.classList.remove('ps-correct', 'ps-incorrect');
    }));
    result.hidden = true; panel.hidden = false;
    show(focus);
  }
  steps.forEach((step, i) => step.querySelectorAll('button').forEach(button => {
    button.addEventListener('click', () => {
      if (answered || index !== i) return;
      answered = true;
      goal('blog_check_start');
      const correct = button.dataset.correct === 'true';
      if (correct) score++;
      step.querySelectorAll('button').forEach(option => {
        option.disabled = true;
        if (option.dataset.correct === 'true') option.classList.add('ps-correct');
      });
      if (!correct) button.classList.add('ps-incorrect');
      live.textContent = (correct ? 'Верно! ' : 'Пока не совсем. ') + step.dataset.explanation;
      progress.value = index + 1;
      next.textContent = index + 1 === steps.length ? 'Посмотреть результат' : 'Следующее задание';
      next.hidden = false;
      next.focus();
    });
  }));
  next.addEventListener('click', () => {
    if (!answered) return;
    if (index + 1 < steps.length) { index++; show(true); return; }
    panel.hidden = true; result.hidden = false;
    scoreText.textContent = score + ' из ' + steps.length + ' верных ответов';
    scoreText.focus();
    goal('blog_check_done');
  });
  root.querySelector('.ps-link').addEventListener('click', () => goal('blog_check_cta'));
  root.querySelector('[data-ps-restart]').addEventListener('click', () => reset(true));
  reset(false);
  root.hidden = false;
  const fallback = document.querySelector('[data-ps-fallback]');
  if (fallback) fallback.hidden = true;
})();
</script>"""

def render():
    questions = []
    for n, (prompt, choices, correct, explanation) in enumerate(QUESTIONS):
        options = "".join(f'<button type="button" lang="en" data-correct="{str(i == correct).lower()}">{escape(choice)}</button>' for i, choice in enumerate(choices))
        regex = re.fullmatch(r"(.*?)( \(.*\))?", prompt)
        english, hint = regex.groups()
        legend = f'<span lang="en">{escape(english)}</span>' + (escape(hint) if hint else "")
        questions.append(f'<fieldset data-ps-step data-explanation="{escape(explanation, quote=True)}" hidden><legend tabindex="-1">{legend}</legend><div class="ps-options">{options}</div></fieldset>')
    return CSS + '''<aside class="fxb-chk"><div class="ps-practice ym-hide-content" data-ps-practice hidden>
<p class="ps-kicker">Практика · 3 минуты · без регистрации</p>
<p class="ps-heading">Попробуй сам: выбери правильный ответ</p>
<div data-ps-panel><div class="ps-progress-row"><span data-ps-counter></span><span>Present Simple</span></div><progress max="6" value="0" aria-label="Выполненные задания"></progress>''' + "".join(questions) + '''
<div class="ps-feedback" data-ps-feedback role="status" aria-live="polite"></div><button type="button" class="ps-next" data-ps-next hidden>Следующее задание</button></div>
<div class="ps-result" data-ps-result hidden><h3 data-ps-score tabindex="-1"></h3><p>Это короткая тренировка по одной теме, а не тест общего уровня английского. Хочешь отработать грамматику с учителем? Первый пробный онлайн-урок в Фоксинбурге бесплатный.</p><div class="ps-actions"><a class="ps-link" href="/online-zanyatiya">Попробовать онлайн-урок</a><button type="button" data-ps-restart>Пройти ещё раз</button></div></div></div></aside>''' + SCRIPT

def enhance(body):
    # The exact source exercise remains available when JS is not enabled.
    if body.count('<h2>Проверь себя: 6 предложений</h2>') != 1:
        raise ValueError('Present Simple heading source changed')
    pattern = r'(<p><b>Проверь себя\.</b>.*?</p>\s*<ul>.*?</ul>\s*<p>Ответы:.*?</p>)'
    def replace(match):
        return '<div data-ps-fallback>' + match.group(1) + '</div>' + render()
    out, count = re.subn(pattern, replace, body, flags=re.S)
    if count != 1:
        raise ValueError("Present Simple exercise source changed")
    return out
