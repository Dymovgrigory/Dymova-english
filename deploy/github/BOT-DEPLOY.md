# Direct GitHub Actions bot release (no Pult, no Mac once configured)

Production verified 22 Dec 2026:
- Dymovgrigory/Dymova-english main b5c8f7bf (full SHA resolve in Git); all **106 tracked bot/app files** match the running application exactly. Source has no additional files or missing/mismatched files; no secrets/data copied.
- Host 37.252.23.189, amd64, root-trusted SSH host fingerprint SHA256:1lFdkHBYL0D1/SAvNDjE5gnpV/oDoPHjGrwj9QYtek0.
- Existing running image `runtime-bot:teachers-pr240-20261222`, ID `sha256:9292a413ffbefa4bd395b2a5cc81a6e45ed471ec9e328eb97a094db892ced571`.
- Container foxinburg-bot, Compose project runtime/service bot, config files /opt/foxinburg/runtime/compose.yml + /opt/foxinburg/runtime/pult-bot.override.yml. Existing override is exactly an image name selector, **not** a Pult call. Retaining that file path preserves Compose labels/mounts. No Pult service participates.
- /opt/foxinburg/data -> /app/data (RW), /opt/foxinburg/certs/bundle/ca-bundle.pem -> /etc/foxinburg/ca-bundle.pem (RO). SQLite /app/data/bot.db is 12MB. Health and public schedule returned successful responses; schedule data/groups were arrays and groups nonempty, Telegram healthy with recent poll, MAX configured, database healthy.

## Provisioning (root approval / existing trusted SSH only)

1. In GitHub create environment **bot-production** and restrict deployments to **main** (custom branch policy). Do not enable BOT_AUTODEPLOY_ENABLED yet. If main accepts arbitrary writes, review owner/write access; deploy permission inherently permits running committed bot application code, including access to its existing integration credentials. Restrict write access, require code review/branch protection where available; never grant secrets to pull_request or other branches.
2. Generate dedicated Ed25519 key locally with temporary private directory mode 0700; never reuse administrator key. Upload only public key and these three scripts to a fresh temporary directory on verified VPS:
   - bot_gateway.py
   - bootstrap_bot_gateway.py
   - bot-actions-entry
   - newly generated bot_deploy.pub
3. Root-only install. Run each line on the verified VPS. Stop if a path/user already exists; investigate instead of replacing unrelated configuration.

```sh
set -e
# Set this to the new root-owned staging directory, not a shared writable directory.
stage=/root/bot-release-install
test ! -e /usr/local/libexec/fox-bot-github
test ! -e /usr/local/sbin/bot-actions-entry
test ! -e /etc/sudoers.d/bot-github-actions
test ! -e /opt/foxinburg/bot-github-releases
! getent passwd bot-actions >/dev/null
install -d -o root -g root -m 0755 /usr/local/libexec/fox-bot-github
install -m 0755 "$stage/bot_gateway.py" "$stage/bootstrap_bot_gateway.py" /usr/local/libexec/fox-bot-github/
install -m 0755 "$stage/bot-actions-entry" /usr/local/sbin/bot-actions-entry
install -d -o root -g root -m 0700 /opt/foxinburg/bot-github-releases
# Confirm latest main via GitHub before using the separately verified initial source.
# Replace both variables with actual full 40-hex SHAs from GitHub.
base_sha=REPLACE_FULL_B5C8F7BF
current_main=REPLACE_FULL_MAIN
python3 -B /usr/local/libexec/fox-bot-github/bootstrap_bot_gateway.py "$base_sha" runtime-bot:teachers-pr240-20261222 sha256:9292a413ffbefa4bd395b2a5cc81a6e45ed471ec9e328eb97a094db892ced571 "$current_main"
useradd -M -d /var/lib/bot-actions -s /bin/sh bot-actions
usermod -L bot-actions
install -d -o root -g root -m 0755 /var/lib/bot-actions/.ssh
ssh-keygen -lf "$stage/bot_deploy.pub"
printf 'restrict,command="/usr/local/sbin/bot-actions-entry" %s\n' "$(cat "$stage/bot_deploy.pub")" > "$stage/authorized_keys"
install -o root -g root -m 0644 "$stage/authorized_keys" /var/lib/bot-actions/.ssh/authorized_keys
printf '%s\n' 'bot-actions ALL=(root) NOPASSWD: /usr/local/libexec/fox-bot-github/bot_gateway.py ""' > "$stage/sudoers"
visudo -cf "$stage/sudoers"
install -o root -g root -m 0440 "$stage/sudoers" /etc/sudoers.d/bot-github-actions
visudo -c
id bot-actions
```

