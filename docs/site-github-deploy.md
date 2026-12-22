# Direct GitHub Actions site deployment
No Pult and no Mac are required after initialization. The workflow compiles and tests the exact main revision, then passes its immutable archive to a separate production job. PRs have no deployment access. Pins of all four official Actions were checked via GitHub tag refs on 22 Dec 2026.

Production: Timeweb 37.252.23.189; verified host fingerprint `SHA256:1lFdkHBYL0D1/SAvNDjE5gnpV/oDoPHjGrwj9QYtek0`; static root `/opt/foxinburg/Dymova-english/prototype/dist` mounted in `foxinburg-web:/srv/site`. Never restart Caddy or any other container. Never run `rsync --delete` or replace the live directory, since Caddy uses a bind mount.

## One-time setup with the existing trusted administrator
Keep the current SSH account and configuration unchanged. Install root-owned files: `site_gateway.py` mode 0755 in `/usr/local/libexec/fox-site-github/`, and `site-actions-entry` mode 0755 to `/usr/local/sbin/fox-site-actions-entry`. Root-owned state directory `/opt/foxinburg/site-github-releases` mode 0700.

Create a new `fox-site-actions` unprivileged user (no sudo group, no Docker group, locked password, shell /bin/sh), with root-owned home `/var/lib/fox-site-actions` mode 0755 and `.ssh` root-owned 0755. Register only the dedicated new public key as root-owned 0644 authorized_keys:
```
restrict,command="/usr/local/sbin/fox-site-actions-entry" ssh-ed25519 ...
```
Grant exactly this command, with an empty argument list; validate with visudo before install:
```
fox-site-actions ALL=(root) NOPASSWD: /usr/local/libexec/fox-site-github/site_gateway.py ""
```
Do not share/copy the existing administrator private key. Store the new private key in GitHub environment secret `SITE_DEPLOY_SSH_KEY` and remove its temporary local copy after the upload. Set environment variable `SITE_DEPLOY_HOST_KEY` to the trusted host key in type + base64 form. GitHub environment `fox-site-production` must be restricted to branch `main`.

Calculate the exact live fingerprint from the audited SHA-256 manifest or directly on the VPS with the installed root-owned module (the second command verifies the manifest against the live files before initializing):
```sh
/usr/bin/python3 -B -c 'import sys;sys.path.insert(0,"/usr/local/libexec/fox-site-github");import site_gateway as g;print(g.fingerprint(g.tree(g.LIVE)))'
/usr/local/libexec/fox-site-github/site_gateway.py --initialize <expected-64-char-manifest-sha256>
```
The existing 1751-file audited live baseline at 22 Dec 2026 22:31 MSK fingerprint was `946b86e19985df37fce43c653fec37cc96b2829b1470515034999fc96faf1747`. If it differs, inspect actual drift, never guess or accept a new baseline blindly. Initialization does not write live files. It records source `baseline` because existing production was not a reproducible GitHub release from the old main.

Test the dedicated key: `status` must return `baseline <manifest>`, and `id` must reject. Keep repo variable `SITE_AUTODEPLOY_ENABLED` absent. Once the source reconciliation PR and this workflow have independently passed CI and merged into main, run workflow_dispatch with publish=false. Verify both jobs. Then run publish=true manually; require status receipt exact tested GitHub SHA and successful public health. Only then set repo variable `SITE_AUTODEPLOY_ENABLED=1`. Future main pushes deploy automatically after passing tests. Workflow refuses stale heads, non-ancestor revisions, or live drift.

## Transaction and safety
Release gate requires the exact active live manifest and a checked artifact SHA-256; restores all existing sitemap URLs (currently 619) or blocks. The artifact must contain current analytics loader and domain verification file byte-identical. Intentional changes to protected files require a separate administrator-approved release contract. There is no shell, Docker access, broad sudo, arbitrary path, or deletion command. Tar parser rejects links, duplicate/traversal paths, devices, secrets, retired public teacher names and files, and runtime metadata. CI excludes only known local artifacts from its *staged build*; never deletes existing files on the server. Release uses per-file atomic replacement, saves every changed original before publication, preserves original owner/mode, does not change unrelated files, and rolls back on failed content/digest verification. Caddy public health tests compare exact HTTPS bytes for main, sitemap, protected files and representative deep routes. Live site remains mounted throughout. Added files are removed only as part of rollback of that exact failed transaction.

Backups and receipts reside outside the document root. An interrupted transaction leaves `PENDING` and blocks all further releases; operator must verify the backup and recover locally before clearing it. Existing backups are not blindly deleted; after confirming later releases, an administrator can prune only gateway-owned `transaction-*` backups after retaining at least the latest successful rollback point. Low disk space blocks deployment.

Current limitations: any requested route/address deletion, analytics/verification modification, or changes to Caddy require separate review; this pipeline permits static content releases only. Server-side app/bot deployment is a different pipeline.
