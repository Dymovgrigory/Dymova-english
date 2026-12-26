"""Editorial online-school landing page. Only /online-zanyatiya.
Preserves the existing verified application modal verbatim, and FAQ/video
structured data from the source landing. No new tracking or booking logic.
"""
import json
import re
from html import escape

ROOT = '<div id="fxb-page" class="fxb-online foxi-hub-v2">'
MODAL = '<!--FXB-ZAYAVKA-START-->'
TRIAL_SUBJECT = 'Первое бесплатное пробное занятие онлайн'
DIAG_SUBJECT = 'Онлайн-школа: диагностика (хаб)'
AGE_INTRO = '<p class="fxo-sub">Для каждого возраста своя программа. Точную ступень назовёт методист на бесплатной диагностике.</p>'

CSS = r"""<style>
#fxb-page.foxi-hub-v2{--fh-ink:#251d35;--fh-muted:#625a70;--fh-plum:#392852;--fh-accent:#662d92;--fh-yellow:#f5ed75;--fh-paper:#fbf9f5;--fh-tint:#f6f2fa;--fh-line:#e7e0ec;--fh-radius:20px;--fh-gap:clamp(16px,2.6vw,32px);color:var(--fh-ink);background:#fff;font-family:Montserrat,Arial,sans-serif}
#fxb-page.foxi-hub-v2 .fh{isolation:isolate}
#fxb-page.foxi-hub-v2 .fh *,#fxb-page.foxi-hub-v2 .fh *::before,#fxb-page.foxi-hub-v2 .fh *::after{box-sizing:border-box}
#fxb-page.foxi-hub-v2 .fh :where(h1,h2,h3,p,figure,ul,ol,dl){margin:0;padding:0}
#fxb-page.foxi-hub-v2 .fh :where(h1,h2,h3){color:var(--fh-plum);letter-spacing:-.03em;line-height:1.15;font-weight:800}
#fxb-page.foxi-hub-v2 .fh :where(p,li,dd){font-size:16px;line-height:1.6;color:var(--fh-muted);overflow-wrap:break-word}
#fxb-page.foxi-hub-v2 .fh :where(a,summary,button):focus-visible{outline:3px solid #9b65ca;outline-offset:3px}
#fxb-page.foxi-hub-v2 .fh a{color:var(--fh-accent)}
#fxb-page.foxi-hub-v2 .fh-wrap{width:min(100%,1180px);margin-inline:auto;padding-inline:clamp(18px,4vw,36px)}
#fxb-page.foxi-hub-v2 .fh-section{padding-block:clamp(46px,6.5vw,88px)}
#fxb-page.foxi-hub-v2 .fh-section.fh-tinted{background:var(--fh-tint)}
#fxb-page.foxi-hub-v2 .fh-head{max-width:66ch;margin-bottom:clamp(22px,4vw,38px)}
#fxb-page.foxi-hub-v2 .fh-head h2{font-size:clamp(27px,3.4vw,42px);margin-bottom:12px}
#fxb-page.foxi-hub-v2 .fh-head p{font-size:clamp(16px,1.5vw,18px)}
#fxb-page.foxi-hub-v2 .fh-label{display:inline-flex;align-items:center;gap:8px;color:var(--fh-accent);font-size:12px;line-height:1.45;font-weight:750;letter-spacing:.055em;margin-bottom:12px}
#fxb-page.foxi-hub-v2 .fh-label::before{content:"";width:8px;height:8px;background:var(--fh-accent);border-radius:3px;flex:none}
#fxb-page.foxi-hub-v2 .fh-hero{background:var(--fh-paper);padding:clamp(28px,5.5vw,72px) 0 clamp(44px,6vw,84px);border-bottom:1px solid #eee9e3}
#fxb-page.foxi-hub-v2 .fh-hero-grid{display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,.92fr);gap:clamp(28px,5vw,64px);align-items:center}
#fxb-page.foxi-hub-v2 .fh-hero h1{font-size:clamp(35px,4.7vw,62px);line-height:1.075;font-weight:850;margin:0 0 18px;text-wrap:balance}
#fxb-page.foxi-hub-v2 .fh-hero h1 span{color:var(--fh-accent)}
#fxb-page.foxi-hub-v2 .fh-hero .fh-lead{font-size:clamp(16px,1.5vw,19px);max-width:48ch;line-height:1.58}
#fxb-page.foxi-hub-v2 .fh-crumbs{display:flex;align-items:center;gap:8px;flex-wrap:wrap;color:var(--fh-muted);font-size:12px;margin-bottom:18px}
#fxb-page.foxi-hub-v2 .fh-crumbs a{color:inherit;text-underline-offset:3px}
#fxb-page.foxi-hub-v2 .fh-facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:25px 0 22px}
#fxb-page.foxi-hub-v2 .fh-fact{min-width:0;border-top:2px solid #ded2e9;padding:12px 4px 0 0}
#fxb-page.foxi-hub-v2 .fh-fact strong{display:block;font-size:clamp(19px,2.15vw,27px);line-height:1.12;color:var(--fh-plum);font-weight:850;white-space:normal}
#fxb-page.foxi-hub-v2 .fh-fact span{display:block;color:var(--fh-muted);font-size:12px;line-height:1.35;margin-top:6px}
#fxb-page.foxi-hub-v2 .fh-actions{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
#fxb-page.foxi-hub-v2 .fh-button{display:inline-flex;align-items:center;justify-content:center;min-height:50px;border-radius:12px;border:1px solid transparent;padding:12px 19px;max-width:100%;font-size:15px;line-height:1.35;font-weight:800;white-space:normal;text-decoration:none;text-align:center;cursor:pointer;transition:background .15s,border-color .15s}
#fxb-page.foxi-hub-v2 .fh-button-primary{background:var(--fh-yellow);color:#261a32;border-color:#e4db63}
#fxb-page.foxi-hub-v2 .fh-button-primary:hover{background:#fff49c;border-color:#d8c94e}
#fxb-page.foxi-hub-v2 .fh-button-secondary{color:var(--fh-plum);background:#fff;border-color:#d8cde3}
#fxb-page.foxi-hub-v2 .fh-button-secondary:hover{background:#f3edf8}
#fxb-page.foxi-hub-v2 .fh-note{font-size:13px;line-height:1.5;margin-top:12px;color:var(--fh-muted)}
#fxb-page.foxi-hub-v2 .fh-hero-art{min-width:0;position:relative;isolation:isolate;border-radius:26px;overflow:hidden;background:#f0e8dc;border:1px solid #ede3d5}
#fxb-page.foxi-hub-v2 .fh-hero-art img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}
#fxb-page.foxi-hub-v2 .fh-hero-art figcaption{position:relative;background:#fff;padding:14px 18px;border-top:1px solid #e8ddd0;font-size:13px;line-height:1.4;color:var(--fh-muted)}
#fxb-page.foxi-hub-v2 .fh-grid{display:grid;gap:var(--fh-gap);align-items:stretch;grid-template-columns:repeat(4,minmax(0,1fr))}
#fxb-page.foxi-hub-v2 .fh-age{display:flex;min-width:0;flex-direction:column;border:1px solid var(--fh-line);border-radius:var(--fh-radius);overflow:hidden;background:white;text-decoration:none;color:var(--fh-ink);transition:border-color .15s}
#fxb-page.foxi-hub-v2 .fh-age:hover{border-color:#bba4d3}
#fxb-page.foxi-hub-v2 .fh-age img{width:100%;aspect-ratio:16/11;object-fit:cover;display:block;background:#f3edf6}
#fxb-page.foxi-hub-v2 .fh-age-content{display:flex;flex-direction:column;gap:7px;flex:1;padding:18px;min-width:0}
#fxb-page.foxi-hub-v2 .fh-age h3{font-size:23px;line-height:1.18}
#fxb-page.foxi-hub-v2 .fh-age p{font-size:14px;line-height:1.5}
#fxb-page.foxi-hub-v2 .fh-age-meta{font-size:12px;font-weight:700;color:var(--fh-accent)}
#fxb-page.foxi-hub-v2 .fh-age-arrow{display:inline-flex;align-items:center;gap:7px;margin-top:auto;padding-top:8px;color:var(--fh-accent);font-weight:800;font-size:14px;min-height:32px}
#fxb-page.foxi-hub-v2 .fh-age-extra{margin-top:24px;border-top:1px solid var(--fh-line);padding-top:20px}
#fxb-page.foxi-hub-v2 .fh-age-extra p{font-weight:650;color:var(--fh-plum);font-size:14px;margin-bottom:12px}
#fxb-page.foxi-hub-v2 .fh-pills{display:flex;flex-wrap:wrap;gap:8px;list-style:none}
#fxb-page.foxi-hub-v2 .fh-pills a{display:inline-flex;align-items:center;min-height:44px;border:1px solid var(--fh-line);border-radius:10px;padding:7px 16px;text-decoration:none;font-size:14px;font-weight:700;background:#fff}
#fxb-page.foxi-hub-v2 .fh-pills a:hover{border-color:var(--fh-accent)}
#fxb-page.foxi-hub-v2 .fh-head [data-seo-online="hub"]{margin-top:14px;padding:12px 16px;border-left:3px solid #a98ac2;background:#fcf9fd;font-size:14px;max-width:66ch}
#fxb-page.foxi-hub-v2 .fh-head [data-seo-online="hub"] a{text-underline-offset:3px;font-weight:650}
#fxb-page.foxi-hub-v2 .fh-lesson{display:grid;grid-template-columns:minmax(0,.88fr) minmax(0,1.12fr);gap:clamp(24px,5vw,60px);align-items:center}
#fxb-page.foxi-hub-v2 .fh-media-art{border-radius:24px;overflow:hidden;border:1px solid var(--fh-line);background:#fff}
#fxb-page.foxi-hub-v2 .fh-media-art img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover}
#fxb-page.foxi-hub-v2 .fh-lesson-list{list-style:none;display:grid;gap:0}
#fxb-page.foxi-hub-v2 .fh-lesson-list li{display:grid;grid-template-columns:36px minmax(0,1fr);gap:14px;padding:15px 0;border-bottom:1px solid var(--fh-line)}
#fxb-page.foxi-hub-v2 .fh-lesson-list li:first-child{padding-top:0}
#fxb-page.foxi-hub-v2 .fh-lesson-list li:last-child{border:0;padding-bottom:0}
#fxb-page.foxi-hub-v2 .fh-step-number{color:var(--fh-accent);background:#ede5f4;border-radius:10px;font-weight:850;display:grid;place-items:center;width:36px;height:36px;font-size:14px}
#fxb-page.foxi-hub-v2 .fh-lesson-list strong{display:block;color:var(--fh-plum);font-size:17px;line-height:1.35;margin-bottom:4px}
#fxb-page.foxi-hub-v2 .fh-lesson-list p{font-size:14px;line-height:1.5}
#fxb-page.foxi-hub-v2 .fh-video-grid{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,.8fr);gap:24px;align-items:start}
#fxb-page.foxi-hub-v2 .fh-video-main{margin:0;min-width:0;border:1px solid var(--fh-line);border-radius:var(--fh-radius);overflow:hidden;background:#fff}
#fxb-page.foxi-hub-v2 .fh-video-main video{display:block;width:100%;aspect-ratio:16/9;background:#271d34;object-fit:contain}
#fxb-page.foxi-hub-v2 .fh-video-main figcaption{padding:16px 18px;font-size:14px;font-weight:700;color:var(--fh-plum)}
#fxb-page.foxi-hub-v2 .fh-video-main figcaption a{display:block;margin-top:7px;font-size:13px;text-underline-offset:3px}
#fxb-page.foxi-hub-v2 .fh-video-list{display:grid;gap:10px}
#fxb-page.foxi-hub-v2 .fh-video-list a{display:grid;grid-template-columns:100px minmax(0,1fr);gap:13px;align-items:center;background:#fff;border:1px solid var(--fh-line);border-radius:12px;padding:8px;text-decoration:none;color:var(--fh-ink)}
#fxb-page.foxi-hub-v2 .fh-video-list img{width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:8px}
#fxb-page.foxi-hub-v2 .fh-video-list span{font-size:13px;font-weight:650;line-height:1.4;min-width:0;overflow-wrap:break-word}
#fxb-page.foxi-hub-v2 .fh-video-list a:hover{border-color:#bba4d3}
#fxb-page.foxi-hub-v2 .fh-proof-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
#fxb-page.foxi-hub-v2 .fh-proof{min-width:0;background:var(--fh-paper);border:1px solid #eee7e0;border-radius:var(--fh-radius);padding:clamp(20px,3vw,28px);display:flex;flex-direction:column;gap:10px}
#fxb-page.foxi-hub-v2 .fh-proof h3{font-size:21px;line-height:1.25}
#fxb-page.foxi-hub-v2 .fh-proof p{font-size:15px;line-height:1.55}
#fxb-page.foxi-hub-v2 .fh-proof-tag{color:var(--fh-accent);font-size:12px;font-weight:800}
#fxb-page.foxi-hub-v2 .fh-program-list{display:grid;gap:10px}
#fxb-page.foxi-hub-v2 .fh-detail{border:1px solid var(--fh-line);border-radius:14px;background:#fff;overflow:hidden}
#fxb-page.foxi-hub-v2 .fh-detail summary{list-style:none;display:grid;grid-template-columns:minmax(0,1fr) 32px;gap:12px;align-items:center;padding:18px 20px;min-height:60px;cursor:pointer;color:var(--fh-plum);font-size:16px;font-weight:800;line-height:1.45}
#fxb-page.foxi-hub-v2 .fh-detail summary::-webkit-details-marker{display:none}
#fxb-page.foxi-hub-v2 .fh-detail summary::after{content:"+";display:grid;place-items:center;width:30px;height:30px;background:#f0eaf7;border-radius:8px;color:var(--fh-accent);font-size:21px;font-weight:600}
#fxb-page.foxi-hub-v2 .fh-detail[open] summary::after{content:"−"}
#fxb-page.foxi-hub-v2 .fh-detail-body{padding:0 20px 20px}
#fxb-page.foxi-hub-v2 .fh-program-list .fh-detail-body{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
#fxb-page.foxi-hub-v2 .fh-level{border:1px solid var(--fh-line);border-radius:12px;padding:14px;min-width:0}
#fxb-page.foxi-hub-v2 .fh-level strong{font-size:15px;color:var(--fh-plum)}
#fxb-page.foxi-hub-v2 .fh-level small{display:block;color:var(--fh-accent);font-size:12px;font-weight:700;margin:4px 0 8px}
#fxb-page.foxi-hub-v2 .fh-level p{font-size:14px;line-height:1.5}
#fxb-page.foxi-hub-v2 .fh-price-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
#fxb-page.foxi-hub-v2 .fh-price{padding:24px;border:1px solid var(--fh-line);border-radius:var(--fh-radius);min-width:0;background:#fff;display:flex;flex-direction:column;gap:10px}
#fxb-page.foxi-hub-v2 .fh-price-prime{border:2px solid #8351b4;background:#fcfaff;padding:23px}
#fxb-page.foxi-hub-v2 .fh-price h3{font-size:20px}
#fxb-page.foxi-hub-v2 .fh-price-number{font-size:clamp(28px,3vw,38px);font-weight:850;color:var(--fh-plum);line-height:1.15;letter-spacing:-.04em;white-space:normal}
#fxb-page.foxi-hub-v2 .fh-price-number small{font-size:14px;color:var(--fh-muted);font-weight:600;letter-spacing:0}
#fxb-page.foxi-hub-v2 .fh-price p{font-size:14px;line-height:1.55}
#fxb-page.foxi-hub-v2 .fh-free-box{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:20px;margin-top:20px;background:#f2ecf7;border:1px solid #e1d5ed;border-radius:var(--fh-radius);padding:clamp(18px,3vw,26px)}
#fxb-page.foxi-hub-v2 .fh-free-box h3{font-size:20px;margin-bottom:6px}
#fxb-page.foxi-hub-v2 .fh-free-box p{font-size:14px}
#fxb-page.foxi-hub-v2 .fh-start-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;list-style:none}
#fxb-page.foxi-hub-v2 .fh-start-card{position:relative;display:flex;flex-direction:column;gap:10px;background:white;border-top:3px solid #d1bcdf;padding:20px 16px 0 0;min-width:0}
#fxb-page.foxi-hub-v2 .fh-start-card h3{font-size:20px}
#fxb-page.foxi-hub-v2 .fh-start-card p{font-size:14px}
#fxb-page.foxi-hub-v2 .fh-faq{max-width:900px;display:grid;gap:10px}
#fxb-page.foxi-hub-v2 .fh-faq .fh-detail-body p{font-size:15px;line-height:1.65}
#fxb-page.foxi-hub-v2 .fh-useful{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
#fxb-page.foxi-hub-v2 .fh-useful a{min-height:54px;background:white;border:1px solid var(--fh-line);border-radius:12px;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:14px;color:var(--fh-plum);font-size:14px;font-weight:700;text-decoration:none;line-height:1.45}
#fxb-page.foxi-hub-v2 .fh-useful a:hover{border-color:var(--fh-accent)}
#fxb-page.foxi-hub-v2 .fh-final{padding-block:clamp(34px,5.5vw,70px);background:#392852;color:white}
#fxb-page.foxi-hub-v2 .fh-final-layout{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:clamp(24px,4vw,64px);align-items:center}
#fxb-page.foxi-hub-v2 .fh-final h2{font-size:clamp(26px,3vw,40px);color:white;margin-bottom:10px}
#fxb-page.foxi-hub-v2 .fh-final p{color:#efe9f5;max-width:58ch}
#fxb-page.foxi-hub-v2 .fh-final .fh-actions{display:grid;grid-template-columns:minmax(0,1fr);align-items:stretch;gap:10px;min-width:0;width:100%;max-width:520px;justify-self:end}
#fxb-page.foxi-hub-v2 .fh-final a.fh-contact{color:white;font-size:14px;min-height:44px;display:inline-flex;align-items:center;justify-content:center;text-underline-offset:4px}
@media(max-width:900px){
#fxb-page.foxi-hub-v2 .fh-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
#fxb-page.foxi-hub-v2 .fh-hero-grid,#fxb-page.foxi-hub-v2 .fh-video-grid,#fxb-page.foxi-hub-v2 .fh-lesson{gap:24px}
#fxb-page.foxi-hub-v2 .fh-price-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
#fxb-page.foxi-hub-v2 .fh-final-layout{grid-template-columns:1fr}
#fxb-page.foxi-hub-v2 .fh-final .fh-actions{justify-self:start}
}
@media(max-width:660px){
body:has(#fxb-page.foxi-hub-v2) #fxb-shapka .fxb-contacts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr)) auto;gap:2px 3px;padding:2px 0 10px}
body:has(#fxb-page.foxi-hub-v2) #fxb-shapka .fxb-contacts-group{width:100%;min-width:0}
body:has(#fxb-page.foxi-hub-v2) #fxb-shapka .fxb-contacts .fxb-addr,body:has(#fxb-page.foxi-hub-v2) #fxb-shapka .fxb-hours{display:none}
body:has(#fxb-page.foxi-hub-v2) #fxb-shapka .fxb-tel{display:flex;align-items:center;min-height:34px;color:#fff;background:none;font-size:12px;padding:3px 5px;white-space:nowrap}
body:has(#fxb-page.foxi-hub-v2) #fxb-shapka .fxb-maxbot{grid-column:auto;justify-self:end;display:inline-flex;align-items:center;min-height:34px;margin:0;padding:4px 9px;border-radius:8px;background:#f5ed75;color:#241a36;white-space:nowrap}
body:has(#fxb-page.foxi-hub-v2) #fxb-shapka .fxb-burger{min-width:44px;min-height:28px;padding:2px 5px}
#fxb-page.foxi-hub-v2 .fh-hero-grid,#fxb-page.foxi-hub-v2 .fh-lesson,#fxb-page.foxi-hub-v2 .fh-video-grid,#fxb-page.foxi-hub-v2 .fh-free-box{grid-template-columns:1fr;gap:24px}
#fxb-page.foxi-hub-v2 .fh-hero h1{font-size:clamp(34px,8.8vw,43px);line-height:1.08;margin-bottom:14px}
#fxb-page.foxi-hub-v2 .fh-hero .fh-lead{font-size:16px}
#fxb-page.foxi-hub-v2 .fh-hero-art{border-radius:18px}
#fxb-page.foxi-hub-v2 .fh-hero-art img{aspect-ratio:16/10}
#fxb-page.foxi-hub-v2 .fh-crumbs{margin-bottom:12px}
#fxb-page.foxi-hub-v2 .fh-facts{margin:20px 0}
#fxb-page.foxi-hub-v2 .fh-actions{display:grid;grid-template-columns:1fr;gap:9px}
#fxb-page.foxi-hub-v2 .fh-button{width:100%;padding:12px 14px}
#fxb-page.foxi-hub-v2 .fh-grid{grid-template-columns:1fr;gap:10px}
#fxb-page.foxi-hub-v2 .fh-age{display:grid;grid-template-columns:106px minmax(0,1fr);align-items:stretch;border-radius:14px}
#fxb-page.foxi-hub-v2 .fh-age img{height:100%;min-height:124px;aspect-ratio:auto;object-fit:cover}
#fxb-page.foxi-hub-v2 .fh-age-content{padding:13px;gap:5px}
#fxb-page.foxi-hub-v2 .fh-age h3{font-size:20px}
#fxb-page.foxi-hub-v2 .fh-age p{font-size:13px}
#fxb-page.foxi-hub-v2 .fh-age-arrow{font-size:13px;min-height:25px;padding-top:4px}
#fxb-page.foxi-hub-v2 .fh-proof-grid,#fxb-page.foxi-hub-v2 .fh-price-grid,#fxb-page.foxi-hub-v2 .fh-start-grid,#fxb-page.foxi-hub-v2 .fh-useful,#fxb-page.foxi-hub-v2 .fh-program-list .fh-detail-body{grid-template-columns:1fr}
#fxb-page.foxi-hub-v2 .fh-proof-grid{gap:10px}
#fxb-page.foxi-hub-v2 .fh-start-grid{gap:22px}
#fxb-page.foxi-hub-v2 .fh-detail summary{padding:15px 16px}
#fxb-page.foxi-hub-v2 .fh-detail-body{padding:0 16px 16px}
}
@media(prefers-reduced-motion:reduce){#fxb-page.foxi-hub-v2 .fh *{transition:none!important;scroll-behavior:auto!important}}
</style>"""


