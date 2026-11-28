#!/bin/sh
# SPDX-License-Identifier: MIT
# Set up, or only check, the build environment for M-Vave SMK-37 / FM-1 firmware (JieLi pi32v2 toolchain,
# AC79 SDK tool files, Python with Pillow+raqm) inside WSL2 or Linux x86-64. Idempotent: present parts are kept.
#
#   sh setup_wsl_toolchain.sh            # install what is missing (asks sudo for apt)
#   sh setup_wsl_toolchain.sh --check    # report only, change nothing
#   sh setup_wsl_toolchain.sh --no-apt   # skip apt (no sudo); install toolchain/SDK/venv only
#
# Overrides: JIELI_TOOLCHAIN (default ~/.jieli/toolchain), AC79_SDK (default ~/fw-AC79_AIoT_SDK),
#            FW_VENV (default ~/.venv-fw)
set -u

CHECK=0
APT=1
for a in "$@"; do
  case "$a" in
    --check) CHECK=1 ;;
    --no-apt) APT=0 ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done

TC=${JIELI_TOOLCHAIN:-$HOME/.jieli/toolchain}
TC_HOME=$(dirname "$TC")
SDK=${AC79_SDK:-$HOME/fw-AC79_AIoT_SDK}
VENV=${FW_VENV:-$HOME/.venv-fw}
SDK_TAG=AC79NN_SDK_V1.2.1_2023-12-13
SDK_URL="https://gitee.com/Jieli-Tech/fw-AC79_AIoT_SDK.git"      # the tag exists only on gitee (no GitHub mirror)
# Fallback when gitee is unreachable: BB-37 vendors the same three Apache-2.0 tool files (hashes checked below)
SDK_FALLBACK_REPO="https://github.com/TexasRADIO/smk37-elite-firmware.git"
SDK_FALLBACK_PATH="board/vendor/tools/sdk/cpu/wl82/tools"
TC_URL=https://pkgman.jieliapp.com/s/linux-toolchain

FAILS=0
ok()   { printf '  ok    %s\n' "$*"; }
warn() { printf '  WARN  %s\n' "$*"; }
bad()  { printf '  MISS  %s\n' "$*"; FAILS=$((FAILS + 1)); }
step() { printf '\n== %s\n' "$*"; }

step "platform"
OS=$(uname -s); ARCH=$(uname -m)
if [ "$OS" != Linux ]; then
  bad "not Linux ($OS). On Windows run this inside WSL2 (wsl --install -d Ubuntu-24.04), not Git Bash"
elif [ "$ARCH" != x86_64 ]; then
  warn "$ARCH host: the JieLi toolchain is x86-64; the skeletons' build.sh will use Docker (JIELI_DOCKER=1)"
else
  ok "Linux x86_64"
