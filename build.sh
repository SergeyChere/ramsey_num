#!/usr/bin/env bash
# Compiles every C program in src/ and explore/ into bin/.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p bin
for f in src/*.c explore/*.c bench/*.c; do gcc -O2 -o "bin/$(basename "${f%.c}")" "$f"; done
# engine/ needs nauty (third_party/nauty, built by tools/get_nauty.sh)
NAUTY=third_party/nauty
[ -f "$NAUTY/nautyL1.a" ] || tools/get_nauty.sh
gcc -O3 -march=native -I"$NAUTY" -o bin/r3k engine/r3k.c "$NAUTY/nautyL1.a"
(cd "$NAUTY" && gcc -o ../../bin/geng_r3k -I. -O4 -mpopcnt -march=native -DMAXN=WORDSIZE -DWORDSIZE=32 \
   -DPREPRUNE=r3k_preprune geng.c ../../engine/geng_r3k_prune.c gtoolsW.o nautyW1.o nautilW1.o \
   naugraphW1.o schreier.o naurng.o)
cp "$NAUTY/labelg" bin/labelg
echo "built: $(ls bin | wc -l) programs"
