#!/usr/bin/env bash
# Compares the graphs made by bin/r3k with Brendan McKay's catalogues of Ramsey (3,K)-graphs, as sets of
# canonical forms (nauty's labelg), for n = 1..N: same graphs, no duplicates, nothing missing.
# Catalogues go to data/external/r3k/ (not in git); their SHA-256 is recorded in data/external/r3k.sha256
# on first download and checked afterwards.
# Usage: engine/check_mckay_r3k.sh K N
set -euo pipefail
cd "$(dirname "$0")/.."
K=${1:?K}
N=${2:?N}
BASE=https://users.cecs.anu.edu.au/~bdm/data
D=data/external/r3k
SUMS=data/external/r3k.sha256
T=tests/tmp
mkdir -p "$D" "$T"
touch "$SUMS"
for n in $(seq 1 "$N"); do
  f="r3${K}_$n.g6"
  if [ ! -f "$D/$f" ]; then
    if ! curl -fsS -o "$D/$f" "$BASE/$f" 2>/dev/null; then
      rm -f "$D/$f"
      curl -fsS -o "$D/$f.gz" "$BASE/$f.gz"
      gunzip -f "$D/$f.gz"
    fi
    # the server may answer a request for X.g6 with the gzipped X.g6.gz
    if [ "$(head -c2 "$D/$f" | od -An -tx1 | tr -d ' \n')" = "1f8b" ]; then
      mv "$D/$f" "$D/$f.gz"
      gunzip -f "$D/$f.gz"
    fi
  fi
  sum=$(sha256sum "$D/$f" | cut -d' ' -f1)
  rec=$(grep " $f\$" "$SUMS" | cut -d' ' -f1 || true)
  if [ -z "$rec" ]; then echo "$sum  $f" >> "$SUMS"; elif [ "$rec" != "$sum" ]; then
    echo "checksum mismatch for $f"; exit 1; fi
  bin/labelg -q "$D/$f" "$T/mckay.g6"
  sort "$T/mckay.g6" > "$T/mckay.txt"
  bin/r3k "$K" "$n" -q -o "$T/ours.g6" > /dev/null
  bin/labelg -q "$T/ours.g6" "$T/ours_c.g6"
  sort "$T/ours_c.g6" > "$T/ours.txt"
  if cmp -s "$T/mckay.txt" "$T/ours.txt"; then
    echo "R(3,$K,$n): same $(wc -l < "$T/ours.txt") graphs as McKay"
  else
    echo "R(3,$K,$n): DIFFERENT (ours $(wc -l < "$T/ours.txt"), McKay $(wc -l < "$T/mckay.txt"))"
    exit 1
  fi
done
