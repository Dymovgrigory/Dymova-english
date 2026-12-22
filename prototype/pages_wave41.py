# -*- coding: utf-8 -*-
"""Волна 41 (2026-10-31): медиа-слой для всех страниц.

Каждой статье и лендингу без видео добавляется блок «Как это выглядит у нас на занятиях»:
3 кадра и 1 видео школы, подобранные ПО ТЕМЕ страницы.

v2: основной источник — канал «Видео/Фото Фоксинбург» (media/manifest_tg.json). Каждый
материал просмотрен вручную и помечен темой (tg-preschool, tg-reading, tg-exam-speaking…).
Страница по алиасу получает пул тем: статья про алфавит — чтение, ОГЭ — подростки и
экзаменационные задания, дошкольники — малыши, китайский — уроки китайского и т. д.
Кадры для сетки — обложки других видео того же пула (настоящие кадры уроков),
либо фото событий для праздничных страниц.
"""
import hashlib
from html import escape
from urllib.parse import quote

import media_library as ML

# (подстроки алиаса) → (основные теги, запасные теги); порядок важен — первое совпадение
TOPICS = [
    (("kitaj", "chinese"), ("chinese",), ()),
    (("nemec", "german"), ("german",), ("kids-lesson",)),
    (("onlajn", "online", "podderzhivayushchie"), ("online",), ()),
    (("novyj-god", "novogod", "rozhdestvo", "zimn", "pozdrav", "pismo-dedu", "podarochn"), ("newyear",), ("party", "masterclass")),
    (("halloween", "hellouin"), ("halloween", "masterclass"), ("party",)),
    (("akadem", "kanikul", "letn", "lager", "ekskurs"), ("academy", "masterclass"), ("party",)),
    (("vypusk", "itogi", "sertifikat"), ("graduation", "certificates"), ("party",)),
    (("prazdnik", "meropriyat", "zhizn-shkoly", "novosti-1-sentyabrya", "den-otkrytyh"), ("party", "newyear", "masterclass", "graduation"), ("academy",)),
    (("oge", "ege", "kriterii", "ekzamen", "preparation", "test-format"), ("exam-speaking", "exam-writing"), ("teens-lesson", "teens-speaking")),
    (("podrost", "6-klass", "7-klass", "8-klass", "9-klass", "10-klass", "11-klass", "spotlight-5", "solutions", "teen",
      "mne-13", "mne-14", "mne-15", "mne-16", "mne-17", "mne-18", "dlya-vzroslyh", "vzrosl"), ("teens-lesson", "teens-speaking", "teens-project"), ("exam-writing",)),
    (("doshkol", "malysh", "podgotovka-k-shkole", "gotov-k-shkole", "2-3-goda", "3-4-goda", "4-5-let", "5-6-let",
      "mne-3-", "mne-4-", "mne-5-", "mne-6-", "-5-let", "-6-let", "so-skolki-let"), ("preschool",), ("kids-game",)),
    (("alfavit", "bukva", "transkrip", "chten", "chitat", "reading", "phonics", "spell"), ("reading",), ("kids-lesson",)),
    (("present", "past-", "future", "grammar", "grammatik", "to-be", "have-got", "artikl", "vremena-v", "glagol", "can-"), ("grammar", "kids-lesson"), ("reading",)),
    (("fraz", "dialog", "razgovor", "ustnaya", "govor", "barer", "vopros", "nositel", "speaking", "monolog"), ("speaking", "teens-speaking"), ("kids-game",)),
    (("slova", "words", "leksik", "kartochk", "cveta", "tsveta", "chisla", "schot", "mesyac", "dni-nedeli", "vremena-goda",
      "zhivot", "igr", "pesn"), ("kids-game",), ("kids-lesson", "preschool")),
    (("vpr", "spotlight-2", "spotlight-3", "spotlight-4", "mladsh", "nachaln", "repetitor", "1-klass", "2-klass", "3-klass",
      "4-klass", "5-klass"), ("kids-lesson", "grammar"), ("reading", "kids-game")),
]
DEFAULT = (("kids-lesson", "kids-game"), ("reading", "speaking"))
FEST = {"newyear", "halloween", "party", "academy", "masterclass", "graduation", "certificates"}

