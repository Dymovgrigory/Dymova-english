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
        raise ValueError("Untrusted control file")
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
        raise ValueError("Bot not running")
    image = cmd("docker", "inspect", "--format", "{{.Image}}", CONTAINER)
    tag = cmd("docker", "inspect", "--format", "{{.Config.Image}}", CONTAINER)
    if not re.fullmatch(IMAGE_ID, image) or not re.fullmatch(OLD_TAG, tag):
        raise ValueError("Unexpected running image")
    for label, value in (
        ("com.docker.compose.project", "runtime"), ("com.docker.compose.service", "bot"),
        ("com.docker.compose.project.working_dir", str(RUNTIME)),
        ("com.docker.compose.project.config_files", str(COMPOSE)+","+str(OVERRIDE)),
    ):
        if cmd("docker", "inspect", "--format", '{{index .Config.Labels "'+label+'"}}', CONTAINER) != value:
            raise ValueError("Unexpected compose owner")
    mounts = json.loads(cmd("docker", "inspect", "--format", "{{json .Mounts}}", CONTAINER))
    expected = {("/opt/foxinburg/data", "/app/data", True),
                ("/opt/foxinburg/certs/bundle/ca-bundle.pem", "/etc/foxinburg/ca-bundle.pem", False)}
    actual = {(m["Source"], m["Destination"], m["RW"]) for m in mounts if m["Type"] == "bind"}
    if actual != expected or len(mounts) != 2:
        raise ValueError("Unexpected production mounts")
    ports = json.loads(cmd("docker","inspect","--format","{{json .HostConfig.PortBindings}}",CONTAINER))
    if ports != {"8000/tcp":[{"HostIp":"127.0.0.1","HostPort":"8000"}]}:
        raise ValueError("Unexpected port binding")
    return tag, image

def selector():
    data = trusted_file(OVERRIDE).read_bytes()
    if not re.fullmatch(rb"services:\s*bot:\s*image:\s*runtime-bot:[A-Za-z0-9._-]+\s*", data):
        raise ValueError("Override is no longer an image-only selector")
    return data

def receipt():
    r = json.loads(trusted_file(ACTIVE).read_text())
    if set(r) != {"source","tag","image_id","compose_sha256","override_sha256"}:
        raise ValueError("Invalid receipt shape")
    if not all(re.fullmatch(pattern,r[key]) for key,pattern in (
        ("source",HEX40), ("tag",OLD_TAG), ("image_id",IMAGE_ID),
        ("compose_sha256",HEX64),("override_sha256",HEX64))):
        raise ValueError("Invalid receipt values")
    return r

def verify_state(r):
    tag,image = inspect()
    if (tag,image) != (r["tag"],r["image_id"]):
        raise ValueError("Live image differs from receipt")
    if sha_file(trusted_file(COMPOSE)) != r["compose_sha256"] or sha_bytes(selector()) != r["override_sha256"]:
        raise ValueError("Compose changed outside the release gate")
    if cmd("docker","image","inspect","--format","{{.Id}}",tag) != image:
        raise ValueError("Live tag is no longer immutable")

