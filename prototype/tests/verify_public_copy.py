"""Reject internal marketing labels in visitor-facing copy across the built site."""
import re, sys
from pathlib import Path
from html.parser import HTMLParser
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import public_copy as c
BAD=re.compile(r"(?i)\b(?:хаб(?:а|е|у|ом|ы)?|лендинг\w*|воронк\w*|сниппет\w*|тайминг\w*|трекер\w*|экзаменационный трек)\b")
class Check(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.stack=[];self.bad=[]
    def check(self,t):
        if t and (any(x in t for x in ("Max Bot","Вход в ЛК","Хлебные крошки","Написать в Max")) or BAD.search(t) or 'перезвоним, расскажем расписание и подберём удобный формат.' in t.casefold()): self.bad.append(' '.join(t.split())[:180])
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        skip=t in c._SKIP or bool(c._REVIEW.search(a.get("class","") or ""))
        if t not in c._VOID:self.stack.append((t,skip))
        if skip or any(s for _,s in self.stack):return
        for k in c._ATTRS:self.check(a.get(k))
        if t=="meta" and (a.get("name","").lower() in {"description","twitter:title","twitter:description"} or a.get("property","").lower() in {"og:title","og:description"}):self.check(a.get("content"))
    def handle_startendtag(self,t,attrs):
        self.handle_starttag(t,attrs)
        if t not in c._VOID:self.handle_endtag(t)
    def handle_endtag(self,t):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==t:
                del self.stack[i:];break
    def handle_data(self,t):
        if not any(s for _,s in self.stack):self.check(t)
if __name__=="__main__":
    root=Path(sys.argv[1]);n=0;bad=[]
    for p in root.rglob("index.html"):
        if p.parent.name=="policy" or any(k in p.relative_to(root).parts for k in ("assets","media","mascot")):continue
        parser=Check();parser.feed(p.read_text());n+=1
        bad.extend((str(p.relative_to(root)),term) for term in parser.bad)
    # Production consumes checked-in fragments as well as source generators.
    # Verify the actual rendered examples, not just number_page() unit tests.
    from pages_wave35 import word, ordinal
    for number in range(1,101):
        path=root/"chisla"/str(number)/"index.html"
        if not path.is_file():
            bad.append((str(path),"missing number page"))
            continue
        source=path.read_text()
        unit="year" if number==1 else "years"
        expected=f"I'm {word(number)} {unit} old."
        if expected not in source or f"the {ordinal(number)[0]} page" not in source:
            bad.append((str(path),"incorrect or missing example"))
        if "I'm one years old." in source or f"the {ordinal(number)[0]} floor</b> — {number}-й этаж" in source:
            bad.append((str(path),"legacy incorrect English or translation"))
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        path=root/"anglijskij-alfavit"/f"bukva-{ch.lower()}"/"index.html"
        if not path.is_file():
            bad.append((str(path),"missing letter page"))
            continue
        source=path.read_text()
        if f"Слова с буквой {ch} для детей" not in source or f"Слова на букву {ch} для детей" in source:
            bad.append((str(path),"incorrect letter example heading"))

    # Verify actual rendered vocabulary and age examples. The 455 entries
    # include repeated words across themes, so this is not a unique-word count.
    from public_copy_round7 import TOPICS, AGE_ROUTES
    from pages_wave35 import rus_years
    from html import unescape
    total=0
    for slug,(_,expected,_) in TOPICS.items():
        path=root/"english-words"/slug/"index.html"
        if not path.is_file():
            bad.append((str(path),"missing vocabulary theme"))
            continue
        source=path.read_text()
        tables=re.findall(r"<table(?:\s[^>]*)?>(.*?)</table>",source,re.S)
        actual=len(re.findall(r"<tr(?:\s[^>]*)?>\s*<td",tables[0])) if tables else 0
        total+=actual
        if actual!=expected:
            bad.append((str(path),f"expected {expected} examples, got {actual}"))
        if any(old in source for old in ("вся тема осваивается за неделю","Для уровня A1 достаточно 25–35","The guitar is a music instrument.","Basketball is a tall game.","The hedgehog has needles.")):
            bad.append((str(path),"unsupported claim or incorrect vocabulary example"))
    if total!=455:
        bad.append(("english-words",f"expected 455 entries, got {total}"))
    index=(root/"english-words"/"index.html").read_text()
    if "455 слов и выражений" not in index or "460+ слов" in index or "33 слова: от mum" in index:
        bad.append(("english-words","inconsistent vocabulary index totals"))
    for route,age in AGE_ROUTES.items():
        path=root/route/"index.html"
        if not path.is_file():
            bad.append((str(path),"missing age guide"))
            continue
        source=unescape(path.read_text())
        if f"Мне {age} с половиной {rus_years(age)}." not in source or "Как говорить о возрасте" not in source:
            bad.append((str(path),"missing corrected age example"))
    age_article=(root/"blog-mne-10-let-na-anglijskom"/"index.html").read_text()
    if '<s><span lang="en">I am 10 years old.</span></s>' in age_article or "отличаются только ударением" in age_article:
        bad.append(("blog-mne-10-let-na-anglijskom","incorrect age article example"))
    print("Rendered vocabulary entries checked on 16 theme pages:",total)
    print("Rendered age examples checked on 16 guides")

    # Expired September offer is an archive, not an active conversion form.
    class CampaignCheck(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.promo=[]; self.archive_links=[]; self.slots=[]; self.times=[]
        def handle_starttag(self, tag, attrs):
            a=dict(attrs)
            if a.get("data-fxb-subject","").startswith("Неделя знакомства —"):
                self.promo.append(a)
            if "data-fxb-archive-link" in a: self.archive_links.append(a)
            if "data-party-slot" in a: self.slots.append(a)
            if tag=="time" and "ny-slot__date" in a.get("class",""): self.times.append(a.get("datetime"))
    archive=(root/"nedelya-znakomstva"/"index.html").read_text()
    parsed=CampaignCheck(); parsed.feed(archive)
    if len(parsed.promo)!=7 or any("hidden" not in a or "display:none!important" not in a.get("style","") for a in parsed.promo):
        bad.append(("nedelya-znakomstva","expired promo trigger remains exposed"))
    if "Неделя знакомства: акция завершилась" not in archive or len(parsed.archive_links)!=1 or parsed.archive_links[0].get("href")!="/probnoe-zanyatie":
        bad.append(("nedelya-znakomstva","missing archive notice or current trial link"))
    from christmas_campaign import PROGRAMMES, CAMPAIGN_ROUTES, session_start
    from datetime import datetime
    for key, programme in PROGRAMMES.items():
        route=CAMPAIGN_ROUTES[key].strip("/")
        source=(root/route/"index.html").read_text()
        parsed=CampaignCheck(); parsed.feed(source)
        expected=[session_start(slot) for slot in programme.sessions]
        actual=[s.get("data-session-start") for s in parsed.slots]
        if actual!=expected or parsed.times!=expected:
            bad.append((route,"incorrect session timestamps"))
        for value in actual:
            try:
                assert datetime.fromisoformat(value).utcoffset().total_seconds()==10800
            except (TypeError,ValueError,AssertionError):
                bad.append((route,"invalid Moscow session timestamp"))
    print("Expired campaign archive and 8 Moscow session timestamps verified")

    # Verify that the rendered quizzes use careful copy without changing their
    # score ranges, option weights, answer indices or original programme links.
    import json
    prototype=Path(__file__).resolve().parents[1]
    def quiz_config(text):
        out={}
        for match in re.finditer(r"window\.(FXB_(?:TEST|GOTOV|FORMAT)_[A-Z_]+)\s*=\s*",text):
            try: out[match.group(1)]=json.JSONDecoder().raw_decode(text[match.end():])[0]
            except ValueError: continue
        return out
    for route,file in (("test-uroven","uroven"),("test-gotov-k-shkole","gotov_k_shkole"),("test-format","format")):
        source=(prototype/f"page_test_{file}.html").read_text()
        actual=(root/route/"index.html").read_text()
        a,b=quiz_config(source),quiz_config(actual)
        if not a or a.keys()!=b.keys():
            bad.append((route,"quiz configuration missing"));continue
        for key,x in a.items():
            y=b[key]
            if key in ("FXB_TEST_LEVELS","FXB_GOTOV_LEVELS"):
                stable=lambda values:[{k:v for k,v in row.items() if k not in ("title","text")} for row in values]
                if stable(x)!=stable(y) or x==y:bad.append((route,"changed score ranges/links or stale quiz result"))
            elif key=="FXB_TEST_QUESTIONS":
                if [q["answer"] for q in x]!=[q["answer"] for q in y] or len(y)!=15 or any(x[i]!=y[i] for i in range(15) if i not in (12,14)) or y[12]["options"][1]!="I lived" or "years ago" not in y[14]["q"]:
                    bad.append((route,"changed scores or ambiguous test questions"))
            elif key=="FXB_GOTOV_QUESTIONS":
                if len(y)!=12 or any(x[i]!=y[i] for i in range(12) if i!=1):
                    bad.append((route,"changed readiness question structure"))
            elif key=="FXB_FORMAT_QUESTIONS":
                weights=lambda rows:[[{k:v for k,v in o.items() if k!="t"} for o in q["options"]] for q in rows]
                if weights(x)!=weights(y):bad.append((route,"changed option weights"))
            elif key=="FXB_FORMAT_RESULTS":
                stable=lambda rows:{n:{k:v for k,v in row.items() if k!="text"} for n,row in rows.items()}
                if stable(x)!=stable(y) or x==y:bad.append((route,"changed result links/prices or stale result copy"))
            elif x!=y:bad.append((route,"changed quiz routing values"))
    print("Rendered quiz configurations preserve score ranges, links, answer indices and weights")
    # The video archive must retain its original media and distinguish a
    # documented shooting date from a technical upload or fallback date.
    from pages_wave43 import VIDEOS, media_url, human_date
    from public_copy_round10 import UNKNOWN_FILM_DATES
    video_by_alias = {v["alias"]: v for v in VIDEOS}
    if {a for a,v in video_by_alias.items() if not v["it"].get("date")} != UNKNOWN_FILM_DATES:
        bad.append(("video","review archive dates against the manifest before updating"))
    cards_checked = unknown_cards = 0
    old_video_claims = ("Снято в школе Фоксинбург в Долгопрудном.",
                        "не устают за час занятия.",
                        "Хотите посмотреть, как это будет у вашего ребёнка?")
    for route in ("video", *video_by_alias):
        source = (root/route/"index.html").read_text()
        if any(claim in source for claim in old_video_claims):
            bad.append((route,"stale or unverified video wording"))
        if route != "video":
            item = video_by_alias[route]["it"]
            main = re.search(r'<section class="fxv-main[^"]*">(.*?)</section>',source,re.S)
            if not main or not re.search(r'<video\b[^>]*poster="'+re.escape(media_url(item["poster"]))+r'"',main.group(1)) or not re.search(r'<source\b[^>]*src="'+re.escape(media_url(item["src"]))+r'"',main.group(1)):
                bad.append((route,"original video/poster missing"))
            if "На бесплатной диагностике педагог оценит знания и предложит подходящую программу." not in source:
                bad.append((route,"missing reviewed conversion copy"))
        for match in re.finditer(r'<a class="fxv-card" href="/([^"]+)"[^>]*>.*?<small>([^<]*)</small></a>',source,re.S):
            target, label = match.groups()
            item = video_by_alias.get(target)
            if item is None:
                bad.append((route,"unknown related video"))
                continue
            actual_date = item["it"].get("date")
            expected = human_date(actual_date) if actual_date else "Дата съёмки не указана"
            if label != expected:
                bad.append((route,"incorrect shooting date for "+target))
            cards_checked += 1
            unknown_cards += int(not actual_date)
    if cards_checked != len(VIDEOS)*7 + 8 or unknown_cards == 0:
        bad.append(("video","unexpected number of video archive cards"))
    print(f"Rendered original media verified on {len(VIDEOS)} video pages; {cards_checked} cards, {unknown_cards} with unknown shooting date")


    # Reviewed online articles must not promise formal diagnoses, uniform
    # learning outcomes or misstate the school's actual online age/price.
    online_checks = {
        "blog-kak-prohodit-urok-onlajn": (("Задания и разговорная практика","Ребёнок подключается по ссылке"),("Ребёнок заходит в Zoom",)),
        "blog-skolko-stoyat-onlajn-zanyatiya-anglijskim": (("Стоимость онлайн-занятий в Фоксинбурге","9 000 ₽","8 200 ₽","2 500 ₽"),("налоговый вычет 13%","почти всегда это вебинар")),
        "blog-kak-proverit-uroven": (("Когда лучше обратиться к методисту","предварительный ориентир"),("Норма для начальной школы — 8 из 10","Точный замер делают два инструмента")),
        "blog-effektivnost-onlajn": (("В Фоксинбурге онлайн-занятия доступны детям от пяти лет","Что важно для изучения языка"),("breakout-комнатах","результат сопоставим с очным обучением","Дошкольникам онлайн работает плохо")),
        "blog-gruppa-ili-individualno": (("Как различаются форматы занятий","С чего можно начать"),("индивидуальный маршрут объективно эффективнее","жениться на выбранном формате")),
    }
    for route,(required,forbidden) in online_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in required) or any(x in source for x in forbidden):
            bad.append((route,"stale or missing reviewed online article copy"))
    print("Reviewed online articles verified on five pages")

    # Preserve historical announcements without inviting booking of elapsed
    # events and keep the news list in step with its article headings.
    archive_titles={
        "novosti-den-otkrytyh-dverej-sentyabr-2026":"День открытых дверей: анонс сентября 2026 года",
        "novosti-raspisanie-na-sentyabr-2026":"Расписание на сентябрь 2026 года: архив новости",
        "novosti-raspisanie-osen-2026":"Осеннее расписание 2026 года: архив новости",
        "novosti-dognat-programmu-posle-leta":"Поддерживающие занятия после лета: анонс сентября 2026 года",
    }
    news=(root/"novosti"/"index.html").read_text()
    for route,title in archive_titles.items():
        page=(root/route/"index.html").read_text()
        if title not in page or title not in news or f'href="/{route}"' not in news:
            bad.append((route,"archive announcement and news list mismatch"))
    calendar_checks={
        "blog-dni-nedeli-na-anglijskom":"первая буква d не произносится",
        "blog-vremena-goda-na-anglijskom":"Оба варианта употребляются в английском.",
        "blog-mesyacy-na-anglijskom":"Как запомнить месяцы",
        "blog-zimnie-slova-na-anglijskom":"четыре пальца находятся вместе",
        "blog-rozhdestvo-na-anglijskom":"There's a star at the top of the tree.",
    }
    for route,expected in calendar_checks.items():
        if expected not in unescape((root/route/"index.html").read_text()):
            bad.append((route,"missing reviewed calendar example"))
    current=(root/"novosti-nabor-onlajn-anglijskij-rossiya"/"index.html").read_text()
    if "первый пробный онлайн-урок бесплатный" not in current or "налоговый вычет 13%" in current or "ссылка на Zoom" in current:
        bad.append(("novosti-nabor-onlajn-anglijskij-rossiya","stale online offer"))
    print("Five calendar articles and five news articles plus the news list verified")

    # The autumn enrollment announcement must not promise old discounts.
    enrollment = {
        "novosti-nabor-2026-2027": ("Это предложение больше не актуально.", "Бонус за раннюю запись в сентябре"),
        "novosti-novye-gruppy-2026": ("На момент публикации абонемент стоил 7000 ₽ в месяц.",),
        "novosti-start-novogo-uchebnogo-goda-2026": ("Как подготовиться к первому уроку",),
        "novosti-otkryt-nabor-na-novyj-uchebnyj-god-2026": ("Когда можно присоединиться к группе",),
        "novosti-zapis-na-novyj-uchebnyj-god-anglijskij-nemeckij-kitajskij": ("При соблюдении установленных условий",),
    }
    for route,expected in enrollment.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or "социальным налоговым вычетом 13%" in source:
            bad.append((route,"stale enrollment wording or missing historic conditions"))
    for heading in ("Набор на 2026/27 учебный год: группы и условия записи","Новые группы в сентябре 2026: подготовка к школе, испанский и китайский","Занятия в Фоксинбурге в 2026/27 учебном году"):
        if heading not in news:bad.append(("novosti","enrollment news list mismatch"))
    print("Five enrollment news articles and index checked")

    selection_checks={
        "blog-kak-vybrat-kursy":("1. Программа обучения","5. Связь с родителями"),
        "blog-kak-vybrat-repetitora":("Шаг 2. Узнайте об опыте преподавателя",),
        "blog-repetitor-ili-gruppa":("Как цель обучения влияет на выбор",),
        "blog-repetitor-ili-kursy":("Когда удобно совмещать форматы","2 500 ₽"),
        "blog-shkola-ili-repetitor-otlichiya":("Как подобрать формат ребёнку",),
        "probnoe-zanyatie":("социальный налоговый вычет при соблюдении условий","1 125 ₽"),
        "tseny":("Вычет возможен при соблюдении установленных условий.","1 125 ₽"),
        "online-zanyatiya":("Да, при соблюдении установленных условий.","9 000 ₽","8 200 ₽","2 500 ₽"),
        "about":("При соблюдении установленных условий обучение можно оплатить",),
    }
    for route,expected in selection_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or "налоговый вычет 13%" in source or "вернуть 13% налоговым вычетом" in source:
            bad.append((route,"stale payment/comparison copy"))
    print("Five comparison and four payment pages checked")

    # A bare percentage is not a universal promise of a tax refund.
    # Inspect all visible text and structured descriptions with the same
    # parser used to preserve routing, reviews and legal documents.
    allowed_refund = "до 13% подтверждённых расходов на обучение в пределах установленных лимитов и уплаченного НДФЛ"
    payment_claims=0
    for path in root.rglob("index.html"):
        route=path.parent.relative_to(root).as_posix()
        if any(k in route.split("/") for k in ("policy","assets","media","mascot")):continue
        source=path.read_text()
        if "13%" not in source:continue
        def inspect_payment(text):
            if "13%" in text and re.search(r"вычет|верн|возврат|НДФЛ|налог",text,re.I) and allowed_refund not in text:
                bad.append((route,"unqualified tax refund percentage"))
            return text
        c.polish(source,inspect_payment)
        if allowed_refund in source:payment_claims+=1
    if payment_claims!=1:bad.append(("blog-skolko-stoit-anglijskij-dlya-rebenka","missing qualified tax refund example"))
    print("Sitewide visitor-facing tax refund language verified")
    exam_checks={
        "blog-bally-ege-anglijskij": ("Как оценить готовность к поступлению","82 первичных баллов","Обязательные предметы — русский язык и математика"),
        "blog-struktura-ege-anglijskij": ("Структура ЕГЭ по английскому 2027","190 минут","17 минут","42 задания","82 первичных балла"),
        "blog-bally-oge-anglijskij": ("Баллы ОГЭ по английскому в 2027 году","68 первичных баллов","53 за письменную часть и 15 за устную"),
        "blog-struktura-oge-anglijskij": ("Структура ОГЭ по английскому 2027","120 минут","15 минут","38 заданий","68 первичных баллов","ответить на шесть вопросов телефонного опроса"),
        "blog-struktura-oge-po-anglijskomu": ("38 заданий","68 первичных баллов","ответы на шесть вопросов телефонного опроса"),
        "blog": ("Структура ЕГЭ по английскому 2027","Структура ОГЭ по английскому 2027","Баллы ОГЭ по английскому в 2027 году"),
    }
    for route, expected in exam_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected):
            bad.append((route,"missing current FIPI exam details"))
    print("Five exam articles and blog index checked against FIPI 2027 specifications")
    oral_checks={
        "ege-anglijskij": (("все 42 задания по спецификации ФИПИ 2027 года","Письменные задания по критериям ФИПИ"),("стратегии 40 заданий","средний балл 82","Поможете с эссе")),
        "oge-anglijskij": (("по спецификации ФИПИ 2027 года",),("средний балл учеников 4,8","разбор формата экзамена 2026")),
        "blog-ustnaya-chast-ege": (("Задать четыре прямых вопроса","Дать полные ответы на пять вопросов интервьюера","4. Сообщение о проекте","17 минут вместе с подготовкой"),("задать 5 вопросов","пять вопросов по объявлению","3. Описание фотографии")),
        "blog-ustnaya-chast-oge": (("Ответить на шесть вопросов телефонного опроса","Монолог по плану","15 минут вместе с подготовкой"),("Задать вопросы по условной ситуации","Диалог-расспрос","Умение строить вопросы")),
    }
    for route,(expected,forbidden) in oral_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale oral exam or course copy"))
    print("Current oral exam descriptions and course metadata verified")
    study_checks={
        "blog-leksika-ege": ("Фиксированного количества слов для 60 или 80 баллов нет.",),
        "blog-ege-na-80-ballov": ("Результат ЕГЭ нельзя напрямую переводить в уровень A1–C2.","ответы на вопросы интервьюера"),
        "blog-god-podgotovki-k-ege-plan": ("письменное высказывание по таблице или диаграмме","четыре вопроса по объявлению"),
        "blog-audirovanie-ege": ("Структура ЕГЭ по английскому 2027",),
        "blog-oshibki-oge": ("Структура ОГЭ по английскому 2027",),
        "blog": ("Какие слова нужны на ЕГЭ по английскому: темы кодификатора ФИПИ",),
    }
    for route,expected in study_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected):
            bad.append((route,"missing current exam study guidance"))
    print("Exam preparation guidance checked without invented vocabulary thresholds")
    exam_writing_checks={
        "blog-esse-ege-anglijskij": (("План высказывания по абзацам","200–250 слов","до 14 первичных баллов","Сравнение и комментарий:","Проблема и решение:"),("эссе-рассуждение","Опровержение:","противоположная точка зрения с её опровержением")),
        "blog-kriterii-oge-anglijskij": (("100–120 слов","шесть вопросов телефонного опроса","40 секунд","Основные баллы ОГЭ 2027 года"),("Критерии ОГЭ по английскому 2026","Диалог-расспрос:")),
        "blog-probely-po-anglijskomu-9-klass": (("Как совместить школьную программу и подготовку к ОГЭ","и проходит индивидуально"),("до 10 баллов без улучшения языка","мини-группах до 6–8 человек","говорение, эссе")),
        "blog": (("Эссе на ЕГЭ по английскому: задание 38 в 2027 году","Критерии ОГЭ по английскому в 2027 году"),("Критерии ОГЭ по английскому 2026",)),
    }
    for route,(expected,forbidden) in exam_writing_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale written exam or grade 9 guidance"))
    print("Current written exam task, OGE criteria and grade 9 guidance verified")
    exam_planning_checks={
        "blog-oge-za-god": (("шесть вопросов телефонного опроса","Сентябрь–октябрь: проверка знаний и повторение"),("диалог-расспрос","Не раньше марта")),
        "blog-ege-za-god": (("42 задания","письменное высказывание по таблице или диаграмме"),("Язык до B1","сочинение-рассуждение")),
        "blog-ege-anglijskij-komu-nuzhen": (("Прямого соответствия между уровнем владения английским и баллами ЕГЭ нет.",),("Ориентир — уверенный B1–B2",)),
        "blog-nuzhen-li-ege-anglijskij": (("письменная часть длится 190 минут","устная — 17 минут"),("досдать» в сентябре",)),
        "novosti-kak-podgotovitsya-k-oge-anglijskij": (("Как подготовиться к ОГЭ по английскому: план занятий","План подготовки к экзамену"),("Как подготовиться к ОГЭ по английскому в 2026: план",)),
        "blog": (("План подготовки к ЕГЭ по английскому на год","План подготовки к ОГЭ по английскому на учебный год"),()),
        "novosti": (("Как подготовиться к ОГЭ по английскому: план занятий",),("Как подготовиться к ОГЭ по английскому в 2026: план",)),
    }
    for route,(expected,forbidden) in exam_planning_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale exam planning or archive title"))
    print("Five exam planning pages and both indexes verified")
    halfyear_checks={
        "blog-ege-po-anglijskomu-za-polgoda": (("четыре вопроса по объявлению","42 задания","индивидуально (2 500 ₽ за 60 минут)"),("в мини-группе и индивидуально","база хотя бы A2")),
        "blog-oge-po-anglijskomu-za-polgoda": (("шесть вопросов телефонного опроса","38 заданий","индивидуально (2 500 ₽ за 60 минут)"),("в мини-группе и индивидуально","база хотя бы A2")),
        "blog-probely-po-anglijskomu-10-klass": (("Английский в 10 классе: как восполнить пробелы","К ЕГЭ готовим индивидуально"),("мини-группы до 7 человек","Личное письмо и эссе требуют структуры")),
        "blog-probely-po-anglijskomu-11-klass": (("Как помочь одиннадцатикласснику подготовиться к ЕГЭ","Для системной индивидуальной подготовки"),("Для системной подготовки в группе до 7 человек","Первые две–три недели:</b> закрыть самые дорогие дыры")),
        "blog": (("План подготовки к ЕГЭ по английскому на шесть месяцев","План подготовки к ОГЭ по английскому на шесть месяцев"),()),
    }
    for route,(expected,forbidden) in halfyear_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale half-year exam guidance"))
    print("Four half-year and high-school exam guides verified")
    online_guides={
        "blog-my-level-get-involved-onlajn": (("Почему группу подбирают по знаниям","9 000 ₽","8 200 ₽"),("онлайн-маршрут","год изображать уровень")),
        "blog-onlajn-repetitor-ili-onlajn-shkola": (("Как выбрать подходящий формат","9 000 ₽","8 200 ₽","2 500 ₽"),("Диагностика раз в возраст/пробел","школа отвечает за маршрут")),
        "blog-onlajn-bezopasnost-rebenka": (("Уточните у школы, как преподаватель ограничивает доступ","Обсудите с ребёнком"),("В Zoom включите зал ожидания","Запись без согласия всех участников не делается")),
        "blog-anglijskij-dlya-raboty-i-pereezda": (("Четыре задачи, для которых нужен английский","результат за определённый срок заранее не гарантирован"),("40–50 готовых клише","срок до рабочего B1 — около года")),
        "blog": (("Как устроена программа английского онлайн с 5 лет","Как выбрать между онлайн-репетитором и языковой школой"),()),
    }
    for route,(expected,forbidden) in online_guides.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale online course or adult learning copy"))
    print("Four parent and adult learning guides plus blog index verified")
    primary_checks={
        "blog-probely-po-anglijskomu": (("Как составить план повторения","Срок зависит от исходных знаний"),("идти от найденных дыр","Полностью «догнать и перегнать»")),
        "blog-probely-po-anglijskomu-2-klass": (("Что стоит проверить у второклассника","Точный срок заранее назвать нельзя."),("Типичные дыры второклассника","решают вопрос за 2–3 недели")),
        "blog-probely-po-anglijskomu-3-klass": (("Какие навыки проверить у третьеклассника","She has got"),("Типичные дыры третьеклассника","пробелы закрываются за 1–2 месяца")),
        "blog-probely-po-anglijskomu-4-klass": (("Какие навыки проверить у четвероклассника","Does she play?","I am playing football"),("забывается в 80% случаев","закроют их за четверть")),
        "blog": (("Пробелы по английскому языку в 3–5 классах: как помочь ребёнку","Как помочь второкласснику с английским"),()),
    }
    for route,(expected,forbidden) in primary_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale primary-school learning copy"))
    print("Four primary-school guides and blog index verified")
    middle_checks={
        "blog-probely-po-anglijskomu-5-klass": (("Почему английский в пятом классе может стать сложнее","Как составить план повторения"),("Обычно 2–4 месяца","через 6–8 недель")),
        "blog-probely-po-anglijskomu-6-klass": (("Какие навыки проверить у шестиклассника","I play football every day"),("Не хватает 300–500 активных слов","дети проходят это за 2 месяца")),
        "blog-probely-po-anglijskomu-7-klass": (("Какие навыки проверить у семиклассника","I saw him yesterday"),("за 2–3 месяца: месяц на систему времён","восстановят систему времён за четверть")),
        "blog-probely-po-anglijskomu-8-klass": (("Английский относится к предметам по выбору","электронное письмо объёмом 100–120 слов","К ОГЭ в Фоксинбурге готовим индивидуально."),("Формат осваивается за 10–12 писем","за 2 месяца закрывают фундамент")),
        "blog": (("Пробелы по английскому в 5 классе: почему появляются и как помочь","Как помочь шестикласснику с английским"),()),
    }
    for route,(expected,forbidden) in middle_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale middle-school learning copy"))
    print("Four middle-school guides and blog index verified")
    preschool_checks={
        "blog-chto-dolzhen-umet-rebenok-pered-1-klassom": (("Что полезно уметь ребёнку перед первым классом","не обязательные требования для зачисления","7 000 ₽"),("просидеть 30–35 минут","закрываются спокойно, в игровом формате")),
        "blog-chto-dolzhen-znat-pervoklassnik": (("Что полезно знать ребёнку перед первым классом","Актуальные правила приёма узнавайте у выбранной школы"),("школа обязана принять любого ребёнка","по ФГОС школа принимает")),
        "blog-gotov-li-rebenok-k-shkole": (("Не нужно подсчитывать выполненные пункты","Когда полезна дополнительная поддержка"),("9–10 — всё в порядке","Красные флаги")),
        "blog-podgotovka-k-shkole-matematika-i-gramota": (("Математика: с чего начать","7 000 ₽"),("Педагоги первого класса единодушны","плюс английский как бонус")),
        "blog": (("Что полезно уметь ребёнку перед первым классом","Что полезно знать ребёнку перед первым классом"),()),
    }
    for route,(expected,forbidden) in preschool_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale school readiness copy"))
    print("Four preschool guides and blog index verified")
    vpr_checks={
        "blog-kak-podgotovit-k-vpr": (("приказу Рособрнадзора № 901","на основе случайного выбора","Специальная подготовка нужна не всем"),("Обязательно в 4 классе","Результат влияет на отметку, но не на аттестат")),
        "blog-chto-takoe-vpr": (("с 19 апреля по 21 мая","4–8 и 10 классов","могут использовать результаты для промежуточной аттестации"),("не является основанием для оставления на второй год","Напрямую — нет")),
        "blog": (("Что такое ВПР по английскому: предметы и сроки на 2027 год",),()),
    }
    for route,(expected,forbidden) in vpr_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale VPR requirements"))
    print("Current VPR 2027 scope and assessment guidance verified")
    parent_checks={
        "blog-anglijskij-v-5-klasse-chto-zhdat": (("Английский в пятом классе: как помочь ребёнку освоиться","Пять навыков, которые стоит проверить","Как реагировать на оценки"),("факультативным по духу","вытянет оценки ко второй четверти","саботировать предмет годами")),
        "blog-rebenok-ne-ponimaet-anglijskij-v-shkole": (("Ребёнок не понимает английский в школе: как помочь дома","Пример плана на три месяца","три месяца — только пример плана, а не обещание результата"),("открываем уши","перезапуск, а не финиш","закрыть базу")),
        "blog": (("Английский в пятом классе: как помочь ребёнку освоиться","Ребёнок не понимает английский в школе: как помочь дома"),()),
    }
    for route,(expected,forbidden) in parent_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale advice for parents"))
    print("Two parent guides and blog index verified")
    support_checks={
        "blog-domashka-po-anglijskomu-roditel-bez-yazyka": (("1. Помогите организовать занятия","2. Повторяйте вместе знакомые слова","3. Помогите проверить письменное задание"),("родительская поддержка упирается в потолок","норма для младших школьников — 20–30 минут","ответ методистов однозначен")),
        "blog-rebenok-stesnyaetsya": (("Почему ребёнку может быть трудно говорить","Когда стоит поговорить с преподавателем","мини-группах до 7 человек"),("за несколько месяцев регулярных занятий","страх ошибки не включается")),
        "blog-motivaciya-rebenka": (("Шесть способов поддержать интерес","Когда стоит обсудить формат занятий","Группы до 7 человек"),("6 приёмов, которые реально работают","дальше чинится не мотивация")),
        "blog-kak-priuchit-rebenka": (("Как познакомить ребёнка с английским дома","Идеи для домашних занятий","Единого срока, за который все дети начнут говорить, нет"),("первые 3–6 месяцев регулярного контакта","это нормальная стадия, называемая периодом молчания")),
        "blog": (("Как заинтересовать ребёнка английским языком","Как познакомить ребёнка с английским дома"),()),
    }
    for route,(expected,forbidden) in support_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale parent support advice"))
    print("Four parent support guides and blog index verified")
    current_vpr_checks={
        "blog-struktura-vpr-anglijskij": (("ВПР в 10 классе","до 45 минут","Одиннадцатый класс в этом расписании ВПР не указан."),("ВПР в 11 классе: кому и зачем","с 5 класса говорение входит в работу")),
        "blog-vpr-anglijskij-5-klass": (("ВПР по английскому в 5 классе: задания и подготовка","отведён один урок, до 45 минут","Пример плана повторения на месяц"),("60–90 минут","треть потерь")),
        "blog-vpr-po-anglijskomu-4-klass": (("В 2027 году на работу по иностранному языку в четвёртом классе предусмотрен один урок продолжительностью до 45 минут.","не официальный вариант ВПР"),("10 минут аудио в день за пару недель заметно поднимают результат",)),
        "blog-vpr-zadaniya": (("иностранный язык могут назначить по случайному выбору в 4–8 и 10 классах","Где искать материалы для подготовки"),("отметка за ВПР не влияет на аттестат и годовую оценку","Обычно достаточно 1,5–2 месяцев")),
        "blog-kogda-vpr-2026": (("Когда пишут ВПР по английскому весной 2027 года","с 19 апреля по 21 мая 2027 года","федеральный организатор, а не школа"),("Типичные окна: чего ждать в 2026 году","4–8 и 10–11 классы")),
        "blog": (("Когда пишут ВПР по английскому весной 2027 года","ВПР по английскому в 5 классе: задания и подготовка"),("Когда пишут ВПР по английскому в 2026 году: сроки и даты",)),
    }
    for route,(expected,forbidden) in current_vpr_checks.items():
        source=(root/route/"index.html").read_text()
        if not all(x in source for x in expected) or any(x in source for x in forbidden):
            bad.append((route,"stale VPR schedule or class guidance"))
    print("Five VPR guidance pages and blog index reviewed against 2027 schedule")
    ctr_months=(root/"blog-mesyacy-na-anglijskom"/"index.html").read_text()
    ctr_age=(root/"blog-vozrast-na-anglijskom"/"index.html").read_text()
    ctr_criteria=(root/"blog-kriterii-oge-anglijskij"/"index.html").read_text()
    month_block=re.search(r'data-ctr-practice="months">(.*?)</div>',ctr_months,re.S)
    age_block=re.search(r'data-ctr-practice="age">(.*?)</table>',ctr_age,re.S)
    if not month_block or month_block.group(1).count("<details>")!=4 or "on March 8" not in month_block.group(1):
        bad.append(("blog-mesyacy-na-anglijskom","missing four native month practice questions"))
    if not age_block or age_block.group(1).count('scope="row"')!=4 or not all(x in age_block.group(1) for x in ("I am ten years old.","He is nine.","She is eight.","They are eleven.")):
        bad.append(("blog-vozrast-na-anglijskom","incomplete age examples"))
    if 'data-ctr-practice="age-dialogues"' not in ctr_age or 'попробуйте первый онлайн-урок бесплатно' not in ctr_age or 'href="/blog-mne-10-let-na-anglijskom"' not in ctr_age or 'data-ctr-practice="age-self-check"' not in ctr_age:
        bad.append(("blog-vozrast-na-anglijskom","missing dialogue/online next step"))
    if '<title>Критерии оценивания ОГЭ по английскому 2027:' not in ctr_criteria:
        bad.append(("blog-kriterii-oge-anglijskij","stale search title"))
    exam_search={
        "blog-struktura-ege-anglijskij": ("Структура ЕГЭ по английскому 2027: 42 задания, 82 балла", "аудирование — 9 заданий (12 баллов)", "чтение — 9 заданий (12 баллов)", "грамматика и лексика — 18 заданий (18 баллов)", "письменная речь — 2 задания (20 баллов)", "https://fipi.ru/ege/demoversii-specifikacii-kodifikatory"),
        "blog-struktura-oge-anglijskij": ("Структура ОГЭ по английскому 2027: 38 заданий, 68 баллов", "аудирование — 11 заданий (15 баллов)", "чтение — 8 заданий (13 баллов)", "грамматика и лексика — 15 заданий (15 баллов)", "письмо — 1 задание (10 баллов)", "https://fipi.ru/oge/demoversii-specifikacii-kodifikatory"),
        "ege-anglijskij": ("Подготовка к ЕГЭ по английскому онлайн и в Долгопрудном", "по английскому онлайн и очно</h1>", "индивидуальные занятия онлайн по России", "2 500 ₽ за 60 минут", "Записаться на бесплатную диагностику", 'data-fxb-subject="Подготовка к ЕГЭ по английскому"'),
        "blog": ("Структура ЕГЭ по английскому 2027: 42 задания, 82 балла", "Структура ОГЭ по английскому 2027: 38 заданий, 68 баллов"),
    }
    for route, expected in exam_search.items():
        source=(root/route/"index.html").read_text()
        for term in expected:
            if term not in source:
                bad.append((route,"missing current exam information: "+term))
    print("CTR practice and current exam search metadata checked")
    print("Rendered example headings checked on 26 letter pages")
    print("Rendered grammar examples checked on 100 number pages")
    print(f"Public editorial terminology checked on {n} HTML pages")
    if bad:
        for row in bad: print(*row,sep=": ")
        raise SystemExit(1)
