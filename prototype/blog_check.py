"""Блок «Проверка за полминуты» для статей блога.

Почему: по Search Console и Вебмастеру (10.2026) основной поисковый трафик
приходит на информационные статьи («счёт на английском», ВПР 4 класс,
алфавит, транскрипция, Present Simple, критерии ОГЭ) — родители ищут
материал, а не школу. Блок превращает тему статьи в мини-проверку из трёх
вопросов и сразу ведёт к бесплатной онлайн-диагностике.

Заявка — через общую форму сайта ([data-fxb-zayavka], subject
«Онлайн-диагностика»); результат проверки уходит в поле «окно»
(data-fxb-window), страница — автоматически. Цели Метрики:
blog_check_done (пройдена проверка), blog_check_cta (клик по записи).

Без JS квиз скрыт, предложение диагностики видно всегда.
"""
from __future__ import annotations

import html as _html
import json
import re

YM_ID = 109945462

LINK_ONLINE = ("/online-zanyatiya", "Как проходят онлайн-занятия")

PRESENT_SIMPLE_QUESTIONS = [
    {"q": "She ___ English every day.", "options": ["study", "studies", "studys"], "answer": 1,
     "explain": "После she, he, it добавляем -s, а y после согласной превращается в -ies: studies."},
    {"q": "___ you like apples?", "options": ["Do", "Does", "Are"], "answer": 0,
     "explain": "С you вопрос строится через do: Do you like apples?"},
    {"q": "He ___ like milk.", "options": ["don't", "not", "doesn't"], "answer": 2,
     "explain": "С he, she, it отрицание — doesn't, а сам глагол остаётся без -s: He doesn't like milk."},
]

CHECKS: dict[str, dict] = {
    "blog-schot-na-anglijskom": {
        "title": "Три ловушки в английских числах",
        "lead": "Даже дети, которые уверенно считают до ста, спотыкаются именно здесь. Проверьте за полминуты.",
        "questions": [
            {"q": "Как пишется 15?", "options": ["fiveteen", "fifteen", "fivteen"], "answer": 1,
             "explain": "Пять — five, но в 15 и 50 корень меняется: fifteen, fifty."},
            {"q": "thirty — это какое число?", "options": ["30", "13", "3"], "answer": 0,
             "explain": "thirTEEN — 13, THIRty — 30. На слух их различает ударение."},
            {"q": "Как пишется 40?", "options": ["fourty", "fourthy", "forty"], "answer": 2,
             "explain": "four и fourteen пишутся с u, а 40 — без неё: forty."},
        ],
        "link": LINK_ONLINE,
    },
    "blog-vpr-po-anglijskomu-4-klass": {
        "title": "Три задания в духе ВПР за 4 класс",
        "lead": "Грамматика из программы 4 класса, которая встречается в работе. Ответьте вместе с ребёнком.",
        "questions": [
            {"q": "There ___ two cats in the picture.", "options": ["is", "are", "am"], "answer": 1,
             "explain": "Котов двое — множественное число, поэтому there are."},
            {"q": "My sister ___ to school every day.", "options": ["goes", "go", "going"], "answer": 0,
             "explain": "Сестра — она, и делает это регулярно: в Present Simple добавляем -s, goes."},
            {"q": "С чего начать описание картинки?",
             "options": ["On picture I see…", "In picture is…", "In the picture I can see…"], "answer": 2,
             "explain": "Устойчивое начало — In the picture I can see… С предлогом in и артиклем the."},
        ],
        "link": ("/vpr-anglijskij", "Как мы готовим к ВПР"),
    },
    "blog-anglijskij-alfavit-dlya-detej": {
        "title": "Алфавит: три буквы, на которых путаются",
        "lead": "Проверьте, как ребёнок различает похожие английские буквы.",
        "questions": [
            {"q": "Какая буква называется [dʒeɪ]?", "options": ["G", "J", "Y"], "answer": 1,
             "explain": "J — [dʒeɪ]. G называется [dʒiː], Y — [waɪ]."},
            {"q": "Какая буква называется [eɪtʃ]?", "options": ["H", "A", "E"], "answer": 0,
             "explain": "H — [eɪtʃ]. Пишется как русская Н, а называется совсем иначе."},
            {"q": "Сколько букв в английском алфавите?", "options": ["24", "33", "26"], "answer": 2,
             "explain": "26 букв — на семь меньше, чем в русском."},
        ],
        "link": LINK_ONLINE,
    },
    "blog-transkripciya-dlya-detej": {
        "title": "Транскрипция: проверьте три знака",
        "lead": "Значки в квадратных скобках пугают только до первого разбора. Проверьте, что уже знакомо.",
        "questions": [
            {"q": "Что означает знак [ː] после звука?",
             "options": ["Ударение", "Звук долгий", "Звук не читается"], "answer": 1,
             "explain": "Двоеточие тянет звук: [iː] в tree длиннее, чем [ɪ] в sit."},
            {"q": "Звук [θ] — как в слове…", "options": ["think", "this", "sun"], "answer": 0,
             "explain": "[θ] — глухой: think. В this его звонкая пара — [ð]."},
            {"q": "Какой знак стоит перед ударным слогом?", "options": ["[ː]", "[ə]", "[ˈ]"], "answer": 2,
             "explain": "Штрих сверху ставят перед ударным слогом: [ˈmʌðə] — mother, ударение на первый слог."},
        ],
        "link": LINK_ONLINE,
    },
    "blog-present-simple-detyam": {
        "title": "Present Simple: три вопроса",
        "lead": "Самые частые ошибки школьников в этом времени. Проверьте, справится ли ребёнок.",
        "questions": PRESENT_SIMPLE_QUESTIONS,
        "link": LINK_ONLINE,
    },
    "blog-present-simple-dlya-roditelej": {
        "title": "Present Simple: три вопроса",
        "lead": "Те же конструкции ребёнок встречает в начальной школе. Проверьте себя — или решите вместе.",
        "questions": PRESENT_SIMPLE_QUESTIONS,
        "link": LINK_ONLINE,
    },
    "blog-kriterii-oge-anglijskij": {
        "title": "Три задания уровня ОГЭ",
        "lead": "Грамматика и словообразование — раздел, где легко потерять баллы на мелочах. Проверьте за минуту.",
        "questions": [
            {"q": "If it ___ tomorrow, we will stay at home.",
             "options": ["will rain", "rains", "rained"], "answer": 1,
             "explain": "В условии о будущем после if ставим Present Simple: If it rains…"},
            {"q": "This book ___ by millions of people.",
             "options": ["is read", "reads", "is reading"], "answer": 0,
             "explain": "Книгу читают — это страдательный залог: is read."},
            {"q": "He is a famous ___ (SING).", "options": ["singing", "songer", "singer"], "answer": 2,
             "explain": "Того, кто что-то делает, образуем суффиксом -er: sing → singer."},
        ],
        "link": ("/oge-anglijskij", "Как мы готовим к ОГЭ"),
    },
}

