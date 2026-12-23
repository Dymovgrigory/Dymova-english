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
        if t and (BAD.search(t) or 'перезвоним, расскажем расписание и подберём удобный формат.' in t.casefold()): self.bad.append(' '.join(t.split())[:180])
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
    print("Rendered example headings checked on 26 letter pages")
    print("Rendered grammar examples checked on 100 number pages")
    print(f"Public editorial terminology checked on {n} HTML pages")
    if bad:
        for row in bad: print(*row,sep=": ")
        raise SystemExit(1)
