"""Opt-in Yandex banner at the end of published blog articles only."""
from html.parser import HTMLParser
import re

BLOCK_ID = "R-A-20512729-8"
RENDER_ID = "yandex_rtb_" + BLOCK_ID
CONTEXT_URL = "https://yandex.ru/ads/system/context.js"
HEAD = """
<!-- Yandex.RTB: Foxinburg blog -->
<script>window.yaContextCb=window.yaContextCb||[];</script>
<script async src="https://yandex.ru/ads/system/context.js"></script>
"""
BANNER = """
<!-- Yandex.RTB R-A-20512729-8 -->
<div id="yandex_rtb_R-A-20512729-8" style="width:100%;max-width:760px;margin-inline:auto"></div>
<script>
window.yaContextCb.push(function () {
  Ya.Context.AdvManager.render({
    blockId: "R-A-20512729-8",
    renderTo: "yandex_rtb_R-A-20512729-8"
  });
});
</script>
"""

VOID = set("area base br col embed hr img input link meta param source track wbr".split())
SLUG = re.compile(r"blog-[a-z0-9]+(?:-[a-z0-9]+)*\Z")

class Anchors(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.lines = [0]
        self.lines.extend(m.end() for m in re.finditer("\n", source))
        self.open = []
        self.head = None
        self.body_end = None
        self.related = []
        self.article_end = []
        self.feed(source)

    def index(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        i = self.index()
        classes = (dict(attrs).get("class") or "").split()
        if tag == "head":
            self.head = i + len(self.get_starttag_text())
        if "fxb-related" in classes:
            self.related.append(i)
        if tag not in VOID:
            self.open.append((tag, "fxb-article-body" in classes))

    def handle_startendtag(self, tag, attrs):
        if tag not in VOID:
            return
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        i = self.index()
        if tag == "body":
            self.body_end = i
        for j in range(len(self.open)-1, -1, -1):
            name, article = self.open[j]
            if name == tag:
                del self.open[j:]
                if article:
                    self.article_end.append(i + len(tag) + 3)
                break

def inject(alias, source):
    """Return the original bytes-as-text for all routes except verified articles."""
    if not SLUG.fullmatch(alias) or 'fxb-article-body' not in source:
        return source
    if RENDER_ID in source:
        if source.count('id="' + RENDER_ID + '"') != 1 or source.count(CONTEXT_URL) != 1:
            raise ValueError(f"inconsistent existing banner: {alias}")
        return source
    if CONTEXT_URL in source or "Ya.Context.AdvManager.render" in source:
        raise ValueError(f"unexpected existing advertising code: {alias}")
    a = Anchors(source)
    if a.head is None or a.body_end is None or len(a.article_end) != 1:
        raise ValueError(f"article anchors unavailable: {alias}")
    end = a.article_end[0]
    slot = next((n for n in a.related if end <= n < a.body_end), end)
    if not a.head < slot < a.body_end:
        raise ValueError(f"invalid placement: {alias}")
    return source[:a.head] + HEAD + source[a.head:slot] + BANNER + source[slot:]
