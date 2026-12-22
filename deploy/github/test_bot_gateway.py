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
    cfg=json.dumps({"architecture":arch,"os":"linux","rootfs":{"type":"layers","diff_ids":["sha256:"+"7"*64]},"config":{"Labels":{"org.opencontainers.image.revision":revision}}}).encode()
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
            self.assertEqual(g.image_config(p,TAG,SHA)["ids"],{expected})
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

def oci_fixture(path, corrupt=False, wrong_platform=False):
    blobs={}
    image_type="application/vnd.oci.image.manifest.v1+json"
    index_type="application/vnd.oci.image.index.v1+json"
    diff="sha256:"+"7"*64
    def make_blob(data, typ):
        if not isinstance(data,bytes): data=json.dumps(data).encode()
        h=hashlib.sha256(data).hexdigest()
        blobs["blobs/sha256/"+h]=data
        return {"digest":"sha256:"+h,"size":len(data),"mediaType":typ}
    cfg=make_blob({"architecture":"amd64","os":"linux","rootfs":{"type":"layers","diff_ids":[diff]},"config":{"Labels":{"org.opencontainers.image.revision":SHA}}},"application/vnd.oci.image.config.v1+json")
    layer=make_blob(b"synthetic-layer","application/vnd.oci.image.layer.v1.tar+gzip")
    image=make_blob({"schemaVersion":2,"mediaType":image_type,"config":cfg,"layers":[layer]},image_type)
    image["platform"]={"architecture":"arm64" if wrong_platform else "amd64","os":"linux"}
    att_config=make_blob(b"synthetic-attestation-conf","application/vnd.oci.image.config.v1+json")
    att_layer=make_blob(b"synthetic-attestation","application/vnd.in-toto+json")
    att=make_blob({"schemaVersion":2,"mediaType":image_type,"config":att_config,"layers":[att_layer]},image_type)
    att.update({"platform":{"architecture":"unknown","os":"unknown"},"annotations":{"vnd.docker.reference.type":"attestation-manifest","vnd.docker.reference.digest":image["digest"]}})
    root=make_blob({"schemaVersion":2,"mediaType":index_type,"manifests":[image,att]},index_type)
    root["annotations"]={"io.containerd.image.name":"docker.io/library/"+TAG}
    entries=dict(blobs)
    entries["manifest.json"]=json.dumps([{"Config":"blobs/sha256/"+cfg["digest"][7:],"RepoTags":[TAG],"Layers":["blobs/sha256/"+layer["digest"][7:]]}]).encode()
    entries["index.json"]=json.dumps({"schemaVersion":2,"mediaType":index_type,"manifests":[root]}).encode()
    if corrupt: entries["blobs/sha256/"+layer["digest"][7:]]=b"Z"+blobs["blobs/sha256/"+layer["digest"][7:]][1:]
    with tarfile.open(path,"w") as tf:
        for name,data in entries.items():
            info=tarfile.TarInfo(name);info.size=len(data);tf.addfile(info,io.BytesIO(data))
    return {"ids":{cfg["digest"],image["digest"],root["digest"]},"rootfs":[diff],"revision":SHA}

class TestOCI(unittest.TestCase):
    def test_containerd_index_and_classic_config(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"oci.tar"
            expected=oci_fixture(p)
            self.assertEqual(g.image_config(p,TAG,SHA),expected)
            for identity in expected["ids"]:
                with patch.object(g,"cmd",side_effect=[identity,json.dumps(expected["rootfs"]),"amd64 linux "+SHA]):
                    self.assertEqual(g.loaded_identity(TAG,expected),identity)
    def test_reject_bad_graph(self):
        for opts in ({"corrupt":True},{"wrong_platform":True}):
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/"oci.tar";oci_fixture(p,**opts)
                with self.assertRaises(ValueError):g.image_config(p,TAG,SHA)
    def test_reject_loaded_id_or_platform_or_rootfs(self):
        accepted={"ids":{"sha256:"+"f"*64},"rootfs":["sha256:"+"b"*64],"revision":SHA}
        for responses in (["sha256:"+"0"*64],
                          ["sha256:"+"f"*64,json.dumps(["sha256:"+"a"*64])],
                          ["sha256:"+"f"*64,json.dumps(accepted["rootfs"]),"arm64 linux "+SHA]):
            with patch.object(g,"cmd",side_effect=responses),self.assertRaises(ValueError):
                g.loaded_identity(TAG,accepted)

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
