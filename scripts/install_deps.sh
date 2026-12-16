#!/usr/bin/env bash
# 广州湾复原项目：依赖安装脚本
# 用法：
#   Codex 云端环境的 Setup script 填：  bash scripts/install_deps.sh
#   GitHub Actions 中：                 bash scripts/install_deps.sh
# 可选环境变量：
#   BLENDER_SERIES   默认 4.2（LTS 系列）
#   BLENDER_URL      直接指定 Blender Linux x64 压缩包地址（自动解析失败时使用）
#   BLENDER_DIR      安装目录，默认 /opt/blender
#   SKIP_REFS=1      跳过参考图下载
set -euo pipefail

# T6 runs in the pinned Debian container. Do not fall through to the legacy LTS setup.
if [[ "${1:-}" == "--farm" ]]; then
  cd "$(dirname "$0")/.."
  source tools/toolchain.env
  export DEBIAN_FRONTEND=noninteractive
  mkdir -p cache/deb
  apt-get update -qq
  # apt verifies cached .deb files against the signed index before installation.
  apt-get -y --no-install-recommends -o "Dir::Cache::archives=$PWD/cache/deb" install \
      "blender=$DEB_VERSION" "blender-data=$DEB_VERSION" python3-yaml python3-jsonschema \
      python3-numpy python3-pil ffmpeg fonts-noto-cjk fontconfig curl ca-certificates
  exec bash scripts/install_cpu_trial.sh
fi

BLENDER_SERIES="${BLENDER_SERIES:-4.2}"
BLENDER_DIR="${BLENDER_DIR:-/opt/blender}"
REFS_DIR="${REFS_DIR:-/opt/gzw_refs}"
UA="gzw-reconstruction/0.1 (historical research; non-commercial)"

if [ "$(id -u)" -eq 0 ]; then SUDO=""; else SUDO="sudo"; fi

echo "==> [1/5] 系统包"
export DEBIAN_FRONTEND=noninteractive
$SUDO apt-get update -y
$SUDO apt-get install -y --no-install-recommends \
  ffmpeg fonts-noto-cjk xz-utils curl ca-certificates fontconfig \
  libgl1 libegl1 libglu1-mesa libxi6 libxxf86vm1 libxfixes3 libxrender1 \
  libxkbcommon0 libsm6 libice6 libx11-6 libxext6 libxcursor1 libxinerama1 libxrandr2
# Serif 字体包在部分发行版里叫 fonts-noto-cjk-extra，失败不致命
$SUDO apt-get install -y --no-install-recommends fonts-noto-cjk-extra || true

echo "==> [2/5] Blender ${BLENDER_SERIES} LTS"
if [ -x "${BLENDER_DIR}/blender" ]; then
  echo "已存在：$(${BLENDER_DIR}/blender -b --version 2>/dev/null | head -1)"
