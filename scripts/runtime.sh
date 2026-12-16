# Source from bash to use this checkout's CPU tools.
GZW_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
source "$GZW_ROOT/tools/toolchain.env"
export BLENDER_VERSION
export XDG_CACHE_HOME="$GZW_ROOT/cache/xdg"
export BLENDER_USER_RESOURCES="$GZW_ROOT/cache/blender-user"
export OIDN="$GZW_ROOT/cache/oidn-$OIDN_VERSION.x86_64.linux/bin/oidnDenoise"
export DEV="$GZW_ROOT/cache/dev/bin/python"
export PATH="$GZW_ROOT/cache/dev/bin:$PATH"