CAPTION_NOTE = {
    "online": "Фрагмент онлайн-занятия школы Фоксинбург.",
    "event": "Снято на празднике в школе Фоксинбург.",
    "lesson": "Снимали на уроке в нашей школе.",
}

CSS = ('<style>.fxb-lm{margin:28px 0 8px}.fxb-lm-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:12px 0}'
       '.fxb-lm-grid img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:14px;display:block;background:#efe9f6}'
       '.fxb-lm-v{display:flex;gap:18px;align-items:center;flex-wrap:wrap;margin:14px 0 6px}'
       '.fxb-lm-v video{width:100%;max-width:300px;max-height:520px;border-radius:16px;background:#1b1430;box-shadow:0 14px 34px -18px rgba(57,40,82,.55)}'
       '.fxb-lm-v.is-land video{max-width:520px}'
       '.fxb-lm-v p{flex:1 1 220px;margin:0}.fxb-lm small{color:#6f6280}'
       '@media(max-width:600px){.fxb-lm-grid{grid-template-columns:1fr 1fr}.fxb-lm-grid img:nth-child(3){display:none}'
       '.fxb-lm-v video,.fxb-lm-v.is-land video{max-width:100%}}</style>')

_TG = None


def _featured():
    import json, os
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media", "featured_videos.json")
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []


FEATURED = _featured()


def _h(s):
    return int(hashlib.md5(s.encode("utf-8")).hexdigest(), 16)


def tg_pool():
    """тег отбора → {'video': [...], 'image': [...]} из канала."""
    global _TG
    if _TG is None:
        _TG = {}
        for it in ML.load_manifest()["items"]:
            if "telegram" not in it.get("tags", []):
                continue
            tag = next((t[3:] for t in it["tags"] if t.startswith("tg-")), None)
            if not tag:
                continue
            _TG.setdefault(tag, {"video": [], "image": []})[it["type"]].append(it)
        for v in _TG.values():
            v["video"].sort(key=lambda x: x["id"])
            v["image"].sort(key=lambda x: x["id"])
    return _TG


def topic(alias):
    a = alias.lower()
    for keys, main, extra in TOPICS:
        if any(k in a for k in keys):
            return main, extra
    return DEFAULT


def _collect(tags, kind):
    P = tg_pool()
    out = []
    for t in tags:
        out += P.get(t, {}).get(kind, [])
    return out


def _fit(alias, items):
    """Китайские онлайн-уроки — только на страницах китайского; на остальных — только английский."""
    import re as _re
    a = alias.lower()
    if "kitaj" in a or "chinese" in a:
        return items
    items = [x for x in items if "chinese-online" not in x.get("tags", [])]
    m = _re.search(r"(\d+)-let", a)
    if m and ("onlajn" in a or "online" in a):
        n = int(m.group(1))
        want = "age-7-10" if n <= 10 else "age-11-14" if n <= 14 else "age-15-17"
        fit = [x for x in items if want in x.get("tags", []) or "online" not in x.get("tags", [])]
        if any("online" in x.get("tags", []) for x in fit):
            return fit
    return items


