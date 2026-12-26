"""Reading-first editorial templates for existing measured online parent articles."""
import re,json
from website_online_hub import CSS,esc,heading,action,MODAL
import parent_lessons
TITLES={
 "blog-present-simple-dlya-roditelej":"Как объяснить ребёнку Present Simple",
 "blog-frazy-na-anglijskom-dlya-detej":"40 английских фраз для детей",
 "blog-skolko-slov-shkolniku":"Сколько английских слов должен знать школьник",
 "blog-kak-prohodit-urok-onlajn":"Как проходит онлайн-урок английского",
 "blog-onlajn-podgotovka-k-oge-anglijskij":"Подготовка к ОГЭ по английскому онлайн",
 "blog-skolko-stoyat-onlajn-zanyatiya-anglijskim":"Сколько стоит английский онлайн для детей",
 "blog-onlajn-anglijskij-chasovye-poyasa":"Как выбрать время онлайн-урока",
 "blog-kak-vybrat-onlajn-shkolu-anglijskogo":"Как выбрать онлайн-школу английского",
 "blog-vpr-po-anglijskomu-4-klass":"ВПР по английскому в 4 классе",
 "blog-present-simple-detyam":"Present Simple для детей",
 "blog-vremena-dlya-shkolnikov":"Английские времена для школьников",
 "blog-transkripciya-dlya-detej":"Английская транскрипция для детей",
}
SUPPORTED_TITLES={**TITLES, **parent_lessons.TITLES}
ARTICLE_CSS="""<style>
#fxb-page.foxi-article-v2 .fh-article-hero{padding:clamp(36px,6vw,82px) 0;background:#faf7f2}
#fxb-page.foxi-article-v2 .fh-article-hero h1{font-size:clamp(33px,5vw,58px);line-height:1.1;letter-spacing:-.035em}
#fxb-page.foxi-article-v2 .fh-article-hero .fh-wrap{max-width:1000px}
#fxb-page.foxi-article-v2 .fh-article-meta{display:flex;flex-wrap:wrap;gap:8px 16px;color:#6c617d;font-size:14px;margin:16px 0}
#fxb-page.foxi-article-v2 .fh-article-toc{border:1px solid #e3d9ec;background:#fff;border-radius:18px;padding:18px 22px;margin-top:24px}
#fxb-page.foxi-article-v2 .fh-article-toc:focus-within{outline:2px solid #694095}
#fxb-page.foxi-article-v2 .fh-article-toc summary{font-weight:750;font-size:17px;cursor:pointer;min-height:44px;padding:8px 0}
#fxb-page.foxi-article-v2 .fh-article-toc ol{display:grid;gap:4px;padding-left:20px;margin:0}
#fxb-page.foxi-article-v2 .fh-article-toc a{display:inline-block;padding:7px 0;text-decoration:underline;text-underline-offset:3px}
#fxb-page.foxi-article-v2 .fh-reading{max-width:850px;margin:0 auto;width:100%;min-width:0}
#fxb-page.foxi-article-v2 .fxb-article-body{max-width:none;width:100%;font-size:17px;line-height:1.7;color:#3b3448}
#fxb-page.foxi-article-v2 .fxb-article-body p{font-size:clamp(16px,1.6vw,18px);line-height:1.7;color:#423849;margin:0 0 16px;max-width:70ch}
#fxb-page.foxi-article-v2 .fxb-article-body h2{font-size:clamp(24px,3vw,34px);line-height:1.2;margin:44px 0 18px;padding-top:26px;border-top:1px solid #e8e0ef;color:#302040;letter-spacing:-.025em}
#fxb-page.foxi-article-v2 .fxb-article-body h3{font-size:20px;line-height:1.3;color:#302040;margin:23px 0 12px}
#fxb-page.foxi-article-v2 .fxb-article-body ul,#fxb-page.foxi-article-v2 .fxb-article-body ol{margin:14px 0 24px;padding:18px 20px 18px 38px;border:1px solid #e6dfeb;border-radius:14px;background:#f8f5fa;max-width:100%}
#fxb-page.foxi-article-v2 .fxb-article-body li{line-height:1.6;margin-bottom:9px;font-size:16px}
#fxb-page.foxi-article-v2 .fxb-article-body li:last-child{margin-bottom:0}
#fxb-page.foxi-article-v2 .fxb-article-body a{color:#6e2b9b;text-underline-offset:3px}
#fxb-page.foxi-article-v2 .fxb-article-body p[data-seo-online],#fxb-page.foxi-article-v2 .fxb-article-body p[data-seo-opportunity]{background:#f5f0fb;border:1px solid #dfd3eb;border-radius:14px;padding:16px 18px;font-size:16px}
#fxb-page.foxi-article-v2 .fxb-article-figure{margin:24px 0;overflow:hidden;border-radius:18px;background:#faf8f4}
#fxb-page.foxi-article-v2 .fxb-article-figure img{display:block;width:100%;height:auto;aspect-ratio:7/4;object-fit:cover}
#fxb-page.foxi-article-v2 .fxb-article-figure figcaption{padding:12px 16px;color:#62556d;font-size:13px}
#fxb-page.foxi-article-v2 .fxb-article-body .fxb-lm-grid img{height:auto}
#fxb-page.foxi-article-v2 .fxb-article-body table{display:block;overflow-x:auto;max-width:100%;border-collapse:collapse}
#fxb-page.foxi-article-v2 .fxb-article-body th,#fxb-page.foxi-article-v2 .fxb-article-body td{padding:12px;border:1px solid #e4dceb;vertical-align:top;line-height:1.55;font-size:15px}
#fxb-page.foxi-article-v2 .fxb-article-body th{background:#f2ebf9;color:#302040;text-align:left}
#fxb-page.foxi-article-v2 .fxb-article-body blockquote{border-left:4px solid #8353a7;background:#f8f5fa;border-radius:0 12px 12px 0;padding:17px 20px;margin:20px 0}
#fxb-page.foxi-article-v2 .fxb-related{max-width:none;width:100%;margin:0}
#fxb-page.foxi-article-v2 .fh-reading-anchor{display:block;scroll-margin-top:90px}
@media(max-width:660px){#fxb-page.foxi-article-v2 .fxb-article-body h2{margin:32px 0 14px;padding-top:20px}#fxb-page.foxi-article-v2 .fxb-article-body ul,#fxb-page.foxi-article-v2 .fxb-article-body ol{padding:14px 16px 14px 30px}}
</style>"""
def render(legacy,alias):
    if 'foxi-article-v2' in legacy:return legacy
    if alias not in SUPPORTED_TITLES or legacy.count(MODAL)!=1:raise ValueError("Unexpected article or modal")
    original,modal=legacy.split(MODAL)
    schemas=re.findall(r'<script type="application/ld\+json">.*?</script>',original,re.S)
    if len(schemas)!=(3 if alias in parent_lessons.TITLES else 4):raise ValueError("Unexpected article schema count")
    qa=next(json.loads(re.search(r'>(.*)</script>',s,re.S).group(1)) for s in schemas if '"FAQPage"' in s)
    faq="".join(f'<details class="fh-detail"><summary>{esc(x["name"])}</summary><div class="fh-detail-body"><p>{esc(x["acceptedAnswer"]["text"])}</p></div></details>' for x in qa["mainEntity"])
    meta=re.search(r'<div class="fxb-article-meta">(.*?)</div>',original,re.S).group(1)
    i=original.index('<div class="fxb-article-body">');j=original.index('<div class="fxb-related">',i)
    body=original[i:j].strip()
    if not body.endswith("</div>"):raise ValueError("Missing article body close")
    body=re.sub(r'<script type="application/ld\+json">.*?</script>','',body,flags=re.S)
    # Break only long plain-text paragraphs at an existing sentence boundary.
    # Inline markup, links, tables and all exact H2 insertion anchors remain unchanged.
    def split_plain(m):
        value=m.group(1)
        if len(value)<=300:
            return m.group(0)
        cuts=[x.end() for x in re.finditer(r'[.!?]\s+(?=[А-ЯЁA-Z])',value) if 90<x.end()<len(value)-70]
        if not cuts:
            return m.group(0)
        cut=min(cuts,key=lambda x:abs(x-len(value)/2))
        return '<p>'+value[:cut].rstrip()+'</p><p>'+value[cut:].lstrip()+'</p>'
    body=re.sub(r'<p>([^<>]+)</p>',split_plain,body)
    toc=[]
    def add_anchor(m):
        idx=len(toc)+1;label=re.sub(r'<[^>]+>','',m.group(1));toc.append(f'<li><a href="#read-{idx}">{label}</a></li>')
        return f'<span id="read-{idx}" class="fh-reading-anchor" aria-hidden="true"></span>'+m.group(0)
    body=re.sub(r'<h2>(.*?)</h2>',add_anchor,body,flags=re.S)
    rel=re.search(r'<div class="fxb-related-list">(.*?)</div>',original[j:],re.S).group(1)
    # Existing links retained literally in the related section.
    rel=re.sub(r'</a>', ' <span aria-hidden="true">→</span></a>',rel)
    return '<div id="fxb-page" class="foxi-hub-v2 foxi-article-v2">'+CSS+ARTICLE_CSS+f'''<main class="fh">
<section class="fh-article-hero"><div class="fh-wrap"><nav class="fh-crumbs" aria-label="Навигация"><a href="/">Главная</a><span aria-hidden="true">/</span><a href="/blog">Блог</a><span aria-hidden="true">/</span><span>Родителям</span></nav><span class="fh-label">Фоксинбург · полезные материалы</span><h1>{esc(SUPPORTED_TITLES[alias])}</h1><div class="fh-article-meta">{meta}</div><div class="fh-actions"><a class="fh-button fh-button-secondary" href="#article-reading">Читать статью ↓</a><a class="fh-button fh-button-primary" href="/online-zanyatiya">Посмотреть онлайн-программы</a></div><details class="fh-article-toc"><summary>В этой статье</summary><ol>{"".join(toc)}</ol></details></div></section>
<section class="fh-section" id="article-reading"><div class="fh-wrap"><div class="fh-reading">{body}</div></div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap"><div class="fh-reading"><div class="fxb-related">{heading("Читайте также","Полезные материалы")}<div class="fh-useful">{rel}</div></div></div></div></section>
<section class="fh-section"><div class="fh-wrap"><div class="fh-reading">{heading("Вопросы и ответы","Частые вопросы")}<div class="fh-faq">{faq}</div></div></div></section>
<section class="fh-final" id="fxb-cta"><div class="fh-wrap fh-final-layout"><div><h2>Попробуйте живой онлайн-урок бесплатно</h2><p>Если нужно определить уровень ребёнка, методист поможет подобрать программу на бесплатной диагностике.</p></div><div class="fh-actions"><a class="fh-button fh-button-primary" href="/online-zanyatiya">Узнать об онлайн-занятиях</a>{action("Бесплатная диагностика","Бесплатная диагностика",False,"Блог")}<a class="fh-contact" href="https://max.ru/id611904726658_bot" target="_blank" rel="noopener">Написать в Max</a></div></div></section></main></div>'''+''.join(schemas)+MODAL+modal