RESULTS = {
    3: "Три из трёх — отличный результат. Теперь стоит проверить то, что тест не покажет: как ребёнок понимает речь на слух и говорит сам.",
    2: "Два из трёх. Ошибка в такой теме — обычное дело, но лучше закрыть её сейчас, пока она не потянула за собой следующие.",
    1: "Один из трёх. Тема пока не уложилась — это нормально и поправимо. Методист покажет, с чего начать.",
    0: "Пока ни одного верного ответа — не страшно, именно для этого и нужна проверка. Методист покажет, с чего начать.",
}

CSS = """<style>
#fxb-page .fxb-chk{--chk-field:#392852;--chk-step:#4a3866;--chk-step2:#57447a;--chk-deep:#2b1e40;--chk-yel:#fcf951;--chk-ink:#241a36;--chk-soft:#ddd3ee;
  margin:52px 0;background:var(--chk-field);color:#fff;border-radius:28px;overflow:hidden;line-height:1.5;font-weight:500}
#fxb-page .fxb-chk-quiz{padding:40px 44px 36px}
#fxb-page .fxb-article-body .fxb-chk h2.fxb-chk-title{margin:0 0 10px;color:#fff;font-size:clamp(25px,3.2vw,34px);line-height:1.12;letter-spacing:-.02em;font-weight:800;max-width:22ch;text-wrap:balance}
#fxb-page .fxb-article-body .fxb-chk p[class]{color:var(--chk-soft);margin:0}
#fxb-page .fxb-article-body .fxb-chk p.fxb-chk-lead{font-size:17px;max-width:52ch}
#fxb-page .fxb-chk-stage{margin-top:30px}
#fxb-page .fxb-chk-step{display:flex;justify-content:space-between;align-items:baseline;gap:16px;font-size:14px;color:var(--chk-soft);font-variant-numeric:tabular-nums;margin-bottom:10px}
#fxb-page .fxb-chk-bar{display:flex;gap:6px}
#fxb-page .fxb-chk-bar i{display:block;width:34px;height:6px;border-radius:3px;background:var(--chk-step2);transition:background .3s}
#fxb-page .fxb-chk-bar i.is-done{background:var(--chk-yel)}
#fxb-page .fxb-article-body .fxb-chk p.fxb-chk-qtext[class]{color:#fff;font-size:clamp(20px,2.6vw,26px);font-weight:700;line-height:1.3;margin:0 0 18px}
#fxb-page .fxb-chk-opts{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
#fxb-page .fxb-chk-opt{appearance:none;border:0;margin:0;cursor:pointer;font:inherit;font-size:18px;font-weight:700;color:#fff;background:var(--chk-step);
  min-height:58px;padding:12px 16px;border-radius:999px;text-align:center;transition:background .18s,color .18s,transform .18s}
#fxb-page .fxb-chk-opt:hover:not(:disabled){background:var(--chk-step2)}
#fxb-page .fxb-chk-opt:active:not(:disabled){transform:scale(.98)}
#fxb-page .fxb-chk-opt:focus-visible,#fxb-page .fxb-chk-next:focus-visible,#fxb-page .fxb-chk-cta:focus-visible,#fxb-page .fxb-chk-link:focus-visible{outline:3px solid var(--chk-yel);outline-offset:3px}
#fxb-page .fxb-chk-opt:disabled{cursor:default}
#fxb-page .fxb-chk-opt.is-right{background:var(--chk-yel);color:var(--chk-ink)}
#fxb-page .fxb-chk-opt.is-wrong{background:#c24712;color:#fff}
#fxb-page .fxb-chk-opt.is-dim{opacity:.45}
#fxb-page .fxb-chk-fb{display:flex;align-items:center;justify-content:space-between;gap:20px;margin-top:18px}
#fxb-page .fxb-chk-fb:empty{display:none}
#fxb-page .fxb-article-body .fxb-chk p.fxb-chk-explain[class]{color:#fff;font-size:16px;max-width:52ch}
#fxb-page .fxb-chk-explain b{color:var(--chk-yel);font-weight:800}
#fxb-page .fxb-chk-next{appearance:none;border:0;cursor:pointer;font:inherit;font-weight:800;font-size:16px;color:var(--chk-ink);background:#fff;border-radius:999px;padding:14px 26px;min-height:50px;white-space:nowrap;transition:transform .18s}
#fxb-page .fxb-chk-next:hover{transform:translateX(3px)}
#fxb-page .fxb-chk-score{display:flex;align-items:baseline;gap:18px;flex-wrap:wrap}
#fxb-page .fxb-chk-num{font-size:clamp(64px,9vw,96px);font-weight:800;line-height:.9;letter-spacing:-.04em;color:var(--chk-yel);font-variant-numeric:tabular-nums}
#fxb-page .fxb-article-body .fxb-chk p.fxb-chk-verdict[class]{color:#fff;font-size:18px;max-width:40ch;flex:1 1 260px}
#fxb-page .fxb-chk-again{appearance:none;border:0;background:none;color:var(--chk-soft);font:inherit;font-size:15px;cursor:pointer;text-decoration:underline;text-underline-offset:4px;padding:10px 0;margin-top:14px}
#fxb-page .fxb-chk-again:hover{color:#fff}
#fxb-page .fxb-chk-offer{background:var(--chk-deep);padding:34px 44px 38px;display:grid;grid-template-columns:1fr auto;gap:18px 32px;align-items:center}
#fxb-page .fxb-article-body .fxb-chk h3.fxb-chk-otitle{margin:0 0 6px;color:#fff;font-size:22px;line-height:1.2;font-weight:800}
#fxb-page .fxb-article-body .fxb-chk p.fxb-chk-otext{font-size:16px;max-width:46ch}
#fxb-page .fxb-chk-actions{display:flex;flex-direction:column;align-items:flex-start;gap:10px}
#fxb-page .fxb-chk-cta{appearance:none;border:0;cursor:pointer;font:inherit;font-weight:800;font-size:17px;color:var(--chk-ink);background:var(--chk-yel);border-radius:999px;padding:17px 30px;min-height:56px;white-space:nowrap;transition:transform .18s,background .18s}
#fxb-page .fxb-chk-cta:hover{transform:translateY(-2px);background:#fffb8a}
#fxb-page .fxb-article-body .fxb-chk a.fxb-chk-link{color:var(--chk-soft);font-weight:600;font-size:15px;text-decoration:underline;text-underline-offset:4px;padding:6px 0}
#fxb-page .fxb-article-body .fxb-chk a.fxb-chk-link:hover{color:#fff}
#fxb-page .fxb-chk.is-done .fxb-chk-offer{background:#4a3866}
#fxb-page .fxb-chk-anim{animation:fxbChkIn .38s cubic-bezier(.16,1,.3,1) both}
@keyframes fxbChkIn{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@media (max-width:700px){
  #fxb-page .fxb-chk{margin:40px -4px;border-radius:22px}
  #fxb-page .fxb-chk-quiz{padding:30px 22px 26px}
  #fxb-page .fxb-chk-opts{grid-template-columns:1fr}
  #fxb-page .fxb-chk-fb{flex-direction:column;align-items:stretch}
  #fxb-page .fxb-chk-next{width:100%}
  #fxb-page .fxb-chk-offer{grid-template-columns:1fr;padding:28px 22px 30px}
  #fxb-page .fxb-chk-cta{width:100%;white-space:normal}
}
@media (prefers-reduced-motion:reduce){#fxb-page .fxb-chk *{animation:none!important;transition:none!important}}
</style>"""