def pick(alias):
    main, extra = topic(alias)
    vids = _fit(alias, _collect(main, "video")) or _fit(alias, _collect(extra, "video"))
    h = _h(alias)
    fav = [v for fid in FEATURED for v in vids if v["id"] == fid]
    video = (fav[h % len(fav)] if fav else vids[h % len(vids)]) if vids else None
    imgs = _collect(main, "image")
    frames = []
    if imgs:
        frames = [{"img": imgs[(h // 7 + i * 5) % len(imgs)]} for i in range(min(3, len(imgs)))]
    # сначала кадры своей темы, потом — запасной
    for src in (vids, _fit(alias, _collect(extra, "video"))):
        pool = [v for v in src if v is not video and v.get("poster")]
        i = 0
        while len(frames) < 3 and pool and i < 12:
            cand = pool[(h // 3 + i * 7) % len(pool)]
            if all(f.get("vid") is not cand for f in frames):
                frames.append({"vid": cand})
            i += 1
    seen, uniq = set(), []
    for f in frames:
        k = (f.get("img") or f.get("vid"))["id"]
        if k not in seen:
            seen.add(k)
            uniq.append(f)
    return main, video, uniq[:3]


def frame_html(f):
    if "img" in f:
        return ML.img_tag(f["img"], 900)
    v = f["vid"]
    src = "/media/" + quote(v["poster"].lstrip("/"))
    return '<img src="%s" alt="%s" loading="lazy" decoding="async">' % (escape(src, quote=True), escape(v.get("alt", ""), quote=True))


def _watch(v):
    import pages_wave43 as W
    u = W.watch_url(v["id"])
    return (' <a href="%s">Открыть видео отдельно</a>' % u) if u else ""


def video_html(v, main):
    is_online = "online" in v.get("tags", [])
    is_event = "classes" not in v.get("tags", [])
    note = CAPTION_NOTE["online" if is_online else "event" if is_event else "lesson"]
    poster = ' poster="/media/%s"' % escape(quote(v["poster"].lstrip("/")), quote=True) if v.get("poster") else ""
    land = " is-land" if v.get("orientation") == "landscape" else ""
    tag = ('<div class="fxb-lm-v%s"><video controls playsinline preload="none"%s><source src="/media/%s" type="video/mp4"></video>'
           '<p>%s. <small>%s</small>%s</p></div>') % (land, poster, escape(quote(v["src"].lstrip("/")), quote=True), escape(v.get("alt", "")), note, _watch(v))
    return tag, ML.video_jsonld(v, v.get("alt", "Видео школы Фоксинбург"))


def block(alias, inline=True):
    main, video, frames = pick(alias)
    if not video and not frames:
        return None
    fest = bool(set(main) & FEST)
    title = "Как это проходит у нас в школе" if fest else "Как это выглядит у нас на занятиях"
    vid, ld = video_html(video, main) if video else ("", "")
    inner = (CSS + '<div class="fxb-lm"><h2>%s</h2>' % title +
             ('<div class="fxb-lm-grid">' + "".join(frame_html(f) for f in frames) + "</div>" if frames else "") +
             vid + '<p style="margin:14px 0 0"><a href="/video" style="display:inline-flex;align-items:center;min-height:46px;padding:0 22px;border-radius:999px;background:#392852;color:#fff;font-weight:700;text-decoration:none">Все видео с уроков школы →</a></p>' + "</div>" + ld)
    if inline:
        return inner
    return ('<section class="fxb-section fxb-bg-light"><div class="fxb-wrap"><div class="fxb-article-body">'
            + inner + "</div></div></section>")


def apply(PAGES):
    n_art = n_land = 0
    for fname, p in PAGES.items():
        if not isinstance(p, dict) or p.get("type") == "feed":
            continue
        alias = p.get("alias") or fname[5:-5].replace("_", "-")
        if "<video" in repr(p) or p.get("_wave41"):
            continue
        if p.get("type") == "article" and isinstance(p.get("body"), list):
            b = block(alias, inline=True)
            if not b:
                continue
            body = p["body"]
            pos = len(body)
            if body and body[-1][0] == "html":
                pos -= 1
            body.insert(pos, ("html", b))
            n_art += 1
        elif p.get("h1") or isinstance(p.get("extra_sections"), list):
            b = block(alias, inline=False)
            if not b:
                continue
            p.setdefault("extra_sections", []).append(b)
            n_land += 1
        else:
            continue
        p["_wave41"] = True
    return {"articles": n_art, "landings": n_land, "tg_topics": len(tg_pool())}
