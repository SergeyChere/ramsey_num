#!/usr/bin/env python3
"""Convert R/B matrix files to graph6 lines (edge = red). Usage: tools/to_g6.py FILE [FILE ...]"""
import sys
for f in sys.argv[1:]:
    rows = [l.strip() for l in open(f) if l.strip()]; n = len(rows)
    bits = [1 if rows[i][j] == 'R' else 0 for j in range(1, n) for i in range(j)]
    bits += [0] * (-len(bits) % 6)
    print(chr(n + 63) + ''.join(chr(63 + int(''.join(map(str, bits[k:k + 6])), 2)) for k in range(0, len(bits), 6)))
