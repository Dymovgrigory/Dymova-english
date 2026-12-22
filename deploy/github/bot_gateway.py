#!/usr/bin/python3
"""Direct CI release gate for the common Foxinburg Telegram/MAX bot."""
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request

RUNTIME = Path("/opt/foxinburg/runtime")
COMPOSE = RUNTIME / "compose.yml"
# Historical file name; the direct deploy uses only the root-owned image selector, never Pult.
OVERRIDE = RUNTIME / "pult-bot.override.yml"
ROOT = Path("/opt/foxinburg/bot-github-releases")
ACTIVE = ROOT / "active.json"
DATA = Path("/opt/foxinburg/data/bot.db")
CONTAINER = "foxinburg-bot"
TAG_PREFIX = "runtime-bot:github-"
MAIN_URL = "https://api.github.com/repos/Dymovgrigory/Dymova-english/git/ref/heads/main"
PUBLIC = "https://bot.dymova-english.ru"
HEX40 = r"[0-9a-f]{40}"
HEX64 = r"[0-9a-f]{64}"
IMAGE_ID = "sha256:" + HEX64
OLD_TAG = r"runtime-bot:[A-Za-z0-9._-]+"
MAX_COMPRESSED = 512 * 1024**2
MAX_TAR = 2 * 1024**3
MAX_METADATA = 2 * 1024**2
MAX_MEMBERS = 10000

class GateError(ValueError):
    """Fixed diagnostic messages only; no upstream exception text."""

PHASE = "startup"

def phase(name):
    global PHASE
    PHASE = name

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha_file(p):
    with p.open("rb") as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1024*1024), b""):
            h.update(block)
        return h.hexdigest()

def trusted_file(p):
    st = p.lstat()
    if not p.is_file() or p.is_symlink() or st.st_uid != 0 or st.st_mode & 0o022:
        raise GateError("Untrusted control file")
    return p

def cmd(*args, timeout=45):
    return subprocess.check_output(args, text=True, timeout=timeout,
                                   stderr=subprocess.DEVNULL).strip()

