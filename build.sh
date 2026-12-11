#!/usr/bin/env bash
# Compiles every C program in src/ and explore/ into bin/.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p bin
for f in src/*.c explore/*.c bench/*.c; do gcc -O2 -o "bin/$(basename "${f%.c}")" "$f"; done
echo "built: $(ls bin | wc -l) programs"
