#!/bin/sh
# SPDX-License-Identifier: MIT
# Build one package per SMK-37 model (Elite first) for the firmware repository in the current directory, copy each
# package out right after its build (models share build/ intermediates), write SHA256SUMS and check every package's
# identity and layout with fwsc_check.py. Run inside WSL2 / Linux at the repo root. Never talks to a device.
#
#   sh build_all_models.sh [--out DIR] [--models "elite pro mke"] [--release X.Y] [--model-arg]
#                          [--fm1-last] [--tests] [-- EXTRA BUILD ARGS]
#
#   --out DIR      where packages go (default dist/)
#   --models LIST  models to build, in order (default "elite pro mke")
#   --release X.Y  pass --release X.Y to the build (release identity _?XY)
#   --model-arg    also pass --model M as an argument (for build scripts that ignore the MODEL env var)
#   --fm1-last     build the FM-1 target last (BOARD=fm1), so host tests see FM-1 binaries
#   --tests        run the repo's test script at the end
#
# Supported layouts: build.sh repos (SLOOP/Felucca layer, Makkuro37/Vector37-style, Speak37) and fm1-base apps
# (base/tools/build.py + app/, like erik37). Others (e.g. BB-37's board/build.py): build by hand, then run
# fwsc_check.py on the packages.
set -u

OUT=dist
MODELS="elite pro mke"
REL=""
MODEL_ARG=0
FM1=0
TESTS=0
while [ $# -gt 0 ]; do
  case "$1" in
    --out) OUT=$2; shift 2 ;;
    --models) MODELS=$2; shift 2 ;;
    --release) REL=$2; shift 2 ;;
    --model-arg) MODEL_ARG=1; shift ;;
    --fm1-last) FM1=1; shift ;;
    --tests) TESTS=1; shift ;;
    --) shift; break ;;
    -h|--help) sed -n '2,22p' "$0"; exit 0 ;;
    *) echo "unknown option: $1 (use -- before extra build args)" >&2; exit 2 ;;
  esac
done

HERE=$(cd "$(dirname "$0")" && pwd)
CHECK="$HERE/fwsc_check.py"
PY=${PYTHON:-python3}
command -v "$PY" >/dev/null 2>&1 || PY=python3

expect_of() {
  case "$1" in
    pro) echo "SMK-37 Pro" ;;
    elite) echo "SMK-37 Elite" ;;
    mke) echo "MKE-P37" ;;
    *) echo "" ;;
  esac
}

if [ -f base/tools/build.py ] && [ -d app ]; then MODE=fm1base
elif [ -f build.sh ]; then MODE=buildsh
else echo "no build.sh and no fm1-base app here: run this at the firmware repo root" >&2; exit 2
fi
echo "layout: $MODE    models: $MODELS    out: $OUT"
mkdir -p "$OUT"
STAMP=$(mktemp)
FAILED=""
WORST=0

for m in $MODELS; do
  exp=$(expect_of "$m")
  [ -n "$exp" ] || { echo "unknown model $m (pro|elite|mke)"; exit 2; }
  echo
  echo "=== $m ($exp)"
  touch "$STAMP"; sleep 1
  if [ "$MODE" = fm1base ]; then
    if [ -n "$REL" ]; then BOARD=smk37 MODEL=$m "$PY" base/tools/build.py app --release "$REL" "$@"
    else BOARD=smk37 MODEL=$m "$PY" base/tools/build.py app "$@"; fi
    rc=$?
    SEARCH=app/build
  else
    ARGS=""
    [ -n "$REL" ] && ARGS="--release $REL"
    [ "$MODEL_ARG" = 1 ] && ARGS="$ARGS --model $m"
    # shellcheck disable=SC2086
    BOARD=smk37 MODEL=$m sh build.sh $ARGS "$@"
    rc=$?
    SEARCH=build
  fi
  if [ $rc -ne 0 ]; then echo "BUILD FAILED for $m (exit $rc)"; FAILED="$FAILED $m"; WORST=2; continue; fi
  PKG=$(find "$SEARCH" -name '*.fwsc' -newer "$STAMP" -type f 2>/dev/null | while read -r f; do
          printf '%s %s\n' "$(stat -c %Y "$f")" "$f"; done | sort -n | tail -1 | cut -d' ' -f2-)
  if [ -z "$PKG" ]; then echo "no new .fwsc found under $SEARCH/ after the $m build"; FAILED="$FAILED $m"; WORST=2; continue; fi
  cp "$PKG" "$OUT/"
  echo "package: $PKG -> $OUT/$(basename "$PKG")"
  "$PY" "$CHECK" --expect-model "$exp" "$OUT/$(basename "$PKG")"
  rc=$?
  [ $rc -gt $WORST ] && WORST=$rc
  [ $rc -eq 2 ] && FAILED="$FAILED $m(check)"
done

if [ "$FM1" = 1 ]; then
  echo
  echo "=== FM-1 (last)"
  if [ "$MODE" = fm1base ]; then BOARD=fm1 "$PY" base/tools/build.py app "$@"; else BOARD=fm1 sh build.sh "$@"; fi
  [ $? -eq 0 ] || { echo "FM-1 BUILD FAILED"; FAILED="$FAILED fm1"; WORST=2; }
fi

( cd "$OUT" && sha256sum -- *.fwsc 2>/dev/null > SHA256SUMS ) && echo && echo "wrote $OUT/SHA256SUMS" && cat "$OUT/SHA256SUMS"

if [ "$TESTS" = 1 ]; then
  echo
  echo "=== tests"
  if [ -f tests/run_tests.sh ]; then sh tests/run_tests.sh || { FAILED="$FAILED tests"; WORST=2; }
  elif [ -f app/tests/run_tests.sh ]; then sh app/tests/run_tests.sh || { FAILED="$FAILED tests"; WORST=2; }
  else echo "no tests/run_tests.sh found"; fi
fi
rm -f "$STAMP"

echo
if [ -z "$FAILED" ]; then echo "DONE: all builds and checks passed (worst check level $WORST)"; else echo "PROBLEMS:$FAILED"; fi
exit $WORST
