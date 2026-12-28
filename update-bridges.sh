#!/usr/bin/env bash
# Optional combined HTPC update. Invoke in an attached tmux session as htpc.
set -Eeuo pipefail
umask 077
MAX="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
VK="$HOME/televk/source"
PROXY="${TELEMAX_PIP_PROXY:-socks5h://127.0.0.1:11080}"
fail() { echo "Update stopped: $*" >&2; exit 1; }
[[ $EUID -ne 0 ]] || fail 'Use the checkout owner, not root.'
[[ -d $VK/.git ]] || fail "No TeleVK checkout in $VK"
[[ $PROXY =~ ^socks5h://127\.0\.0\.1:[1-9][0-9]{0,4}$ ]] || fail 'Invalid WAN3 proxy.'
for path in "$MAX" "$VK"; do
  [[ $(git -C "$path" branch --show-current) == main ]] || fail "Expected main in $path"
  git -C "$path" diff --quiet && git -C "$path" diff --cached --quiet || fail "Local edits in $path"
done
cd "$MAX"
[[ $(python3 telemax.py --version) == 'Telemax 3.5.12' ]] || fail 'Expected Telemax 3.5.12'
export TELEMAX_SOURCE_DIR="$MAX"
bash deploy.sh --dry-run
git -C "$VK" pull --ff-only origin main
REV=$(git -C "$VK" rev-parse HEAD)
[[ $REV == "$(git -C "$VK" rev-parse refs/remotes/origin/main)" ]] || fail 'TeleVK differs from origin/main.'
grep -Fxq '__version__ = "0.1.7"' "$VK/televk/__init__.py" || fail 'Expected TeleVK 0.1.7. Check approval.'
grep -Eq '^__version__ = "0\.1\.[67]"$' /opt/televk/televk/__init__.py || fail 'Expected installed TeleVK 0.1.6 or 0.1.7.'
systemctl is-active --quiet telemax.service || fail 'Telemax is not active.'
systemctl is-active --quiet televk.service || fail 'TeleVK is not active.'
# Telemax checks its own push CI in deploy.sh. Verify TeleVK before either restart.
env -i PATH=/usr/bin:/bin HOME="$HOME" curl -q -fsSL --proxy "$PROXY" --noproxy '' \
  --proto '=https' --proto-redir '=https' --cacert /etc/ssl/certs/ca-certificates.crt \
  --connect-timeout 15 --max-time 45 -H 'Accept: application/vnd.github+json' \
  "https://api.github.com/repos/Ramazzzzan/televk/actions/runs?head_sha=$REV&per_page=30" |
python3 -c '
import json, sys
runs = [r for r in json.load(sys.stdin)["workflow_runs"]
        if r["head_sha"] == sys.argv[1] and r["event"] == "push" and r["path"] == ".github/workflows/tests.yml"]
if not runs or runs[0]["status"] != "completed" or runs[0]["conclusion"] != "success":
    sys.exit("TeleVK CI not green for this commit. Check GitHub Actions.")
' "$REV"
sudo -v
bash deploy.sh
cd "$VK"
[[ $REV == "$(git rev-parse HEAD)" ]] && git diff --quiet && git diff --cached --quiet || fail 'TeleVK changed during deployment.'
sudo bash tools/upgrade-0.1.7.sh
for service in telemax televk; do
  printf '%s: ' "$service"
  systemctl is-active "$service.service"
done
echo 'Both upgrades complete. Check /status in each Telegram group.'