def request_json(url, limit=8*1024**2):
    req = urllib.request.Request(url,headers={"User-Agent":"foxinburg-bot-release/1","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=12) as r:
        if r.status!=200: raise ValueError("Unexpected HTTP status")
        payload=r.read(limit+1)
    if len(payload)>limit: raise ValueError("Oversize HTTP response")
    return json.loads(payload)

def master_latest(revision):
    r=request_json(MAIN_URL,256*1024)
    if r.get("ref")!="refs/heads/main" or r.get("object",{}).get("sha")!=revision:
        raise ValueError("Release must be current GitHub main")

def health():
    internal = request_json("http://127.0.0.1:8000/health")
    public = request_json(PUBLIC+"/health")
    for h in (internal,public):
        if h.get("status")!="ok" or h.get("db_ok") is not True or h.get("llm_configured") is not True:
            raise ValueError("Bot or database health failed")
        if h.get("max_configured") is not True or h.get("telegram",{}).get("telegram_api_ok") is not True:
            raise ValueError("Messenger health failed")
        if not isinstance(h.get("kb_documents"),int) or h["kb_documents"]<=0:
            raise ValueError("Empty knowledge base")
        poll=h.get("telegram",{}).get("seconds_since_poll")
        if not isinstance(poll,(int,float)) or isinstance(poll,bool) or not 0<=poll<=180:
            raise ValueError("No recent successful Telegram poll")
    sc=request_json(PUBLIC+"/api/platform/schedule?days=1")
    if not isinstance(sc.get("data"),list) or not isinstance(sc.get("groups"),list) or not sc["groups"]:
        raise ValueError("Public schedule unavailable")
    if not isinstance(sc.get("freshness"),dict):
        raise ValueError("Public schedule freshness missing")

def await_health(tag, image, count=25):
    deadline=time.monotonic()+180
    for _ in range(count):
        if time.monotonic()>deadline: break
        try:
            if inspect()!=(tag,image): raise ValueError("Wrong image")
            health()
            return
        except Exception:
            time.sleep(4)
    raise ValueError("Release health failed")

def bounded_archive(stream, temp, checksum):
    gz=temp/"image.tar.gz"
    raw=temp/"image.tar"
    h=hashlib.sha256()
    n=0
    with gz.open("xb") as f:
        while block:=stream.read(1024*1024):
            n+=len(block)
            if n>MAX_COMPRESSED: raise ValueError("Compressed artifact too large")
            h.update(block)
            f.write(block)
    if n==0 or h.hexdigest()!=checksum: raise ValueError("Artifact digest mismatch")
    n=0
    with gzip.open(gz,"rb") as src, raw.open("xb") as dst:
        while block:=src.read(1024*1024):
            n+=len(block)
            if n>MAX_TAR: raise ValueError("Expanded artifact too large")
            dst.write(block)
    gz.unlink()
    return raw

def image_config(archive, tag, sha):
    with tarfile.open(archive,"r:") as tf:
        members={}
        size=0
        for m in tf:
            size+=m.size
            if size>MAX_TAR or len(members)>=MAX_MEMBERS:
                raise ValueError("Archive resource limit")
            p=PurePosixPath(m.name)
            if p.is_absolute() or not p.parts or ".." in p.parts or str(p) in members:
                raise ValueError("Invalid archive path")
            if not (m.isfile() or m.isdir()):
                raise ValueError("Nonregular image archive member")
            members[str(p)]=m
        def contents(name):
            m=members.get(name)
            if m is None or not m.isfile() or m.size>MAX_METADATA: raise ValueError("Invalid image metadata")
            return tf.extractfile(m).read(MAX_METADATA+1)
        manifest=json.loads(contents("manifest.json"))
        if len(manifest)!=1 or manifest[0].get("RepoTags")!=[tag]:
            raise ValueError("Archive must contain exactly one expected immutable image")
        entry=manifest[0]
        if not isinstance(entry.get("Config"),str) or not isinstance(entry.get("Layers"),list) or not entry["Layers"]:
            raise ValueError("Image manifest invalid")
        for layer in entry["Layers"]:
            if not isinstance(layer,str) or layer not in members or not members[layer].isfile():
                raise ValueError("Missing layer")
        config=contents(entry["Config"])
        c=json.loads(config)
        if c.get("architecture")!="amd64" or c.get("os")!="linux":
            raise ValueError("Wrong image architecture")
        if c.get("config",{}).get("Labels",{}).get("org.opencontainers.image.revision")!=sha:
            raise ValueError("Wrong image revision")
        return "sha256:"+sha_bytes(config)

def receive(stream, temp, tag, sha, checksum):
    if shutil.disk_usage(ROOT).free < 5*1024**3:
        raise ValueError("Insufficient disk for candidate and rollback")
    archive=bounded_archive(stream,temp,checksum)
    expected=image_config(archive,tag,sha)
    # Never overwrite a tag, even if retrying. Reuse only an identical already-loaded image.
    try: found=cmd("docker","image","inspect","--format","{{.Id}}",tag)
    except subprocess.CalledProcessError: found=None
    if found is None:
        # Quiet image load. Metadata and content are never printed to the runner.
        subprocess.run(["docker","load","-i",str(archive)],check=True,
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=240)
    elif found!=expected:
        raise ValueError("Immutable image tag collision")
    if cmd("docker","image","inspect","--format","{{.Id}}",tag)!=expected:
        raise ValueError("Loaded image identity differs")
    return expected

def db_backup(path):
    st=DATA.lstat()
    if not DATA.is_file() or DATA.is_symlink() or st.st_size<=0:
        raise ValueError("Production DB missing")
    if shutil.disk_usage(ROOT).free < st.st_size*2 + 256*1024**2:
        raise ValueError("Insufficient disk for protected rollback copy")
    # SQLite's live backup API includes WAL and does not copy a possibly-inconsistent main DB file.
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    os.close(fd)
    uri=DATA.resolve().as_uri()+"?mode=ro"
    with sqlite3.connect(uri,uri=True,timeout=15) as src, sqlite3.connect(path,timeout=15) as dst:
        deadline=time.monotonic()+120
        def progress(status, remaining, total):
            if time.monotonic()>deadline: raise ValueError("DB backup deadline")
        src.backup(dst,pages=128,progress=progress,sleep=0.1)
        if dst.execute("PRAGMA quick_check").fetchall()!=[("ok",)]:
            raise ValueError("Backup failed integrity check")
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
    if r["source"]!=expected: raise ValueError("Stale baseline")
    if sha==expected:
        print("already-active")
        return
    tag=TAG_PREFIX+sha
    attempt=ROOT/("release-"+sha+"-"+str(time.time_ns()))
    attempt.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(prefix=".artifact-",dir=ROOT) as td:
        image=receive(stream,Path(td),tag,sha,checksum)
    db_backup(attempt/"bot.db")
    old=selector()
    atomic(attempt/"previous-receipt.json",json.dumps(r,sort_keys=True).encode())
    atomic(attempt/"previous-override.yml",old)
    atomic(attempt/"candidate.json",json.dumps({"source":sha,"tag":tag,"image_id":image,"archive_sha256":checksum},sort_keys=True).encode())
    verify_state(r)
    master_latest(sha)
    new=("services:\n  bot:\n    image: "+tag+"\n").encode()
    changed=False
    try:
        changed=True
        atomic(OVERRIDE,new)
        compose()
        await_health(tag,image)
        new_receipt={"source":sha,"tag":tag,"image_id":image,"compose_sha256":r["compose_sha256"],"override_sha256":sha_bytes(new)}
        atomic(ACTIVE,json.dumps(new_receipt,sort_keys=True).encode())
        verify_state(new_receipt)
    except BaseException:
        if changed:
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
    if os.geteuid()!=0: raise ValueError("Root-owned gate required")
    if ROOT.is_symlink() or ROOT.stat().st_uid!=0 or ROOT.stat().st_mode&0o077:
        raise ValueError("Untrusted release directory")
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
        if not match: raise ValueError("Invalid command")
        release(*match.groups(),sys.stdin.buffer)

if __name__=="__main__":
    try: main()
    except BaseException:
        print("release-not-confirmed; inspect root-owned release record and live health",file=sys.stderr)
        sys.exit(1)
