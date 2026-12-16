#!/usr/bin/env bash
# Cloud: use the verified preinstalled packages. Development and CPU previews only. See docs/BLENDER_REVIEW.md.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
mkdir -p "$XDG_CACHE_HOME" "$BLENDER_USER_RESOURCES"
if [[ ! -x "$DEV" ]]; then
    python3.12 -m venv cache/dev
fi
"$DEV" -m pip install --disable-pip-version-check --only-binary=:all: --require-hashes \
    -r tools/requirements-linux-py312.lock
archive="oidn-$OIDN_VERSION.x86_64.linux.tar.gz"
if [[ ! -f cache/$archive ]]; then
    tmp=$(mktemp cache/oidn.XXXXXXXX)
    trap 'rm -f "$tmp"' EXIT
    curl --proto '=https' --proto-redir '=https' -fsSL --retry 3 \
        "https://github.com/RenderKit/oidn/releases/download/v$OIDN_VERSION/$archive" -o "$tmp"
    echo "$OIDN_SHA256  $tmp" | sha256sum -c -
    mv "$tmp" "cache/$archive"
fi
echo "$OIDN_SHA256  cache/$archive" | sha256sum -c -
tar -xzf "cache/$archive" -C cache
bash scripts/doctor.sh