else
  if [ -z "${BLENDER_URL:-}" ]; then
    BASE="https://download.blender.org/release/Blender${BLENDER_SERIES}"
    FILE="$(curl -fsSL -A "$UA" "${BASE}/" \
      | grep -oE "blender-${BLENDER_SERIES//./\\.}\.[0-9]+-linux-x64\.tar\.xz" \
      | sort -V | uniq | tail -1 || true)"
    if [ -z "$FILE" ]; then
      echo "!! 无法解析 Blender 下载目录，请设置 BLENDER_URL 后重试" >&2
      exit 1
    fi
    BLENDER_URL="${BASE}/${FILE}"
  else
    FILE="$(basename "$BLENDER_URL")"
    BASE="$(dirname "$BLENDER_URL")"
  fi
  echo "下载 ${BLENDER_URL}"
  curl -fL --retry 3 -A "$UA" "$BLENDER_URL" -o /tmp/blender.tar.xz
  # 校验：官方目录中通常有同版本的 .sha256 清单；存在则校验，不存在则提示
  VER="${FILE#blender-}"; VER="${VER%-linux-x64.tar.xz}"
  if curl -fsSL -A "$UA" "${BASE}/blender-${VER}.sha256" -o /tmp/blender.sha256 2>/dev/null; then
    EXPECTED="$(grep "$FILE" /tmp/blender.sha256 | awk '{print $1}')"
    ACTUAL="$(sha256sum /tmp/blender.tar.xz | awk '{print $1}')"
    if [ -n "$EXPECTED" ] && [ "$EXPECTED" != "$ACTUAL" ]; then
      echo "!! Blender 压缩包 SHA256 不匹配" >&2; exit 1
    fi
    echo "SHA256 校验：${EXPECTED:+通过}${EXPECTED:-清单中无此文件，跳过}"
  else
    echo "提示：未找到 sha256 清单，跳过校验"
  fi
  $SUDO mkdir -p "$BLENDER_DIR"
  $SUDO tar -xJf /tmp/blender.tar.xz -C "$BLENDER_DIR" --strip-components=1
  rm -f /tmp/blender.tar.xz
fi
$SUDO ln -sf "${BLENDER_DIR}/blender" /usr/local/bin/blender
blender -b --version | head -1

echo "==> [3/5] Python 依赖（系统 Python 与 Blender 自带 Python）"
PY_PKGS="pyyaml jsonschema pillow numpy"
python3 -m pip install --quiet $PY_PKGS pytest 2>/dev/null \
  || python3 -m pip install --quiet --break-system-packages $PY_PKGS pytest
BL_PY="$(ls -d ${BLENDER_DIR}/*/python/bin/python3* 2>/dev/null | head -1)"
if [ -n "$BL_PY" ]; then
  $SUDO "$BL_PY" -m ensurepip --upgrade >/dev/null 2>&1 || true
  $SUDO "$BL_PY" -m pip install --quiet pyyaml jsonschema
fi

echo "==> [4/5] 公有领域参考图（仅供人工对照，失败不影响构建）"
if [ "${SKIP_REFS:-0}" != "1" ]; then
  $SUDO mkdir -p "$REFS_DIR"; $SUDO chmod 777 "$REFS_DIR"
  fetch() { curl -fsSL --retry 2 -A "$UA" "https://commons.wikimedia.org/wiki/Special:FilePath/$2" -o "${REFS_DIR}/$1" \
            && echo "  ✓ $1" || echo "  ✗ $1（跳过）"; }
  fetch S-P01_wharf.jpg            "Kwangchowan_Wharf_at_Ft_Bayard.jpg"
  fetch S-P02_government_house.jpg "Kwangchowan_Government_House.jpg"
  fetch S-P03_chinese_area.jpg     "Kwangchowan._Chinese_area.jpg"
  fetch S-P04_chamber.jpg          "Kwangchowan._Chamber_of_Commerce_building.jpg"
  fetch S-M05_map_1931.png         "Kwangchowan_drawing_1931.png"
fi

echo "==> [5/5] 自检"
ffmpeg -hide_banner -filters 2>/dev/null | grep -q " subtitles " && echo "ffmpeg libass: OK" || echo "!! ffmpeg 缺少 subtitles 滤镜（libass）"
fc-list :lang=zh family | grep -qi "Noto Sans CJK" && echo "Noto Sans CJK: OK" || echo "!! 缺少 Noto Sans CJK 字体"
blender -b --factory-startup --python-expr "import bpy,sys; print('Cycles devices OK'); sys.exit(0)" >/dev/null 2>&1 \
  && echo "Blender headless: OK" || { echo "!! Blender 无界面启动失败" >&2; exit 1; }
# 让 agent 阶段也能找到 blender
grep -q "/usr/local/bin" ~/.bashrc 2>/dev/null || echo 'export PATH=/usr/local/bin:$PATH' >> ~/.bashrc
echo "完成。"
