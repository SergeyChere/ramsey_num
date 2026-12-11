#!/usr/bin/env bash
# Downloads Brendan McKay's Ramsey graph catalogues and checks them against known checksums.
# Source page: https://users.cecs.anu.edu.au/~bdm/data/ramsey.html
set -euo pipefail
cd "$(dirname "$0")"
BASE=https://users.cecs.anu.edu.au/~bdm/data
declare -A SUM=(
  [r55_42some.g6]=067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb
  [r45_24.g6]=83ca4028f206b2fa4315ef219b8c2c57c7835209673dd8183d8fb4353bd4fdd0
)
for f in "${!SUM[@]}"; do
  [ -f "$f" ] || curl -fsS -o "$f" "$BASE/$f"
  echo "${SUM[$f]}  $f" | sha256sum -c -
done
