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
        if t and BAD.search(t): self.bad.append(' '.join(t.split())[:180])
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
    print(f"Public editorial terminology checked on {n} HTML pages")
    if bad:
        for row in bad: print(*row,sep=": ")
        raise SystemExit(1)