def esc(s):
    return escape(str(s or ""), quote=True)


def action(label, subject, primary=False, window="Онлайн-школа"):
    variant = "primary" if primary else "secondary"
    return (
        f'<a class="fh-button fh-button-{variant}" data-fxb-zayavka '
        f'data-fxb-subject="{esc(subject)}" data-fxb-window="{esc(window)}" '
        f'role="button" tabindex="0">{esc(label)}</a>'
    )


def trial_action(window="Онлайн-школа"):
    return action("Записаться на первый бесплатный пробный онлайн-урок", TRIAL_SUBJECT, True, window)


def heading(label, title, text=""):
    return (f'<div class="fh-head"><span class="fh-label">{esc(label)}</span><h2>{esc(title)}</h2>'
            + (f'<p>{esc(text)}</p>' if text else "") + '</div>')


def _schema(legacy):
    result = {}
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', legacy, re.S):
        obj = json.loads(raw)
        kind = obj.get("@type")
        if kind in ("FAQPage", "VideoObject"):
            if kind in result:
                raise ValueError("Duplicate legacy " + kind)
            result[kind] = (obj, '<script type="application/ld+json">' + raw + '</script>')
    if set(result) != {"FAQPage", "VideoObject"}:
        raise ValueError("Required FAQ/video schema missing")
    return result


