import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch, MagicMock
import bot_gateway as g

SHA="a"*40
TAG=g.TAG_PREFIX+SHA

def archive_fixture(path, *, revision=SHA, tag=TAG, traversal=False, link=False, layer=True, arch="amd64"):
    cfg=json.dumps({"architecture":arch,"os":"linux","config":{"Labels":{"org.opencontainers.image.revision":revision}}}).encode()
    entries={"manifest.json":json.dumps([{"Config":"config.json","RepoTags":[tag],"Layers":["layer.tar"]}]).encode(),"config.json":cfg}
    if layer: entries["layer.tar"]=b"test-layer"
    if traversal: entries["../escape"]=b"test"
    with tarfile.open(path,"w") as tf:
        for name,data in entries.items():
            info=tarfile.TarInfo(name); info.size=len(data); tf.addfile(info,io.BytesIO(data))
        if link:
            info=tarfile.TarInfo("symlink");info.type=tarfile.SYMTYPE;info.linkname="/etc/passwd";tf.addfile(info)
    return "sha256:"+hashlib.sha256(cfg).hexdigest()

class TestArchive(unittest.TestCase):
    def test_valid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"image.tar"
            expected=archive_fixture(p)
            self.assertEqual(g.image_config(p,TAG,SHA),expected)
    def test_bad_metadata(self):
        for option in ({"revision":"b"*40},{"tag":"other:tag"},{"arch":"arm64"},{"layer":False},{"traversal":True},{"link":True}):
            with self.subTest(option=option), tempfile.TemporaryDirectory() as d:
                p=Path(d)/"image.tar";archive_fixture(p,**option)
                with self.assertRaises(ValueError):g.image_config(p,TAG,SHA)
    def test_digest_and_limits(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            compressed=gzip.compress(b"hello world")
            with self.assertRaises(ValueError):g.bounded_archive(io.BytesIO(compressed),p,"0"*64)
        with tempfile.TemporaryDirectory() as d:
            compressed=gzip.compress(b"hello world")
            with patch.object(g,"MAX_COMPRESSED",5),self.assertRaises(ValueError):
                g.bounded_archive(io.BytesIO(compressed),Path(d),hashlib.sha256(compressed).hexdigest())
        with tempfile.TemporaryDirectory() as d:
            compressed=gzip.compress(b"hello world")
            with patch.object(g,"MAX_TAR",5),self.assertRaises(ValueError):
                g.bounded_archive(io.BytesIO(compressed),Path(d),hashlib.sha256(compressed).hexdigest())

class TestRelease(unittest.TestCase):
    def do(self,fail=False):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            override=root/"override.yml";override.write_bytes(b"old")
            active=root/"active.json"
            old={"source":"b"*40,"tag":"runtime-bot:old","image_id":"sha256:"+"c"*64,"compose_sha256":"d"*64,"override_sha256":g.sha_bytes(b"old")}
            active.write_text(json.dumps(old))
            calls=[ValueError("health"),None] if fail else [None]
            with patch.multiple(g,ROOT=root,OVERRIDE=override,ACTIVE=active), \
                 patch.object(g,"receipt",return_value=old), patch.object(g,"verify_state"), \
                 patch.object(g,"health"), patch.object(g,"master_latest"), patch.object(g,"selector",return_value=b"old"), \
                 patch.object(g,"db_backup") as backup, patch.object(g,"receive",return_value="sha256:"+"e"*64), \
                 patch.object(g,"compose") as recreate, patch.object(g,"await_health",side_effect=calls):
                if fail:
                    with self.assertRaises(ValueError):g.release(SHA,old["source"],"f"*64,io.BytesIO())
                    self.assertEqual(override.read_bytes(),b"old")
                    self.assertEqual(json.loads(active.read_text()),old)
                    self.assertEqual(recreate.call_count,2)
                else:
                    g.release(SHA,old["source"],"f"*64,io.BytesIO())
                    self.assertIn(TAG,override.read_text())
                    self.assertEqual(json.loads(active.read_text())["source"],SHA)
                    self.assertEqual(recreate.call_count,1)
                backup.assert_called_once()
    def test_success(self):self.do()
    def test_rollback(self):self.do(True)
    def test_stale_before_receive(self):
        old={"source":"b"*40}
        with patch.object(g,"receipt",return_value=old),patch.object(g,"verify_state"),patch.object(g,"health"),patch.object(g,"master_latest"),patch.object(g,"receive") as receive:
            with self.assertRaises(ValueError):g.release(SHA,"c"*40,"f"*64,io.BytesIO())
            receive.assert_not_called()

if __name__=="__main__":unittest.main()