No Docker group; no password authentication; no interactive shell via this key. No changes to existing SSH daemon, root keys, Compose files, DB or running image occur during installation.

4. With a locally built known_hosts file containing the already trusted Ed25519 host public key (not an unchecked scan), test:
```sh
ssh -i /path/to/new_bot_private_key -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=/path/to/known_hosts -n bot-actions@37.252.23.189 status
# Returns the full baseline SHA. The following MUST reject:
ssh -i /path/to/new_bot_private_key -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=/path/to/known_hosts -n bot-actions@37.252.23.189 id
```
5. Store private key only as **environment secret** BOT_DEPLOY_SSH_KEY; environment variables BOT_DEPLOY_SSH_HOST and BOT_DEPLOY_HOST_KEY (the latter is key type + public key base64, from verified known_hosts). Remove private temporary key after success. GitHub workflow `bot-direct-deploy.yml` must be merged only after verification and code review. Trigger `workflow_dispatch deploy=false` first; verified CI and server health, no publication. Then set repo variable BOT_AUTODEPLOY_ENABLED=1 and dispatch `deploy=true` or merge a reviewed bot code change.
6. Verify exact active commit via `status`, container running, public /health, /api/platform/schedule?days=1, CI run. No real client test messages are sent.

## Release guarantees and limitations

GitHub tests the exact commit, builds one amd64 Docker image tagged with full SHA, serializes it and hashes the gzip artifact. A distinct secret-bearing main-only job downloads the same workflow run artifact and checks GitHub main/ancestor. The server independently confirms current public GitHub main immediately before switching; if GitHub API unavailable, it fails closed. SHA-256, bounded compressed (512MiB) and expanded (2GiB) sizes, archive members, image manifest, architecture, revision OCI label and immutable loaded image ID all checked. No arbitrary root command or user-supplied Compose input; only fixed image name/revision protocol. Existing Compose and mount fingerprints and live receipt must match; only the image selector is changed and only the bot service is recreated (`--no-build --pull never --no-deps`). No DB/process.env changes by the gateway. Gateway saves private root-only SQLite online backup and checks integrity; previous receipt/image selector retained. Failed health rolls back old image and selector but **never restores database automatically**, so any newly received real customer activity remains intact. Database schema changes require migration/compatibility review; incompatible migration recovery is operator-only. Release locks within this gateway; do not run manual/Pult releases concurrently. Failed/crashed state fails closed and root operator uses previous-override.yml, previous-receipt.json and previous image (no DB restore without explicit data-recovery approval). Existing current mount root not changed. Old images retained for rollback; monitor free disk and prune stale release images manually, never the active or previous rollback image. Retains recent 4 SQLite backups locally under root-owned 0700 directory; existing backup system unchanged. No claim of DB encryption unless host storage separately provides it.

## Local verification

```sh
python3 -B -m unittest discover -s deploy/github -p test_bot_gateway.py -v
sh -n deploy/github/bot-actions-entry
```

Nine isolated tests cover bounded data/manifest cases, classic Docker config IDs and containerd OCI index IDs, invalid/tampered OCI graphs and runtime rootfs mismatches, successful release and rollback, and stale baseline. Real CI artifact run 51156583461 was also replayed offline: config/manifest/index blob digests and all nine layer identities match the existing loaded candidate. The host's containerd image store reports the OCI index digest as Docker image ID, not the config digest; both identities are accepted only when cryptographically connected to the same validated OCI platform/config/layer chain. Actual GitHub runner / Docker artifact and receiver on VPS still require the explicit read-only preflight and first verified deployment.
