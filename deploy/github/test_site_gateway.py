import contextlib
import hashlib
import io
import json
import os
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock
import site_gateway as g


def files(root, routes=("/", "/about")):
    root.mkdir(parents=True,exist_ok=True)
    (root/"index.html").write_text("<title>Foxinburg</title>")
    (root/"robots.txt").write_text("User-agent: *\nAllow: /\n")
    (root/"sitemap.xml").write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>https://dymova-english.ru'+p+'</loc></url>' for p in routes)+'</urlset>')
    for rel in g.PROTECTED:
        dst=root/rel;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text("fixed")
    for loc in routes:
        if loc!="/":
            dst=root/loc[1:]/"index.html";dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text("Page "+loc)


def pack(path):
    out=io.BytesIO()
    with tarfile.open(fileobj=out,mode="w:gz") as tf:
        for p in sorted(path.rglob("*")):
            tf.add(p,arcname=p.relative_to(path).as_posix(),recursive=False)
    return out.getvalue()


class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.live=self.root/"live";self.stage=self.root/"stage";self.state=self.root/"state"
        self.state.mkdir();files(self.live);files(self.stage)
        self.old=g.tree(self.live);self.fp=g.fingerprint(self.old)
    def tearDown(self):self.tmp.cleanup()
    def test_existing_urls_and_protected(self):
        self.assertEqual(g.validate_candidate(self.stage,self.live,self.old,g.tree(self.stage,True)),2)
        (self.stage/g.PROTECTED[0]).write_text("altered")
        with self.assertRaises(ValueError):g.validate_candidate(self.stage,self.live,self.old,g.tree(self.stage,True))
    def test_missing_url_fails(self):
        files(self.stage,("/",))
        with self.assertRaises(ValueError):g.validate_candidate(self.stage,self.live,self.old,g.tree(self.stage,True))
    def test_forbidden_content(self):
        for bad in ("Мария Прокудина","Анастасия Кальченко","BEGIN OPENSSH PRIVATE KEY"):
            f=self.stage/"index.html";f.write_text(bad)
            with self.assertRaises(ValueError):g.tree(self.stage,True)
    def test_forbidden_names(self):
        for bad in (".env", "prokudina.mp4", "sub/kalchenko.jpg", "media/meshy_cache.json","a.pem"):
            with self.assertRaises(ValueError):g.forbidden(bad)
    def test_traversal_special_and_duplicate(self):
        for name,kind in (("../evil",tarfile.REGTYPE),("safe",tarfile.SYMTYPE),("same",tarfile.REGTYPE)):
            with tempfile.TemporaryDirectory(dir=self.root) as t:
                p=Path(t)/"a.tar.gz";dest=Path(t)/"dest";dest.mkdir()
                with tarfile.open(p,"w:gz") as tf:
                    m=tarfile.TarInfo(name);m.type=kind;m.linkname="/etc/passwd";tf.addfile(m)
                    if name=="same":tf.addfile(m)
                with self.assertRaises(ValueError):g.unpack(p,dest)
    @contextlib.contextmanager
    def deployment(self,health):
        receipt=self.state/"active.json"
        receipt.write_text(json.dumps({"source":"baseline","manifest_sha256":self.fp}))
        with mock.patch.multiple(g,LIVE=self.live,STATE=self.state,RECEIPT=receipt),mock.patch.object(g,"state_ok"),mock.patch.object(g,"validate_mount"),mock.patch.object(g,"read_receipt",side_effect=lambda:json.loads(receipt.read_text())),mock.patch.object(g,"health",side_effect=health),mock.patch.object(g.shutil,"disk_usage",return_value=os.statvfs("/").f_bavail and type("D",(),{"free":10*1024**3})()):
            yield receipt
    def test_changed_only_release_preserves_unrelated(self):
        # Existing unrelated file isn't in the candidate; must neither disappear nor be modified.
        (self.live/"unrelated.txt").write_text("keep")
        self.old=g.tree(self.live);self.fp=g.fingerprint(self.old)
        (self.stage/"index.html").write_text("new")
        (self.stage/"new.txt").write_text("added")
        archive=pack(self.stage)
        with self.deployment(lambda files:None) as receipt:
            g.deploy("a"*40,self.fp,hashlib.sha256(archive).hexdigest(),io.BytesIO(archive))
            self.assertEqual((self.live/"unrelated.txt").read_text(),"keep")
            self.assertEqual((self.live/"index.html").read_text(),"new")
            self.assertEqual(json.loads(receipt.read_text())["source"],"a"*40)
            backup=self.state/("transaction-"+"a"*40)/"backup"
            self.assertTrue((backup/"index.html").is_file())
            self.assertFalse((backup/"unrelated.txt").exists())
    def test_failure_rolls_back(self):
        (self.stage/"index.html").write_text("new")
        (self.stage/"new.txt").write_text("added")
        archive=pack(self.stage)
        def health(filemap):
            if filemap!=self.old:raise ValueError("new release health failed")
        with self.deployment(health) as receipt:
            with self.assertRaises(ValueError):g.deploy("b"*40,self.fp,hashlib.sha256(archive).hexdigest(),io.BytesIO(archive))
            self.assertEqual(g.tree(self.live),self.old)
            self.assertEqual(json.loads(receipt.read_text())["source"],"baseline")
            self.assertTrue((self.state/("transaction-"+"b"*40)/"ROLLED_BACK").is_file())
    def test_stale_manifest_refused_before_write(self):
        archive=pack(self.stage)
        with self.deployment(lambda files:None):
            with self.assertRaises(ValueError):g.deploy("c"*40,"0"*64,hashlib.sha256(archive).hexdigest(),io.BytesIO(archive))
            self.assertEqual(g.tree(self.live),self.old)


if __name__=="__main__":unittest.main()