def render(legacy, ages, steps, videos):
    """Compose new sections around exact existing modal suffix/schema; fail closed on drift."""
    if ROOT in legacy:
        return legacy
    if legacy.count(MODAL) != 1 or legacy.count('<!--FXB-ZAYAVKA-END-->') != 1:
        raise ValueError("Unexpected old hub modal")
    if not legacy.startswith('<div id="fxb-page" class="fxb-online"'):
        raise ValueError("Unexpected hub root")
    schemas = _schema(legacy)
    faq, faq_json = schemas["FAQPage"]
    video, video_json = schemas["VideoObject"]
    if len(ages) != 4 or len(steps) != 11:
        raise ValueError("Unexpected program inventory")
    # Exact previous video, still visibly embedded; preserve SEO metadata.
    vp = esc(video["thumbnailUrl"])
    vc = esc(video["contentUrl"])
    if not vp.startswith("https://dymova-english.ru/media/") or not vc.startswith("https://dymova-english.ru/media/"):
        raise ValueError("Unexpected video path")
    vp = vp.replace("https://dymova-english.ru", "", 1)
    vc = vc.replace("https://dymova-english.ru", "", 1)
    featured_link = "/video/onlajn-urok-get-involved-a2-opisyvaem-odezhdu-cc801"
    if featured_link not in legacy:
        raise ValueError("Featured video link not present")
    # Card copy is substantive and short; named curricula reflect the school's source inventory.
    ages_short = {
        "5–6 лет": "Первые фразы, игры и понимание речи.",
        "7–10 лет": "Младшие школьники: чтение, грамматика и разговорная практика.",
        "11–14 лет": "Самостоятельная речь и общение на английском.",
        "15–17 лет": "Аргументация, дискуссии и путь до B2.",
    }
    age_cards = []
    for a in ages:
        progs = steps[a["steps"][0]][0] + (" · " + steps[a["steps"][-1]][0] if len(a["steps"])>1 else "")
        age_cards.append(
            f'<a class="fh-age" href="/{esc(a["slug"])}">'
            f'<img src="/article-images/online/{esc(a["art"])}.webp" alt="" loading="lazy" decoding="async">'
            '<div class="fh-age-content">'
            f'<h3>{esc(a["range"])}</h3><p>{esc(ages_short[a["range"]])}</p>'
            f'<span class="fh-age-meta">{esc(progs)}</span><span class="fh-age-arrow">Смотреть программу <span aria-hidden="true">→</span></span>'
            '</div></a>'
        )
    year_links = "".join(f'<li><a href="/onlajn-anglijskij-dlya-detej-{a}-let">{a} лет</a></li>' for a in range(5,13))
    video_links = "".join(
        f'<a href="/{esc(v["alias"])}"><img src="/media/{esc(v["it"]["poster"])}" alt="" loading="lazy" decoding="async"><span>{esc(v["title"])}</span></a>'
        for v in videos[:4]
    )
    level_groups = [
        ("Старт · 5 лет", ("start",)),
        ("My Level 1–4 · 6–11 лет", ("ml1","ml2","ml3","ml4")),
        ("Get Involved A1+–B2 · подростки", ("gia1","gia2","gia2p","gib1","gib1p","gib2")),
    ]
    program_details = []
    for title, keys in level_groups:
        items = "".join(f'<div class="fh-level"><strong>{esc(steps[k][0])}</strong><small>{esc(steps[k][1])}</small><p>{esc(steps[k][2])}</p></div>' for k in keys)
        program_details.append(f'<details class="fh-detail"><summary>{esc(title)}</summary><div class="fh-detail-body">{items}</div></details>')
    faq_details = "".join(
        f'<details class="fh-detail"><summary>{esc(q["name"])}</summary><div class="fh-detail-body"><p>{esc(q["acceptedAnswer"]["text"])}</p></div></details>'
        for q in faq["mainEntity"]
    )
    useful = [
        ("/blog-kak-vybrat-onlajn-shkolu-anglijskogo", "Как выбрать онлайн-школу"),
        ("/blog-onlajn-anglijskij-dlya-detej-s-5-let", "Английский онлайн с 5 лет"),
        ("/blog-my-level-get-involved-onlajn", "Маршрут My Level и Get Involved"),
        ("/novosti-nabor-onlajn-anglijskij-rossiya", "Набор в онлайн-группы"),
        ("/russkij-kak-inostrannyj", "Русский как иностранный · 3 000 ₽/час"),
        ("/video", "Все видео с занятий"),
    ]
    useful_links = "".join(f'<a href="{esc(url)}">{esc(label)} <span aria-hidden="true">→</span></a>' for url,label in useful)
    return ROOT + CSS + '<main class="fh">' + f"""
<section class="fh-hero" id="fh-hero">
  <div class="fh-wrap">
    <nav aria-label="Хлебные крошки" class="fh-crumbs"><a href="/">Главная</a><span aria-hidden="true">/</span><span>Онлайн-занятия</span></nav>
    <div class="fh-hero-grid">
      <div>
        <span class="fh-label">Языковая школа · вся Россия</span>
        <h1>Английский онлайн <span>для детей 5–17 лет</span></h1>
        <p class="fh-lead">Живые уроки в Zoom с педагогом Фоксинбурга. Подберём программу по уровню ребёнка — от первых фраз до B2.</p>
        <div class="fh-facts" aria-label="Кратко об обучении">
          <div class="fh-fact"><strong>До 7</strong><span>детей в группе</span></div>
          <div class="fh-fact"><strong>2 × 60</strong><span>минут в неделю</span></div>
          <div class="fh-fact"><strong>9 000 ₽</strong><span>в месяц, группа</span></div>
        </div>
        <div class="fh-actions">{trial_action("Первый экран")}{action("Бесплатная диагностика",DIAG_SUBJECT,False,"Первый экран")}</div>
        <p class="fh-note">Первый пробный урок онлайн бесплатный. Время согласует администратор.</p>
      </div>
      <figure class="fh-hero-art">
        <img src="/article-images/online/hero.webp" width="1400" height="788" alt="Иллюстрация: домашний учебный уголок для онлайн-урока английского" fetchpriority="high" decoding="async">
        <figcaption>Занимайтесь из дома или из любого города России.</figcaption>
      </figure>
    </div>
  </div>
</section>
<section class="fh-section" id="fxo-ages">
  <div class="fh-wrap">
    <div class="fh-head"><span class="fh-label">Программы по возрасту</span><h2>Онлайн-курсы английского для дошкольников и школьников</h2>{AGE_INTRO}</div>
    <div class="fh-grid" data-seo-online="hub-age-bands">{''.join(age_cards)}</div>
    <div class="fh-age-extra" data-seo-online="hub-age-years"><p>Подробнее по каждому возрасту:</p><ul class="fh-pills">{year_links}</ul></div>
  </div>
</section>
<section class="fh-section fh-tinted" id="fxb-program">
  <div class="fh-wrap fh-lesson">
    <figure class="fh-media-art"><img src="/article-images/online/how.webp" alt="Иллюстрация: ноутбук, гарнитура и карточки для онлайн-урока" loading="lazy" decoding="async"></figure>
    <div>
      {heading("Живое занятие","Как проходят уроки","Не запись и не вебинар: педагог слышит каждого ребёнка.")}
      <ol class="fh-lesson-list">
        <li><span class="fh-step-number">01</span><div><strong>Подключаемся в Zoom</strong><p>Нужны стабильный интернет, компьютер или планшет, камера и тихое место.</p></div></li>
        <li><span class="fh-step-number">02</span><div><strong>Говорим и практикуемся</strong><p>Карточки, общая доска, игры и задания. Учитель сразу корректирует ошибки.</p></div></li>
        <li><span class="fh-step-number">03</span><div><strong>Закрепляем материал дома</strong><p>Задания в приложении «Твоя школа» — в удобное время.</p></div></li>
        <li><span class="fh-step-number">04</span><div><strong>Видим прогресс</strong><p>Видео-отчёты, открытые уроки и тестирования для родителей.</p></div></li>
      </ol>
    </div>
  </div>
</section>
<section class="fh-section"><div class="fh-wrap">
  {heading("Настоящие уроки","Посмотрите, как мы учим","Фрагменты занятий Фоксинбурга, а не демонстрационные ролики.")}
  <div class="fh-video-grid">
    <figure class="fh-video-main"><video controls playsinline preload="none" poster="{vp}" aria-label="{esc(video['name'])}"><source src="{vc}" type="video/mp4"></video><figcaption>{esc(video['name'])}<a href="{featured_link}">Открыть видео отдельно</a></figcaption></figure>
    <div class="fh-video-list">{video_links}<a class="fh-more-video" href="/video"><span>Все видео с уроков</span><span aria-hidden="true">→</span></a></div>
  </div>
</div></section>
{video_json}
<section class="fh-section" id="fh-proof"><div class="fh-wrap">
  {heading("О школе","Почему родители выбирают Фоксинбург","Лицензированная школа с очными филиалами в Долгопрудном и онлайн-группами для всей России.")}
  <div class="fh-proof-grid">
    <article class="fh-proof"><span class="fh-proof-tag">Уровень важнее возраста</span><h3>Персональный маршрут</h3><p>Методист определяет уровень на бесплатной диагностике. Подбираем группу по знаниям — от Start до B2.</p></article>
    <article class="fh-proof"><span class="fh-proof-tag">Видимый прогресс</span><h3>Связь с родителями</h3><p>Еженедельные видео-отчёты, открытые уроки и тесты. В приложении «Твоя школа» — задания, стикеры и бонусы.</p></article>
    <article class="fh-proof"><span class="fh-proof-tag">С 2020 года</span><h3>Реальная языковая школа</h3><p>Филиалы на Лихачёвском проспекте, 76к1 и проспекте Ракетостроителей, 9к3. Официальная площадка олимпиады Hippo.</p></article>
    <article class="fh-proof"><span class="fh-proof-tag">Лицензия</span><h3>Прозрачная оплата</h3><p>Образовательная лицензия Л035-01255-50/01387611. Возможны оплата маткапиталом и налоговый вычет. Договор и чеки — ИП Дымова Вероника Александровна.</p></article>
  </div>
</div></section>
<section class="fh-section fh-tinted" id="fxb-track"><div class="fh-wrap">
  {heading("Учебный маршрут","От первых слов до B2","Нажмите на ступень, чтобы увидеть программу и навыки.")}
  <div class="fh-program-list">{''.join(program_details)}</div>
  <p class="fh-note">My Level 1–4: комплекты учебников приобретаются отдельно. После My Level 4 — подростковая программа Get Involved.</p>
</div></section>
<section class="fh-section" id="fh-price"><div class="fh-wrap">
  {heading("Стоимость","Выберите формат","Одинаковая стоимость для семей из любого города.")}
  <div class="fh-price-grid">
    <article class="fh-price fh-price-prime"><span class="fh-label">Регулярные занятия</span><h3>Мини-группа</h3><div class="fh-price-number">9 000 ₽ <small>/мес.</small></div><p>2 занятия в неделю по 60 минут, до 7 детей.</p></article>
    <article class="fh-price"><span class="fh-label">Оплата за год</span><h3>Та же программа</h3><div class="fh-price-number">8 200 ₽ <small>/мес.</small></div><p>При оплате за учебный год.</p></article>
    <article class="fh-price"><span class="fh-label">Персональный темп</span><h3>Индивидуально</h3><div class="fh-price-number">2 500 ₽ <small>/час</small></div><p>60 минут с преподавателем, свой график.</p></article>
  </div>
  <div class="fh-free-box"><div><h3>Первый пробный онлайн-урок — 0 ₽</h3><p>Диагностика с методистом тоже бесплатная, но это отдельная встреча. Время и подходящую группу согласует администратор.</p></div>{action("Записаться на бесплатный онлайн-урок", TRIAL_SUBJECT, True, "Стоимость")}</div>
</div></section>
<section class="fh-section fh-tinted"><div class="fh-wrap">
  {heading("Как начать","Три шага до занятий","Мы учитываем город и часовой пояс при подборе расписания.")}
  <ol class="fh-start-grid">
    <li class="fh-start-card"><span class="fh-step-number">01</span><h3>Оставьте заявку</h3><p>Имя, возраст ребёнка, контакты и город — чтобы подобрать удобное время.</p></li>
    <li class="fh-start-card"><span class="fh-step-number">02</span><h3>Определите уровень</h3><p>Методист проверит речь, понимание, чтение и школьные темы по возрасту.</p></li>
    <li class="fh-start-card"><span class="fh-step-number">03</span><h3>Попробуйте урок</h3><p>Первый онлайн-урок бесплатный. Продолжите обучение, если формат подходит.</p></li>
  </ol>
</div></section>
<section class="fh-section"><div class="fh-wrap">
  {heading("Вопросы и ответы","Что ещё важно знать")}
  <div class="fh-faq">{faq_details}</div>
</div></section>
{faq_json}
<section class="fh-section fh-tinted"><div class="fh-wrap">
  {heading("Полезное","Материалы для семьи","Узнайте о программах и формате подробнее.")}
  <div class="fh-useful">{useful_links}</div>
</div></section>
<section class="fh-final" id="fxb-cta"><div class="fh-wrap fh-final-layout">
  <div><h2>Попробуйте живой онлайн-урок</h2><p>Первое занятие бесплатно. Подберём группу по уровню и согласуем удобное время без оплаты при подаче заявки.</p></div>
  <div class="fh-actions">{trial_action("Финальный блок")}<a class="fh-contact" href="https://max.ru/id611904726658_bot" target="_blank" rel="noopener">Написать в Max</a></div>
</div></section></main>
""" + legacy[legacy.index(MODAL):]
