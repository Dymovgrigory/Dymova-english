#!/usr/bin/python3
"""Root-owned, fail-closed static-site release gateway. No arbitrary shell."""
from __future__ import annotations
import contextlib
import hashlib
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath
import fcntl

LIVE=Path("/opt/foxinburg/Dymova-english/prototype/dist")
STATE=Path("/opt/foxinburg/site-github-releases")
RECEIPT=STATE/"active.json"
BASE="https://dymova-english.ru"
PROTECTED=("wow/foxi-analytics.js","cf56b66b5053496f8247275e560f10c3.txt")
MAX_ARCHIVE=1536*1024**2
MAX_EXPANDED=2304*1024**2
MAX_MEMBERS=20000
HEX40=r"[0-9a-f]{40}"
HEX64=r"[0-9a-f]{64}"
FORMER=re.compile(r"кальченко|прокудин[а-яё]*|kalchenko|prokudina",re.I)
KEY=re.compile(rb"(?i)(?:\bsk-(?:or-|proj-)?[A-Za-z0-9_-]{24,}|\bam-[A-Za-z0-9_-]{24,}|\bbb_[a-z0-9_]{25,}|\bAKIA[A-Z0-9]{16}\b|BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY)")
TEXT={".html",".htm",".xml",".json",".js",".css",".txt",".svg",".yml",".yaml",".webmanifest",".map"}
BAD_NAMES=re.compile(r"(^|/)(?:\.git|\.env(?:\..*)?|\.ssh|\.secrets|\.DS_Store|__pycache__|meshy_(?:cache|jobs[^/]*)\.json)(?:/|$)",re.I)
MAX_TEXT=32*1024**2


def fail(msg): raise ValueError(msg)