fi
if grep -qi microsoft /proc/version 2>/dev/null; then
  ok "running in WSL"
  case "$(pwd)" in /mnt/*) warn "working under /mnt (Windows drive): clone repos under ~ instead (speed, line endings)";; esac
fi

step "system packages"
NEED=""
for c in git curl xz python3 cc make; do command -v "$c" >/dev/null 2>&1 || NEED="$NEED $c"; done
python3 -c "import venv, ensurepip" >/dev/null 2>&1 || NEED="$NEED python3-venv"
if [ -z "$NEED" ]; then ok "git curl xz python3 cc make venv"; else
  if [ "$CHECK" = 1 ] || [ "$APT" = 0 ]; then bad "missing:$NEED (sudo apt install -y build-essential git curl xz-utils python3 python3-venv python3-pip libraqm0)"
  else
    sudo apt-get update && sudo apt-get install -y build-essential git curl xz-utils python3 python3-venv python3-pip libraqm0 \
      && ok "apt packages installed" || bad "apt install failed"
  fi
fi

step "JieLi toolchain ($TC)"
if [ -x "$TC/pi32v2/bin/clang" ]; then
  ok "$("$TC/pi32v2/bin/clang" --version 2>/dev/null | head -1)"
else
  if [ "$CHECK" = 1 ]; then bad "no $TC/pi32v2/bin/clang (sh tools/get_toolchain.sh, or run without --check)"
  else
    mkdir -p "$TC_HOME" && curl -fL --retry 3 "$TC_URL" | tar -xJ -C "$TC_HOME"
    D=$(ls -d "$TC_HOME"/jieli-linux-toolchains-* 2>/dev/null | tail -1)
    if [ -n "$D" ] && [ -x "$D/pi32v2/bin/clang" ]; then ln -sfn "$D" "$TC" && ok "installed $(basename "$D") -> $TC"
    else bad "toolchain download/unpack failed (check network / $TC_URL)"; fi
  fi
fi
[ -x "$TC/common/bin/objcopy" ] && ok "common/bin/objcopy" || { [ -d "$TC" ] && warn "no $TC/common/bin/objcopy"; }

step "AC79 SDK tool files ($SDK, tag $SDK_TAG)"
if [ ! -f "$SDK/cpu/wl82/tools/uboot.boot" ] && [ "$CHECK" = 0 ]; then
  for try in 1 2 3; do
    rm -rf "$SDK"
    if git clone --depth 1 --filter=blob:none --sparse --branch "$SDK_TAG" "$SDK_URL" "$SDK" >/dev/null 2>&1 &&
       git -C "$SDK" sparse-checkout set cpu/wl82/tools >/dev/null 2>&1; then break; fi
    warn "clone from gitee failed (try $try)"; sleep 3
  done
  if [ ! -f "$SDK/cpu/wl82/tools/uboot.boot" ]; then
    warn "gitee unreachable: taking the three tool files from BB-37's vendored copy (hash-checked below)"
    TMP=$(mktemp -d)
    if git clone --depth 1 --filter=blob:none --sparse "$SDK_FALLBACK_REPO" "$TMP/bb" >/dev/null 2>&1 &&
       git -C "$TMP/bb" sparse-checkout set "$SDK_FALLBACK_PATH" >/dev/null 2>&1; then
      rm -rf "$SDK" && mkdir -p "$SDK/cpu/wl82" && cp -R "$TMP/bb/$SDK_FALLBACK_PATH" "$SDK/cpu/wl82/tools"
    fi
    rm -rf "$TMP"
  fi
fi
if [ -f "$SDK/cpu/wl82/tools/uboot.boot" ]; then
  while read -r h f; do
    p="$SDK/cpu/wl82/tools/$f"
    if [ ! -f "$p" ]; then bad "missing $f"; continue; fi
    got=$(sha256sum "$p" | cut -d' ' -f1)
    [ "$got" = "$h" ] && ok "$f sha256 matches" || warn "$f sha256 $got differs from the pinned $h"
  done <<EOF
4e3b4c220dc96641cb5a723f41e68ce41d5261ae9434bb33fbd7f2c59976ded4 uboot.boot
276579954f076886a6a7694f65dc71c034a63a2c204b76749065c0ac7b010d1b cfg_tool.bin
41167491bffed4651750719c973d2758adeb9021a5670d02d6a53c85ed80ea7d cfg/eq_cfg_hw.bin
EOF
else
  bad "no $SDK/cpu/wl82/tools/uboot.boot"
fi

step "Python venv with Pillow + raqm ($VENV)"
raqm_ok() { "$VENV/bin/python" -c "from PIL import features,ImageFont; import sys; sys.exit(0 if features.check('raqm') else 1)" >/dev/null 2>&1; }
if [ -x "$VENV/bin/python" ] && raqm_ok; then ok "Pillow with raqm"
elif [ "$CHECK" = 1 ]; then bad "no venv with Pillow+raqm (python3 -m venv $VENV && $VENV/bin/pip install Pillow fonttools)"
else
  { [ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"; } && "$VENV/bin/pip" install -q --upgrade Pillow fonttools
  raqm_ok && ok "Pillow with raqm installed" || bad "Pillow installed but raqm missing (sudo apt install libraqm0, then reinstall Pillow)"
fi

step "optional tools"
command -v node >/dev/null 2>&1 && ok "node $(node --version) (web tests)" || warn "no node in WSL (only for web/installer tests)"
{ command -v emcc >/dev/null 2>&1 || [ -x "$HOME/emsdk/upstream/emscripten/emcc" ]; } && ok "emcc (simulators)" \
  || warn "no emsdk (only for web/sim and web/emu builds: git clone https://github.com/emscripten-core/emsdk ~/emsdk)"

step "environment for your shell (add to ~/.bashrc)"
echo "  export JIELI_TOOLCHAIN=$TC"
echo "  export AC79_SDK=$SDK"
echo "  export PYTHON=$VENV/bin/python   # or: . $VENV/bin/activate"

echo
if [ "$FAILS" = 0 ]; then echo "READY: the build environment is complete"; exit 0
else echo "NOT READY: $FAILS item(s) missing"; exit 1; fi
