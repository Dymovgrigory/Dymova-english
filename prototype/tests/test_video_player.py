"""Unit and rendered coverage for the unified video presentation."""
import sys
from pathlib import Path
from html.parser import HTMLParser
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from video_player import enhance, LINK, SCRIPT

class Inspect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.controls=self.frames=self.previews=self.video_links=self.buttons=0
        self.anchor=None
        self.in_preview=False
        self.asset=False
        self.in_video=False
    def handle_starttag(self, tag, attrs):
        a=dict(attrs); classes=set(a.get("class","").split())
        if tag=="a": self.anchor=a.get("href","")
        if tag=="video" and "controls" in a: self.controls+=1
        if "fx-video-frame" in classes: self.frames+=1
        if "fx-video-preview" in classes: self.previews+=1
        if "fx-video-play" in classes:
            self.buttons+=1
            assert a.get("aria-label")=="Воспроизвести видео" and "hidden" in a and a.get("type")=="button"
        if tag=="img" and self.anchor and self.anchor.startswith("/video/"): self.video_links+=1
        if a.get("href")=="/assets/video-player.css": self.asset=True
    def handle_endtag(self,tag):
        if tag=="a":self.anchor=None

class VideoPlayerTests(unittest.TestCase):
    def test_keep_original_media_and_native_controls(self):
        v='<video controls playsinline preload="none" poster="/poster.webp"><source src="/existing.mp4" type="video/mp4"></video>'
        source='<html><head></head><body>'+v+'</body></html>'
        result=enhance(source)
        self.assertIn(v,result)
        self.assertIn(LINK,result)
        self.assertIn(SCRIPT,result)
        self.assertIn('aria-label="Воспроизвести видео" hidden',result)
        self.assertEqual(enhance(result),result)
    def test_thumbnail_link_and_alt_unchanged(self):
        a='<a href="/video/sample"><img src="/existing.webp" alt="С урока"><span>Название</span></a>'
        result=enhance('<html><head></head><body>'+a+'</body></html>')
        self.assertIn('<a href="/video/sample">',result)
        self.assertIn('<img src="/existing.webp" alt="С урока">',result)
        self.assertIn('fx-video-preview-play',result)
        self.assertIn('<span>Название</span>',result)
    def test_decorative_and_script_remain_unchanged(self):
        source='<html><head></head><body><video autoplay muted loop></video><script>const v="<video controls></video>";</script><a href="/other"><img src="x"></a></body></html>'
        self.assertEqual(enhance(source),source)
    def test_teacher_modal_styles_without_static_video(self):
        source='<html><head></head><body><div class="fxb-tvmod"></div></body></html>'
        self.assertIn(LINK,enhance(source))

def verify(root):
    pages=Path(root)
    total=[0,0,0]
    for p in pages.rglob("*.html"):
        parser=Inspect()
        parser.feed(p.read_text(encoding="utf-8"))
        assert parser.controls==parser.frames==parser.buttons, (p,parser.controls,parser.frames,parser.buttons)
        assert parser.video_links==parser.previews, (p,parser.video_links,parser.previews)
        if parser.controls or parser.previews:
            assert parser.asset,p
            total[0]+=1
        total[1]+=parser.controls;total[2]+=parser.previews
    assert total[0]>400 and total[1]>=587 and total[2]>=848,total
    print("Unified videos: %d pages, %d controlled videos, %d preview links"%tuple(total))
    assert (pages/"assets/video-player.css").is_file()
    assert (pages/"assets/video-player.js").is_file()

if __name__=="__main__":
    if len(sys.argv)>1:verify(sys.argv[1])
    else:unittest.main()
