"""Apply the approved video frame to the final public HTML, without rewriting media."""
from pathlib import Path
import re

# Do not touch JavaScript templates, inline styles, HTML comments, or decorative
# autoplay footage. The native player remains available if JS is disabled.
PROTECTED = re.compile(r'(<(?:script|style|noscript)\b[^>]*>.*?</(?:script|style|noscript)\s*>|<!--.*?-->)', re.I | re.S)
VIDEO = re.compile(r'<video\b[^>]*>.*?</video\s*>', re.I | re.S)
ANCHOR = re.compile(r'<a\b[^>]*>.*?</a\s*>', re.I | re.S)
IMAGE = re.compile(r'<img\b[^>]*>', re.I | re.S)
CONTROLS = re.compile(r'\scontrols(?=\s|=|>)', re.I)
VIDEO_LINK = re.compile(r'\shref\s*=\s*["\']/video/[^"\']+["\']', re.I)
LINK = '<link rel="stylesheet" href="/assets/video-player.css">'
SCRIPT = '<script defer src="/assets/video-player.js"></script>'
ICON = '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false"><path d="M14 7.5a3.5 3.5 0 0 0-5.2 3v27a3.5 3.5 0 0 0 5.2 3L38 27a3.5 3.5 0 0 0 0-6Z" fill="currentColor"/></svg>'
BUTTON = '<button type="button" class="fx-video-play" aria-label="Воспроизвести видео" hidden>' + ICON + '</button>'


def enhance(source: str) -> str:
    if LINK in source:
        return source
    def video(m):
        raw = m.group(0)
        if not CONTROLS.search(raw.split(">", 1)[0]+">"):
            return raw
        return '<div class="fx-video-frame">' + raw + BUTTON + '</div>'

    def link(m):
        raw = m.group(0)
        if not VIDEO_LINK.search(raw.split(">", 1)[0]+">") or not IMAGE.search(raw):
            return raw
        return IMAGE.sub(lambda i: '<span class="fx-video-preview">' + i.group(0) +
                         '<span class="fx-video-preview-play" aria-hidden="true">' +
                         ICON + '</span></span>', raw, count=1)

    parts = PROTECTED.split(source)
    # Even elements are ordinary HTML; protected sections are never touched.
    for i in range(0, len(parts), 2):
        parts[i] = ANCHOR.sub(link, VIDEO.sub(video, parts[i]))
    result = "".join(parts)
    if result == source and not any(marker in source for marker in ('class="fxb-tvmod"', 'id="fxb-vid-modal"')):
        return source
    if "</head>" not in result or "</body>" not in result:
        raise ValueError("Public video page must have head and body")
    return result.replace("</head>", LINK + "</head>", 1).replace("</body>", SCRIPT + "</body>", 1)


def run(root):
    count = 0
    for page in Path(root).rglob("*.html"):
        original = page.read_text(encoding="utf-8")
        result = enhance(original)
        if result != original:
            page.write_text(result, encoding="utf-8")
            count += 1
    return count
