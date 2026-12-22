#!/usr/bin/python3
"""One-time root-only initial receipt for the independently verified live baseline."""
import json
import os
import re
import sys
import bot_gateway as g

def main():
    if os.geteuid()!=0 or len(sys.argv)!=5:
        raise ValueError("root bootstrap requires source, tag, image ID, current main")
    source,tag,image,main_sha=sys.argv[1:]
    if not re.fullmatch(g.HEX40,source) or not re.fullmatch(g.OLD_TAG,tag) or not re.fullmatch(g.IMAGE_ID,image) or not re.fullmatch(g.HEX40,main_sha):
        raise ValueError("invalid baseline identity")
    if g.ACTIVE.exists() or g.ACTIVE.is_symlink():
        raise ValueError("initial receipt exists")
    if g.ROOT.is_symlink() or g.ROOT.stat().st_uid!=0 or g.ROOT.stat().st_mode&0o077:
        raise ValueError("invalid release root")
    actual_tag,actual_image=g.inspect()
    if (tag,image)!=(actual_tag,actual_image):
        raise ValueError("baseline changed")
    g.health()
    g.master_latest(main_sha)
    state={"source":source,"tag":tag,"image_id":image,
           "compose_sha256":g.sha_file(g.trusted_file(g.COMPOSE)),
           "override_sha256":g.sha_bytes(g.selector())}
    g.verify_state(state)
    g.atomic(g.ACTIVE,json.dumps(state,sort_keys=True).encode())
    print("initialized",source)

if __name__=="__main__":
    try: main()
    except Exception:
        print("baseline-not-initialized",file=sys.stderr)
        sys.exit(1)