def atomic(path, bytes_):
    fd, name = tempfile.mkstemp(prefix=".github-bot-", dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(bytes_)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(name, 0o600)
        os.replace(name, path)
        dirfd = os.open(path.parent, os.O_RDONLY)
        try: os.fsync(dirfd)
        finally: os.close(dirfd)
    finally:
        if os.path.exists(name): os.unlink(name)

def inspect():
    if cmd("docker", "inspect", "--format", "{{.State.Running}}", CONTAINER) != "true":
        raise GateError("Bot not running")
    image = cmd("docker", "inspect", "--format", "{{.Image}}", CONTAINER)
    tag = cmd("docker", "inspect", "--format", "{{.Config.Image}}", CONTAINER)
    if not re.fullmatch(IMAGE_ID, image) or not re.fullmatch(OLD_TAG, tag):
        raise GateError("Unexpected running image")
    for label, value in (
        ("com.docker.compose.project", "runtime"), ("com.docker.compose.service", "bot"),
        ("com.docker.compose.project.working_dir", str(RUNTIME)),
        ("com.docker.compose.project.config_files", str(COMPOSE)+","+str(OVERRIDE)),
    ):
        if cmd("docker", "inspect", "--format", '{{index .Config.Labels "'+label+'"}}', CONTAINER) != value:
            raise GateError("Unexpected compose owner")
    mounts = json.loads(cmd("docker", "inspect", "--format", "{{json .Mounts}}", CONTAINER))
    expected = {("/opt/foxinburg/data", "/app/data", True),
                ("/opt/foxinburg/certs/bundle/ca-bundle.pem", "/etc/foxinburg/ca-bundle.pem", False)}
    actual = {(m["Source"], m["Destination"], m["RW"]) for m in mounts if m["Type"] == "bind"}
    if actual != expected or len(mounts) != 2:
        raise GateError("Unexpected production mounts")
    ports = json.loads(cmd("docker","inspect","--format","{{json .HostConfig.PortBindings}}",CONTAINER))
    if ports != {"8000/tcp":[{"HostIp":"127.0.0.1","HostPort":"8000"}]}:
        raise GateError("Unexpected port binding")
    return tag, image

def selector():
    data = trusted_file(OVERRIDE).read_bytes()
    if not re.fullmatch(rb"services:\s*bot:\s*image:\s*runtime-bot:[A-Za-z0-9._-]+\s*", data):
        raise GateError("Override is no longer an image-only selector")
    return data

def receipt():
    r = json.loads(trusted_file(ACTIVE).read_text())
    if set(r) != {"source","tag","image_id","compose_sha256","override_sha256"}:
        raise GateError("Invalid receipt shape")
    if not all(re.fullmatch(pattern,r[key]) for key,pattern in (
        ("source",HEX40), ("tag",OLD_TAG), ("image_id",IMAGE_ID),
        ("compose_sha256",HEX64),("override_sha256",HEX64))):
        raise GateError("Invalid receipt values")
    return r

def verify_state(r):
    tag,image = inspect()
    if (tag,image) != (r["tag"],r["image_id"]):
        raise GateError("Live image differs from receipt")
    if sha_file(trusted_file(COMPOSE)) != r["compose_sha256"] or sha_bytes(selector()) != r["override_sha256"]:
        raise GateError("Compose changed outside the release gate")
    if cmd("docker","image","inspect","--format","{{.Id}}",tag) != image:
        raise GateError("Live tag is no longer immutable")

def request_json(url, limit=8*1024**2):
    req = urllib.request.Request(url,headers={"User-Agent":"foxinburg-bot-release/1","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=12) as r:
        if r.status!=200: raise GateError("Unexpected HTTP status")
        payload=r.read(limit+1)
    if len(payload)>limit: raise GateError("Oversize HTTP response")
    return json.loads(payload)

def master_latest(revision):
    r=request_json(MAIN_URL,256*1024)
    if r.get("ref")!="refs/heads/main" or r.get("object",{}).get("sha")!=revision:
        raise GateError("Release must be current GitHub main")

def health():
    internal = request_json("http://127.0.0.1:8000/health")
    public = request_json(PUBLIC+"/health")
    for h in (internal,public):
        if h.get("status")!="ok" or h.get("db_ok") is not True or h.get("llm_configured") is not True:
            raise GateError("Bot or database health failed")
        if h.get("max_configured") is not True or h.get("telegram",{}).get("telegram_api_ok") is not True:
            raise GateError("Messenger health failed")
        if not isinstance(h.get("kb_documents"),int) or h["kb_documents"]<=0:
            raise GateError("Empty knowledge base")
        poll=h.get("telegram",{}).get("seconds_since_poll")
        if not isinstance(poll,(int,float)) or isinstance(poll,bool) or not 0<=poll<=180:
            raise GateError("No recent successful Telegram poll")
    sc=request_json(PUBLIC+"/api/platform/schedule?days=1")
    if not isinstance(sc.get("data"),list) or not isinstance(sc.get("groups"),list) or not sc["groups"]:
        raise GateError("Public schedule unavailable")
    if not isinstance(sc.get("freshness"),dict):
        raise GateError("Public schedule freshness missing")

def await_health(tag, image, count=25):
    deadline=time.monotonic()+180
    for _ in range(count):
        if time.monotonic()>deadline: break
        try:
            if inspect()!=(tag,image): raise GateError("Wrong image")
            health()
            return
        except Exception:
            time.sleep(4)
    raise GateError("Release health failed")

def bounded_archive(stream, temp, checksum):
    gz=temp/"image.tar.gz"
    raw=temp/"image.tar"
    h=hashlib.sha256()
    n=0
    with gz.open("xb") as f:
        while block:=stream.read(1024*1024):
            n+=len(block)
            if n>MAX_COMPRESSED: raise GateError("Compressed artifact too large")
            h.update(block)
            f.write(block)
    if n==0 or h.hexdigest()!=checksum: raise GateError("Artifact digest mismatch")
    n=0
    with gzip.open(gz,"rb") as src, raw.open("xb") as dst:
        while block:=src.read(1024*1024):
            n+=len(block)
            if n>MAX_TAR: raise GateError("Expanded artifact too large")
            dst.write(block)
    gz.unlink()
    return raw

def image_config(archive, tag, sha):
    """Return exact allowed Docker identities and expected platform metadata.

    Docker's classic image store identifies an image by config digest. The
    containerd store may identify the same loaded image by the OCI image/index
    descriptor digest. Trust neither a bare label nor an arbitrary descriptor:
    verify every linked OCI blob and the exact platform/config/layer chain.
    """
    with tarfile.open(archive,"r:") as tf:
        members={}
        size=0
        for m in tf:
            size+=m.size
            if size>MAX_TAR or len(members)>=MAX_MEMBERS:
                raise GateError("Archive resource limit")
            p=PurePosixPath(m.name)
            if p.is_absolute() or not p.parts or ".." in p.parts or str(p) in members:
                raise GateError("Invalid archive path")
            if not (m.isfile() or m.isdir()):
                raise GateError("Nonregular image archive member")
            members[str(p)]=m
        def contents(name):
            m=members.get(name)
            if m is None or not m.isfile() or m.size>MAX_METADATA:
                raise GateError("Invalid image metadata")
            return tf.extractfile(m).read(MAX_METADATA+1)
        manifest=json.loads(contents("manifest.json"))
        if not isinstance(manifest,list) or len(manifest)!=1 or manifest[0].get("RepoTags")!=[tag]:
            raise GateError("Archive must contain exactly one expected immutable image")
        entry=manifest[0]
        if not isinstance(entry.get("Config"),str) or not isinstance(entry.get("Layers"),list) or not entry["Layers"]:
            raise GateError("Image manifest invalid")
        for layer in entry["Layers"]:
            if not isinstance(layer,str) or layer not in members or not members[layer].isfile():
                raise GateError("Missing layer")
        config=contents(entry["Config"])
        c=json.loads(config)
        if c.get("architecture")!="amd64" or c.get("os")!="linux":
            raise GateError("Wrong image architecture")
        if c.get("config",{}).get("Labels",{}).get("org.opencontainers.image.revision")!=sha:
            raise GateError("Wrong image revision")
        config_id="sha256:"+sha_bytes(config)
        layers=c.get("rootfs",{}).get("diff_ids")
        if (c.get("rootfs",{}).get("type")!="layers" or not isinstance(layers,list)
                or len(layers)!=len(entry["Layers"])
                or not all(isinstance(x,str) and re.fullmatch(IMAGE_ID,x) for x in layers)):
            raise GateError("Invalid rootfs layer identities")
        ids={config_id}
        if "index.json" in members:
            index=json.loads(contents("index.json"))
            roots=index.get("manifests")
            if index.get("schemaVersion")!=2 or not isinstance(roots,list) or len(roots)!=1:
                raise GateError("OCI archive must have one image root")
            root=roots[0]
            if root.get("annotations",{}).get("io.containerd.image.name") not in {tag,"docker.io/library/"+tag}:
                raise GateError("OCI root tag differs")
            verified=set()
            def blob(desc, metadata=False):
                digest=desc.get("digest")
                if not isinstance(digest,str) or not re.fullmatch(IMAGE_ID,digest):
                    raise GateError("Invalid OCI descriptor digest")
                name="blobs/sha256/"+digest[7:]
                m=members.get(name)
                if m is None or not m.isfile() or desc.get("size")!=m.size:
                    raise GateError("OCI blob size or path differs")
                if metadata:
                    data=contents(name)
                    if "sha256:"+sha_bytes(data)!=digest:
                        raise GateError("OCI metadata digest differs")
                    verified.add(digest)
                    return data
                if digest not in verified:
                    h=hashlib.sha256()
                    with tf.extractfile(m) as f:
                        for block in iter(lambda:f.read(1024*1024),b""):
                            h.update(block)
                    if "sha256:"+h.hexdigest()!=digest:
                        raise GateError("OCI layer digest differs")
                    verified.add(digest)
                return name
            index_type="application/vnd.oci.image.index.v1+json"
            image_type="application/vnd.oci.image.manifest.v1+json"
            root_data=json.loads(blob(root,True))
            if root_data.get("schemaVersion")!=2 or root_data.get("mediaType")!=root.get("mediaType"):
                raise GateError("OCI root format differs")
            if root.get("mediaType")==index_type:
                manifests=root_data.get("manifests")
                if not isinstance(manifests,list) or not manifests:
                    raise GateError("OCI index invalid")
                platform_images=[x for x in manifests if x.get("platform",{}).get("architecture")=="amd64" and x.get("platform",{}).get("os")=="linux"]
                if len(platform_images)!=1:
                    raise GateError("OCI index requires exactly one Linux AMD64 image")
                platform=platform_images[0]
                for extra in manifests:
                    if extra is platform: continue
                    annotations=extra.get("annotations",{})
                    if (extra.get("platform")!={"architecture":"unknown","os":"unknown"}
                            or annotations.get("vnd.docker.reference.type")!="attestation-manifest"
                            or annotations.get("vnd.docker.reference.digest")!=platform.get("digest")
                            or extra.get("mediaType")!=image_type):
                        raise GateError("Unexpected OCI platform/attestation")
                    att=json.loads(blob(extra,True))
                    if att.get("schemaVersion")!=2 or att.get("mediaType")!=image_type:
                        raise GateError("Invalid OCI attestation")
                    blob(att["config"])
                    for layer in att["layers"]: blob(layer)
            elif root.get("mediaType")==image_type:
                platform=root
            else:
                raise GateError("Unsupported OCI root media type")
            if platform.get("mediaType")!=image_type:
                raise GateError("Unsupported OCI platform image")
            image_manifest=json.loads(blob(platform,True))
            if image_manifest.get("schemaVersion")!=2 or image_manifest.get("mediaType")!=image_type:
                raise GateError("Invalid OCI platform manifest")
            config_desc=image_manifest["config"]
            if config_desc.get("digest")!=config_id or "blobs/sha256/"+config_id[7:]!=entry["Config"] or blob(config_desc,True)!=config:
                raise GateError("OCI config differs from Docker manifest")
            oci_layers=image_manifest["layers"]
            if not isinstance(oci_layers,list) or [blob(x) for x in oci_layers]!=entry["Layers"]:
                raise GateError("OCI layers differ from Docker manifest")
            # Each digest is now tied to the exact validated image graph.
            ids.update((root["digest"],platform["digest"]))
        return {"ids":ids,"rootfs":layers,"revision":sha}

def loaded_identity(tag, expected):
    found=cmd("docker","image","inspect","--format","{{.Id}}",tag)
    if found not in expected["ids"]:
        raise GateError("Loaded image identity differs")
    fmt='{{json .RootFS.Layers}}'
    if json.loads(cmd("docker","image","inspect","--format",fmt,tag))!=expected["rootfs"]:
        raise GateError("Loaded image rootfs differs")
    fmt='{{.Architecture}} {{.Os}} {{index .Config.Labels "org.opencontainers.image.revision"}}'
    if cmd("docker","image","inspect","--format",fmt,tag)!="amd64 linux "+expected["revision"]:
        raise GateError("Loaded image platform/revision differs")
    return found

def receive(stream, temp, tag, sha, checksum):
    phase("archive")
    if shutil.disk_usage(ROOT).free < 5*1024**3:
        raise GateError("Insufficient disk for candidate and rollback")
    archive=bounded_archive(stream,temp,checksum)
    phase("image-validation")
    expected=image_config(archive,tag,sha)
    phase("image-load")
    try: found=cmd("docker","image","inspect","--format","{{.Id}}",tag)
    except subprocess.CalledProcessError: found=None
    if found is None:
        subprocess.run(["docker","load","-i",str(archive)],check=True,
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=240)
    elif found not in expected["ids"]:
        raise GateError("Immutable image tag collision")
    phase("image-identity")
    return loaded_identity(tag,expected)

def db_backup(path):
    st=DATA.lstat()
    if not DATA.is_file() or DATA.is_symlink() or st.st_size<=0:
        raise GateError("Production DB missing")
    if shutil.disk_usage(ROOT).free < st.st_size*2 + 256*1024**2:
        raise GateError("Insufficient disk for protected rollback copy")
    # SQLite's live backup API includes WAL and does not copy a possibly-inconsistent main DB file.
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    os.close(fd)
    uri=DATA.resolve().as_uri()+"?mode=ro"
    with sqlite3.connect(uri,uri=True,timeout=15) as src, sqlite3.connect(path,timeout=15) as dst:
        deadline=time.monotonic()+120
        def progress(status, remaining, total):
            if time.monotonic()>deadline: raise GateError("DB backup deadline")
        src.backup(dst,pages=128,progress=progress,sleep=0.1)
        if dst.execute("PRAGMA quick_check").fetchall()!=[("ok",)]:
            raise GateError("Backup failed integrity check")
    os.chmod(path,0o600)

def compose():
    subprocess.run(["docker","compose","-p","runtime","-f",str(COMPOSE),
                    "-f",str(OVERRIDE),"up","-d","--no-build","--pull","never",
                    "--no-deps","--force-recreate","bot"],cwd=RUNTIME,check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=180)

def cleanup_backups(active):
    # Keep the four most recent successful/rolled-back releases, and never remove active
    # image or its immediate predecessor. Root-owned backups are not exposed via HTTP.
    backups=sorted((p for p in ROOT.glob("release-*") if p.is_dir() and not p.is_symlink()),key=lambda p:p.stat().st_mtime,reverse=True)
    for p in backups[4:]:
        # Receipt/image archives remain for audit; retire only DB snapshots of old releases.
        old=p/"bot.db"
        if old.is_file() and not old.is_symlink():
            old.unlink()

def release(sha, expected, checksum, stream):
    r=receipt()
    verify_state(r)
    health()
    master_latest(sha)
    if r["source"]!=expected: raise GateError("Stale baseline")
    if sha==expected:
        print("already-active")
        return
    tag=TAG_PREFIX+sha
    attempt=ROOT/("release-"+sha+"-"+str(time.time_ns()))
    attempt.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(prefix=".artifact-",dir=ROOT) as td:
        image=receive(stream,Path(td),tag,sha,checksum)
    phase("db-backup")
    db_backup(attempt/"bot.db")
    old=selector()
    atomic(attempt/"previous-receipt.json",json.dumps(r,sort_keys=True).encode())
    atomic(attempt/"previous-override.yml",old)
    atomic(attempt/"candidate.json",json.dumps({"source":sha,"tag":tag,"image_id":image,"archive_sha256":checksum},sort_keys=True).encode())
    verify_state(r)
    master_latest(sha)
    new=("services:\n  bot:\n    image: "+tag+"\n").encode()
    phase("switch")
    changed=False
    try:
        changed=True
        atomic(OVERRIDE,new)
        compose()
        phase("health")
        await_health(tag,image)
        new_receipt={"source":sha,"tag":tag,"image_id":image,"compose_sha256":r["compose_sha256"],"override_sha256":sha_bytes(new)}
        atomic(ACTIVE,json.dumps(new_receipt,sort_keys=True).encode())
        verify_state(new_receipt)
    except BaseException:
        if changed:
            phase("rollback")
            # Restore only the old image and selector; never overwrite production DB or
            # undo new customer activity. DB backup is for operator-controlled recovery.
            atomic(OVERRIDE,old)
            compose()
            await_health(r["tag"],r["image_id"])
            atomic(ACTIVE,json.dumps(r,sort_keys=True).encode())
            verify_state(r)
        raise
    try: cleanup_backups(new_receipt)
    except OSError: pass  # retain extra snapshots; confirmed release remains active
    print("released")

def main():
    os.umask(0o077)
    if os.geteuid()!=0: raise GateError("Root-owned gate required")
    if ROOT.is_symlink() or ROOT.stat().st_uid!=0 or ROOT.stat().st_mode&0o077:
        raise GateError("Untrusted release directory")
    line=sys.stdin.buffer.readline(257).decode("ascii").rstrip("\n")
    with (ROOT/"release.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if line=="status":
            r=receipt()
            verify_state(r)
            health()
            print(r["source"])
            return
        match=re.fullmatch(rf"deploy ({HEX40}) ({HEX40}) ({HEX64})",line)
        if not match: raise GateError("Invalid command")
        release(*match.groups(),sys.stdin.buffer)

if __name__=="__main__":
    try: main()
    except BaseException as exc:
        detail=str(exc) if isinstance(exc,GateError) else type(exc).__name__
        print(f"release-not-confirmed; phase={PHASE}; {detail}",file=sys.stderr)
        sys.exit(1)