JS = """<script>
(function(){
  var YM=%d;
  function goal(n,p){try{if(window.ym)window.ym(YM,'reachGoal',n,p||{});}catch(e){}}
  var RES=%s;
  function word(n){return n===1?'вопрос':'вопроса';}
  function init(box){
    if(box.getAttribute('data-ready'))return;box.setAttribute('data-ready','1');
    var data;try{data=JSON.parse(box.querySelector('.fxb-chk-data').textContent);}catch(e){return;}
    var quiz=box.querySelector('.fxb-chk-quiz'),stage=box.querySelector('.fxb-chk-stage'),
        cta=box.querySelector('.fxb-chk-cta'),otitle=box.querySelector('.fxb-chk-otitle');
    var qs=data.questions,i=0,score=0,started=false;
    quiz.hidden=false;
    function el(t,c,txt){var e=document.createElement(t);if(c)e.className=c;if(txt!=null)e.textContent=txt;return e;}
    function bar(done){var b=el('div','fxb-chk-bar');for(var k=0;k<qs.length;k++){var s=el('i');if(k<done)s.className='is-done';b.appendChild(s);}return b;}
    function show(node){stage.innerHTML='';node.classList.add('fxb-chk-anim');stage.appendChild(node);}
    function ask(){
      var q=qs[i],w=el('div');
      var st=el('div','fxb-chk-step');st.appendChild(el('span',null,'Вопрос '+(i+1)+' из '+qs.length));st.appendChild(bar(i));w.appendChild(st);
      w.appendChild(el('p','fxb-chk-qtext',q.q));
      var opts=el('div','fxb-chk-opts');opts.setAttribute('role','group');opts.setAttribute('aria-label','Варианты ответа');
      var fb=el('div','fxb-chk-fb');fb.setAttribute('aria-live','polite');
      q.options.forEach(function(o,k){
        var b=el('button','fxb-chk-opt',o);b.type='button';b.lang='en';
        b.addEventListener('click',function(){
          if(!started){started=true;goal('blog_check_start');}
          var ok=k===q.answer;if(ok)score++;
          [].forEach.call(opts.children,function(x,m){x.disabled=true;
            if(m===q.answer)x.classList.add('is-right');else if(m===k)x.classList.add('is-wrong');else x.classList.add('is-dim');});
          var ex=el('p','fxb-chk-explain');var t=el('b',null,ok?'Верно. ':'Не совсем. ');ex.appendChild(t);ex.appendChild(document.createTextNode(q.explain));
          fb.appendChild(ex);
          var nx=el('button','fxb-chk-next',i<qs.length-1?'Следующий вопрос →':'Узнать результат →');nx.type='button';
          nx.addEventListener('click',function(){i++;if(i<qs.length)ask();else done();});
          fb.appendChild(nx);nx.focus({preventScroll:true});
        });
        opts.appendChild(b);
      });
      w.appendChild(opts);w.appendChild(fb);show(w);
    }
    function done(){
      var w=el('div');
      var st=el('div','fxb-chk-step');st.appendChild(el('span',null,'Результат'));st.appendChild(bar(qs.length));w.appendChild(st);
      var sc=el('div','fxb-chk-score');
      var num=el('span','fxb-chk-num',score+'/'+qs.length);num.setAttribute('aria-label',score+' из '+qs.length);
      sc.appendChild(num);sc.appendChild(el('p','fxb-chk-verdict',RES[score]));w.appendChild(sc);
      var again=el('button','fxb-chk-again','Пройти ещё раз');again.type='button';
      again.addEventListener('click',function(){i=0;score=0;box.classList.remove('is-done');ask();});
      w.appendChild(again);show(w);
      box.classList.add('is-done');
      otitle.textContent=score===qs.length?'Проверим устную речь — бесплатно':'Разберём пробелы на бесплатной диагностике';
      cta.setAttribute('data-fxb-window','Проверка в статье: '+score+' из '+qs.length);
      goal('blog_check_done',{score:score});
    }
    cta.addEventListener('click',function(){goal('blog_check_cta');});
    ask();
  }
  function boot(){[].forEach.call(document.querySelectorAll('.fxb-chk'),init);}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
</script>"""


