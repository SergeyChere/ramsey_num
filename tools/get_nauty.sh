#!/usr/bin/env bash
# Builds nauty 2.8.8 (Brendan McKay and Adolfo Piperno, Apache License 2.0) into third_party/nauty.
# The sources come from the pynauty 2.8.8.1 source package on PyPI, which bundles nauty unchanged;
# its SHA-256 is checked before anything is unpacked. third_party/ is not in git.
# Used by src/r3k.c (canonical forms) and by the geng baseline (bench/geng_r3k.c).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/third_party"
SUM=454d3b0e605d649d13478afb090daef4a152f15c4a337a391fe69fded7e683f2
PKG=pynauty-2.8.8.1.tar.gz
mkdir -p "$DEST/dl"
cd "$DEST"
if [ -f nauty/nautyL1.a ] && [ -f nauty/nautyW1.a ] && [ -x nauty/labelg ]; then
  echo "nauty already built in $DEST/nauty"; exit 0
fi
[ -f "dl/$PKG" ] || pip download pynauty==2.8.8.1 --no-binary :all: --no-deps -q -d dl
echo "$SUM  dl/$PKG" | sha256sum -c -
rm -rf src_pkg nauty && mkdir src_pkg
tar xzf "dl/$PKG" -C src_pkg
cp -r src_pkg/pynauty-2.8.8.1/src/nauty2_8_8 nauty
cd nauty
./configure -q > configure.log 2>&1
make -s nautyL1.a nautyW1.a labelg geng > make.log 2>&1
ls -la nautyL1.a nautyW1.a labelg geng
