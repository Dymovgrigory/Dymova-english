"""Local-only Moscow time converter for the existing parent guide."""
from html import escape

# City examples for the eleven Russian zones, relative to Moscow.
# Source: Article 5 of Federal Law No. 107-FZ on time calculation.
ZONES = (
    (-1, "Калининград"), (0, "Москва, Санкт-Петербург, Казань"),
    (1, "Самара, Ульяновск"), (2, "Екатеринбург, Челябинск"),
    (3, "Омск"), (4, "Новосибирск, Красноярск"),
    (5, "Иркутск, Улан-Удэ"), (6, "Якутск, Благовещенск"),
    (7, "Владивосток, Хабаровск"), (8, "Магадан, Южно-Сахалинск"),
    (9, "Петропавловск-Камчатский, Анадырь"),
)
def offset_label(offset):
    return "МСК" if offset == 0 else f"МСК{'+' if offset>0 else '−'}{abs(offset)}"

CSS = """<style>
#fxb-page .fxb-time-tool{margin:26px 0;padding:clamp(16px,3vw,28px);border:1px solid #ddd4ec;border-radius:22px;background:linear-gradient(140deg,#fcfaff,#f1ecfa);color:#241a36;box-shadow:0 10px 26px rgba(73,40,117,.08)}
#fxb-page .fxb-time-tool h3{margin:0 0 8px;font-size:clamp(21px,3vw,28px);line-height:1.22}
#fxb-page .fxb-time-tool p{margin:0 0 14px;line-height:1.5}
#fxb-page .fxb-time-tool [hidden]{display:none!important}
#fxb-page .fxb-time-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:16px}
#fxb-page .fxb-time-field{display:flex;flex-direction:column;min-width:0;gap:7px;font-weight:600}
#fxb-page .fxb-time-field:first-child{grid-column:1/-1}
#fxb-page .fxb-time-field select,#fxb-page .fxb-time-field input{width:100%;max-width:100%;min-width:0;box-sizing:border-box;font:inherit;font-size:16px;color:#241a36;border:1px solid #c8b9dd;border-radius:12px;background:#fff;min-height:48px;padding:10px 12px}
#fxb-page .fxb-time-field select:focus-visible,#fxb-page .fxb-time-field input:focus-visible{outline:3px solid #7842af;outline-offset:2px}
#fxb-page .fxb-time-result{margin-top:16px;padding:16px;border-radius:15px;background:#473162;color:#fff}
#fxb-page .fxb-time-result strong{display:block;font-size:clamp(24px,5vw,34px);line-height:1.25;color:#fff;overflow-wrap:anywhere}
#fxb-page .fxb-time-result span{display:block;margin-top:6px;font-size:15px}
#fxb-page .fxb-time-tool .fxb-time-note{font-size:14px;margin-top:12px;color:#514762}
#fxb-page .fxb-time-tool details{margin-top:12px}
#fxb-page .fxb-time-tool summary{font-weight:600;cursor:pointer}
#fxb-page .fxb-time-tool ul{padding-left:22px;margin:10px 0 0}
@media(max-width:480px){#fxb-page .fxb-time-grid{grid-template-columns:minmax(0,1fr)}}
</style>"""

JS = """<script>
(function(){
  "use strict";
  var root=document.querySelector("[data-fxb-time-tool]");
  if(!root) return;
  var controls=root.querySelector("[data-time-controls]"), fallback=root.querySelector("[data-time-fallback]");
  var zone=root.querySelector("[data-time-zone]"), mode=root.querySelector("[data-time-mode]"), clock=root.querySelector("[data-time-clock]");
  var value=root.querySelector("[data-time-value]"), note=root.querySelector("[data-time-day]");
  function update(){
    var offset=Number(zone.value), m=/^([01][0-9]|2[0-3]):([0-5][0-9])$/.exec(clock.value);
    if(!m || !Number.isInteger(offset) || offset<-1 || offset>9 || !["local","moscow"].includes(mode.value)){
      value.textContent="Укажите время";note.textContent="";return;
    }
    var minutes=Number(m[1])*60+Number(m[2])+(mode.value==="local"?-offset:offset)*60;
    var day=Math.floor(minutes/1440), norm=((minutes%1440)+1440)%1440;
    var result=String(Math.floor(norm/60)).padStart(2,"0")+":"+String(norm%60).padStart(2,"0");
    value.textContent=result+(mode.value==="local"?" по Москве":" по местному времени");
    note.textContent=day===0?"В тот же день":day<0?"В предыдущий день":"На следующий день";
  }
  [zone,mode,clock].forEach(function(el){el.addEventListener("input",update);el.addEventListener("change",update);});
  update();controls.hidden=false;fallback.hidden=true;
})();
</script>"""