_SHORT = re.compile(r"(?<![\w-])([а-яА-ЯёЁ]{1,2}|—) ")


def _nb(s: str) -> str:
    """Неразрывный пробел после предлогов/союзов и перед тире — без «висячих» слов."""
    s = _SHORT.sub(lambda m: m.group(1) + "\u00a0", s)
    return s.replace(" —", "\u00a0—")


def _e(s: str) -> str:
    return _html.escape(_nb(s), quote=True)


def render(alias: str) -> str:
    cfg = CHECKS[alias]
    data = json.dumps({"questions": cfg["questions"]}, ensure_ascii=False).replace("</", "<\\/")
    href, label = cfg.get("link", LINK_ONLINE)
    uid = "fxb-chk-" + re.sub(r"[^a-z0-9]+", "-", alias)
    return (
        f'<aside class="fxb-chk" aria-labelledby="{uid}">'
        f'<div class="fxb-chk-quiz" hidden>'
        f'<h2 class="fxb-chk-title" id="{uid}">{_e(cfg["title"])}</h2>'
        f'<p class="fxb-chk-lead">{_e(cfg["lead"])}</p>'
        f'<div class="fxb-chk-stage"></div>'
        f'</div>'
        f'<div class="fxb-chk-offer">'
        f'<div><h3 class="fxb-chk-otitle">Бесплатная онлайн-диагностика</h3>'
        f'<p class="fxb-chk-otext">{_e("Методист послушает ребёнка, назовёт уровень и подберёт мини-группу до 7 человек. Занятия в Zoom два раза в неделю — из любого города.")}</p></div>'
        f'<div class="fxb-chk-actions">'
        f'<button type="button" class="fxb-chk-cta" data-fxb-zayavka data-fxb-subject="Онлайн-диагностика" '
        f'data-fxb-window="Проверка в статье: не пройдена" aria-haspopup="dialog">Записаться на диагностику</button>'
        f'<a class="fxb-chk-link" href="{_e(href)}">{_e(label)}</a>'
        f'</div></div>'
        f'<script type="application/json" class="fxb-chk-data">{data}</script>'
        f'</aside>'
    )


def assets() -> str:
    return CSS + JS % (YM_ID, json.dumps({k: _nb(v) for k, v in RESULTS.items()}, ensure_ascii=False))


def inject(alias: str, content: str) -> str:
    """Вставляет блок перед последним разделом статьи (или перед «Читайте также»)."""
    if alias not in CHECKS or 'class="fxb-chk"' in content:
        return content
    if alias == "blog-present-simple-detyam":
        from present_simple_practice import enhance
        return enhance(content)
    if alias == "blog-vpr-po-anglijskomu-4-klass":
        from vpr_practice import enhance
        return enhance(content)
    block = render(alias) + assets()
    body_start = content.find('class="fxb-article-body"')
    related = content.find('<div class="fxb-related">')
    end = related if related != -1 else len(content)
    if body_start == -1:
        return content
    h2s = [m.start() for m in re.finditer(r"<h2[\s>]", content[body_start:end])]
    if len(h2s) >= 3:
        pos = body_start + h2s[-1]
    elif related != -1:
        pos = related
    else:
        return content
    return content[:pos] + block + content[pos:]