def file_hash(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()


def safe_rel(name):
    p=PurePosixPath(name)
    if p.is_absolute() or not p.parts or any(x in (".","..") for x in p.parts) or any(c in name for c in ("\x00","\\","\n","\r")):
        fail("Invalid path")
    return p


def forbidden(name):
    if FORMER.search(name) or BAD_NAMES.search(name) or PurePosixPath(name).suffix.lower() in {".pem",".key",".p12",".pfx",".sqlite",".sqlite3",".db",".sql",".log",".bak",".zip",".tar",".gz",".py",".php",".sh"}:
        fail("Forbidden public artifact path")


def validate_file(path,rel):
    forbidden(rel)
    if path.suffix.lower() in TEXT:
        if path.stat().st_size>MAX_TEXT:fail("Oversized text file")
        data=path.read_bytes()
        if KEY.search(data) or FORMER.search(data.decode("utf-8",errors="replace")):
            fail("Forbidden public artifact content")


def tree(root, candidate=False):
    if not root.is_dir() or root.is_symlink():fail("Invalid tree")
    result={}
    for path in root.rglob("*"):
        rel=path.relative_to(root).as_posix()
        safe_rel(rel)
        mode=path.lstat().st_mode
        if stat.S_ISLNK(mode):fail("Symlink in tree")
        if stat.S_ISDIR(mode):continue
        if not stat.S_ISREG(mode):fail("Non-regular file")
        if candidate:validate_file(path,rel)
        result[rel]=file_hash(path)
    if not result:fail("Empty tree")
    return result


def fingerprint(files):
    return hashlib.sha256(json.dumps(files,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def sitemap(root):
    p=root/"sitemap.xml"
    if not p.is_file() or p.stat().st_size>20*1024**2:fail("Missing or invalid sitemap")
    raw=p.read_bytes()
    if re.search(rb"<!DOCTYPE|<!ENTITY",raw,re.I):fail("Unsafe XML")
    r=ET.fromstring(raw)
    if r.tag.split("}")[-1]!="urlset":fail("Expected URL set")
    out=set()
    for loc in r.findall(".//{*}loc"):
        x=urllib.parse.urlsplit(loc.text or "")
        if x.scheme!="https" or x.netloc!="dymova-english.ru" or x.query or x.fragment:fail("Unexpected sitemap URL")
        path=urllib.parse.unquote(x.path).rstrip("/") or "/"
        if path!="/":safe_rel(path[1:])
        out.add(path)
    if not out:fail("Empty sitemap")
    return out


def validate_candidate(stage,live,old,new):
    for name in ("index.html","sitemap.xml","robots.txt",*PROTECTED):
        if name not in old or name not in new:fail("Missing mandatory public file")
    for name in PROTECTED:
        if new[name]!=old[name]:fail("Protected public file changed")
    if re.search(r"(?im)^\s*disallow:\s*/\s*$",(stage/"robots.txt").read_text()):fail("Production robots excludes all paths")
    if re.search(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\'][^"\']*noindex', (stage/"index.html").read_text(),re.I):fail("Production noindex")
    old_urls=sitemap(live); new_urls=sitemap(stage)
    if not old_urls.issubset(new_urls):fail("Existing sitemap URLs missing from release")
    for url in new_urls:
        x=url.lstrip("/")
        if url=="/":continue
        if x not in new and x+"/index.html" not in new and x+".html" not in new:
            fail("Sitemap URL lacks candidate file")
    return len(new_urls)


def unpack(archive,stage):
    names=set(); total=0; count=0
    with tarfile.open(archive,"r:gz") as tf:
        for member in tf:
            count+=1
            total+=member.size
            if count>MAX_MEMBERS or member.size<0 or total>MAX_EXPANDED:fail("Archive resource limit")
            if member.name in (".","./") and member.isdir():continue
            name=safe_rel(member.name); rel=name.as_posix()
            if rel in names or not (member.isfile() or member.isdir()):fail("Duplicate/special archive entry")
            names.add(rel); forbidden(rel)
            dest=stage.joinpath(*name.parts)
            if member.isdir():
                dest.mkdir(parents=True,exist_ok=True)
            else:
                dest.parent.mkdir(parents=True,exist_ok=True)
                stream=tf.extractfile(member)
                if stream is None:fail("Cannot extract file")
                with dest.open("xb") as f:shutil.copyfileobj(stream,f)
                validate_file(dest,rel)


def state_ok():
    if not STATE.is_dir() or STATE.is_symlink() or STATE.stat().st_uid!=0 or STATE.stat().st_mode&0o022:fail("Unsafe gateway state directory")
    if not LIVE.is_dir() or LIVE.is_symlink():fail("Invalid live tree")


def validate_mount():
    out=subprocess.check_output(["docker","inspect","--format",'{{range .Mounts}}{{if eq .Destination "/srv/site"}}{{println .Source}}{{end}}{{end}}',"foxinburg-web"],timeout=15,text=True).strip()
    if Path(out).resolve()!=LIVE.resolve():fail("Unexpected live mount")


def read_receipt():
    if RECEIPT.is_symlink() or not RECEIPT.is_file() or RECEIPT.stat().st_uid!=0 or RECEIPT.stat().st_mode&0o022:fail("Unsafe active receipt")
    r=json.loads(RECEIPT.read_text())
    if set(r)!={"source","manifest_sha256"} or not re.fullmatch(r"(?:baseline|"+HEX40+")",r["source"]) or not re.fullmatch(HEX64,r["manifest_sha256"]):fail("Invalid active receipt")
    return r


def atomic_json(path,data):
    fd,name=tempfile.mkstemp(prefix=".receipt-",dir=path.parent)
    try:
        with os.fdopen(fd,"w") as f:
            json.dump(data,f,sort_keys=True); f.write("\n");f.flush();os.fsync(f.fileno())
        os.replace(name,path)
    finally:
        if os.path.exists(name):os.unlink(name)


def write_file(src,dst,original=None):
    dst.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix=".site-release-",dir=dst.parent)
    try:
        with os.fdopen(fd,"wb") as f,src.open("rb") as inp:
            shutil.copyfileobj(inp,f);f.flush();os.fsync(f.fileno())
        if original is not None:
            os.chmod(name,stat.S_IMODE(original.st_mode));os.chown(name,original.st_uid,original.st_gid)
        else:os.chmod(name,0o644)
        os.replace(name,dst)
    finally:
        if os.path.exists(name):os.unlink(name)


def health(files):
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    samples=("", "sitemap.xml", *PROTECTED)
    for key in ("preparation/index.html","geo/kazan/index.html"):
        if key in files:samples+= (key,)
    for rel in samples:
        name=rel or "index.html"
        url=BASE+"/"+(rel.removesuffix("index.html") if rel.endswith("index.html") else rel)
        req=urllib.request.Request(url+"?release-check="+str(time.time_ns()),headers={"Cache-Control":"no-cache","Accept-Encoding":"identity","User-Agent":"FoxinburgReleaseHealth/1"})
        with opener.open(req,timeout=12) as response:
            if response.status!=200:fail("Public health status")
            h=hashlib.sha256();n=0
            while chunk:=response.read(1024*1024):
                n+=len(chunk)
                if n>MAX_TEXT:fail("Public response too large")
                h.update(chunk)
            if h.hexdigest()!=files[name]:fail("Public health content differs")


def locked():
    return (STATE/"release.lock").open("a")


def ensure_no_pending():
    if any(STATE.glob("transaction-*/PENDING")):fail("Interrupted transaction requires local recovery")


def initialize(expected):
    state_ok(); validate_mount()
    with locked() as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ensure_no_pending()
        if RECEIPT.exists():fail("Receipt already exists")
        current=tree(LIVE)
        if fingerprint(current)!=expected:fail("Baseline fingerprint differs")
        health(current)
        atomic_json(RECEIPT,{"source":"baseline","manifest_sha256":expected})
        print("initialized-baseline")


def status():
    state_ok();validate_mount()
    with locked() as lock:
        fcntl.flock(lock,fcntl.LOCK_SH|fcntl.LOCK_NB)
        ensure_no_pending()
        current=tree(LIVE); r=read_receipt()
        if fingerprint(current)!=r["manifest_sha256"]:fail("Live files drifted from active receipt")
        health(current)
        print(r["source"],r["manifest_sha256"])


def deploy(sha,expected,checksum,stdin):
    state_ok();validate_mount()
    with locked() as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ensure_no_pending()
        r=read_receipt(); old=tree(LIVE)
        oldfp=fingerprint(old)
        if oldfp!=expected or oldfp!=r["manifest_sha256"]:fail("Release baseline drift")
        if r["source"]==sha:
            health(old);print("already-active",oldfp);return
        if shutil.disk_usage(STATE).free<MAX_ARCHIVE+MAX_EXPANDED+512*1024**2:fail("Insufficient disk reserve")
        transaction=STATE/("transaction-"+sha)
        if transaction.exists():fail("Previous release attempt requires local review")
        with tempfile.TemporaryDirectory(prefix=".candidate-",dir=STATE) as tmp:
            root=Path(tmp); archive=root/"artifact.tar.gz"; h=hashlib.sha256();size=0
            with archive.open("xb") as f:
                while chunk:=stdin.read(1024*1024):
                    size+=len(chunk)
                    if size>MAX_ARCHIVE:fail("Archive too large")
                    h.update(chunk);f.write(chunk)
            if h.hexdigest()!=checksum:fail("Archive checksum mismatch")
            stage=root/"dist";stage.mkdir();unpack(archive,stage)
            new=tree(stage,candidate=True); validate_candidate(stage,LIVE,old,new)
            changed=[p for p in new if new[p]!=old.get(p)]
            replaced=[p for p in changed if p in old]
            added=[p for p in changed if p not in old]
            if shutil.disk_usage(STATE).free<sum((LIVE/p).stat().st_size for p in replaced)+512*1024**2:fail("Insufficient rollback reserve")
            if tree(LIVE)!=old:fail("Live changed concurrently")
            health(old)
            transaction.mkdir(mode=0o700); backup=transaction/"backup";backup.mkdir()
            atomic_json(transaction/"before.json",{"source":r["source"],"manifest_sha256":oldfp,"replaced":replaced,"added":added})
            # Copy all originals BEFORE applying any candidate. Keep changed-only backup.
            for p in replaced:
                saved=backup/p;saved.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(LIVE/p,saved)
                original=(LIVE/p).stat();os.chown(saved,original.st_uid,original.st_gid)
                if file_hash(saved)!=old[p]:fail("Backup hash mismatch")
            (transaction/"PENDING").touch()
            try:
                for p in changed:
                    dst=LIVE/p; original=dst.stat() if p in old else None
                    write_file(stage/p,dst,original)
                effective=dict(old);effective.update(new)  # never remove unrelated files
                if tree(LIVE)!=effective:fail("Installed manifest differs")
                health(effective)
                newfp=fingerprint(effective)
                atomic_json(RECEIPT,{"source":sha,"manifest_sha256":newfp})
            except BaseException:
                for p in replaced:
                    dst=LIVE/p;write_file(backup/p,dst,(backup/p).stat())
                for p in added:
                    path=LIVE/p
                    if path.is_file() and not path.is_symlink():path.unlink()
                if tree(LIVE)!=old:fail("Rollback manifest differs; local recovery needed")
                health(old)
                atomic_json(RECEIPT,r)
                (transaction/"PENDING").unlink()
                (transaction/"ROLLED_BACK").touch()
                raise
            (transaction/"PENDING").unlink()
            (transaction/"COMPLETE").touch()
            print("released" if changed else "source-synchronized",newfp)


def main():
    # Only a local root administrator initializes; sudoers grants gateway with zero args.
    if len(sys.argv)==3 and sys.argv[1]=="--initialize" and re.fullmatch(HEX64,sys.argv[2]):
        initialize(sys.argv[2]);return
    if len(sys.argv)!=1:fail("Unexpected arguments")
    line=sys.stdin.buffer.readline(256).decode("ascii").strip()
    if line=="status":status();return
    m=re.fullmatch(r"deploy ("+HEX40+r") ("+HEX64+r") ("+HEX64+r")",line)
    if not m:fail("Unsupported operation")
    deploy(*m.groups(),sys.stdin.buffer)


if __name__=="__main__":
    try:main()
    except Exception:
        print("site-release-not-confirmed; inspect local receipt and transaction",file=sys.stderr);sys.exit(1)