def render():
    opts="".join(f'<option value="{o}"{" selected" if o==0 else ""}>{escape(city)} ({offset_label(o)})</option>' for o,city in ZONES)
    table="".join(f'<li><b>{offset_label(o)}</b> — {escape(city)}</li>' for o,city in ZONES)
    return CSS+f'''<aside class="fxb-time-tool" id="online-time-tool" data-fxb-time-tool aria-labelledby="online-time-heading">
<h3 id="online-time-heading">Сверьте время урока</h3>
<p>Выберите свой часовой пояс и время. Калькулятор покажет, сколько будет в Москве или у вас дома.</p>
<p data-time-fallback>Если калькулятор не открывается, воспользуйтесь таблицей разницы во времени ниже.</p>
<div data-time-controls hidden>
<div class="fxb-time-grid">
<label class="fxb-time-field">Ваш часовой пояс<select data-time-zone>{opts}</select></label>
<label class="fxb-time-field">Какое время вы знаете<select data-time-mode><option value="local">Местное время</option><option value="moscow">Московское время</option></select></label>
<label class="fxb-time-field">Время<input type="time" data-time-clock value="18:00" step="60"></label>
</div>
<div class="fxb-time-result" role="status" aria-live="polite"><strong data-time-value>18:00 по Москве</strong><span data-time-day>В тот же день</span></div>
</div>
<p class="fxb-time-note">Это пересчёт времени, а не расписание свободных уроков. Назовите удобное местное время администратору при звонке после заявки.</p>
<details><summary>Все 11 часовых поясов России</summary><ul>{table}</ul></details>
</aside>'''+JS

ALIAS="blog-onlajn-anglijskij-chasovye-poyasa"
ANCHOR='<span id="read-2" class="fh-reading-anchor" aria-hidden="true"></span><h2>Что сделать на этапе заявки</h2>'
COPY=(
 ("Укажите город или часовой пояс в заявке — это влияет на подбор времени сильнее, чем возраст ребёнка.",
  "Оставьте заявку, а когда администратор перезвонит, назовите свой город или часовой пояс.",1),
 ("Расписание подбирают под часовой пояс, насколько это возможно — формулировка честная: для региона с уже набранной группой место находится быстро, для редкого пояса с одним заявителем может понадобиться индивидуальный формат вместо группового.",
  "Администратор проверит, есть ли подходящая группа в удобное время. Если расписание не совпадает, обсудите индивидуальные занятия.",1),
 ("Да. В заявке укажите город или часовой пояс — время подбирают под группу, насколько это возможно.",
  "Да. При звонке администратора назовите свой город или часовой пояс. Мы проверим, какие варианты расписания доступны.",2),
)
def inject(alias,s):
    if alias=="online-zanyatiya":
        old='<p>Мы учитываем город и часовой пояс при подборе расписания.</p>'
        new='<p>Мы учитываем город и часовой пояс при подборе расписания. <a href="/blog-onlajn-anglijskij-chasovye-poyasa#online-time-tool">Сверьте местное и московское время</a>.</p>'
        if s.count(new)==1 and old not in s:return s
        if s.count(old)!=1 or new in s:raise ValueError("Time tool hub link changed")
        return s.replace(old,new,1)
    if alias!=ALIAS:return s
    widget=render()
    if widget in s and s.count(widget)==1:
        if any(old in s or s.count(new)!=count for old,new,count in COPY):
            raise ValueError("Time guide copy mismatch")
        return s
    if "data-fxb-time-tool" in s or s.count(ANCHOR)!=1:
        raise ValueError("Time guide anchor changed")
    for old,new,count in COPY:
        if s.count(old)!=count:raise ValueError("Time guide copy changed: "+old[:65])
        s=s.replace(old,new)
    return s.replace(ANCHOR,widget+"\n"+ANCHOR,1)
