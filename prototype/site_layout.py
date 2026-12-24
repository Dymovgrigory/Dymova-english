"""Final-layout compatibility fixes for legacy generated public page styles.

A high-specificity reset (ID + universal selector) previously overrode component
padding, even though an explicit padding had been written for those cards.
Only the known reset and intrinsic-minimum grid declarations are transformed.
"""
from pathlib import Path
import re

STYLE = re.compile(r'<style\b[^>]*>.*?</style\s*>', re.I | re.S)
RESET = re.compile(r'#fxb-page\s*\*\s*\{\s*box-sizing\s*:\s*border-box\s*;\s*margin\s*:\s*0\s*;\s*padding\s*:\s*0\s*;?\s*\}', re.I)
GRID = re.compile(r'(repeat\(\s*auto-(?:fit|fill)\s*,\s*minmax\(\s*)(\d+(?:\.\d+)?px)(\s*,\s*1fr\s*\)\s*\))',re.I)
INLINE = re.compile(r'\bstyle=(["\'])(.*?)\1',re.I | re.S)
PROTECTED = re.compile(r'(<(?:script|noscript)\b[^>]*>.*?</(?:script|noscript)\s*>|<!--.*?-->)',re.I|re.S)
LINK = '<link rel="stylesheet" href="/assets/site-layout.css">'

def grid(source):
    return GRID.sub(lambda m:m.group(1)+"min(100%,"+m.group(2)+")"+m.group(3),source)

def enhance(source):
    if LINK in source or 'id="fxb-page"' not in source:
        return source
    parts=PROTECTED.split(source)
    for i in range(0,len(parts),2):
        parts[i]=STYLE.sub(lambda m:grid(RESET.sub(':where(#fxb-page) *{box-sizing:border-box;margin:0;padding:0}',m.group(0))),parts[i])
        parts[i]=INLINE.sub(lambda m:'style='+m.group(1)+grid(m.group(2))+m.group(1),parts[i])
    result="".join(parts)
    if '</head>' not in result:
        raise ValueError('Expected a complete public document')
    return result.replace('</head>',LINK+'</head>',1)

def run(root):
    count=0
    for file in Path(root).rglob('*.html'):
        source=file.read_text(encoding='utf-8')
        result=enhance(source)
        if result!=source:
            file.write_text(result,encoding='utf-8');count+=1
    return count
