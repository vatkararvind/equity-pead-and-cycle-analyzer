#!/usr/bin/env python3
"""Find major price peaks and troughs with a zig-zag filter.

Input: a CSV with columns  period,low,high,close  (one row per month or week,
oldest first; header row optional). Output: JSON list of alternating swing
points with the % move from the previous swing.

Usage:
    python find_swings.py prices.csv --threshold 30
    python find_swings.py prices.csv --threshold 25 --out swings.json

A swing is only confirmed once price reverses by at least `threshold` percent
from the running extreme, so short-lived wiggles are ignored. The last point is
reported as "open" because it may still extend.
"""
import argparse
import csv
import json
import sys


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.reader(fh):
            if not r or not r[0].strip():
                continue
            try:
                rows.append((r[0].strip(), float(r[1]), float(r[2]), float(r[3])))
            except ValueError:
                continue  # header or junk line
    if len(rows) < 3:
        sys.exit("Need at least 3 price rows")
    return rows


def zigzag(rows, threshold):
    t = threshold / 100.0
    swings = []
    # Seed direction from the first meaningful move.
    ext_type, ext_i = None, 0
    hi_i = lo_i = 0
    for i, (_, lo, hi, _) in enumerate(rows):
        if hi > rows[hi_i][2]:
            hi_i = i
        if lo < rows[lo_i][1]:
            lo_i = i
        if rows[hi_i][2] >= rows[lo_i][1] * (1 + t) and lo_i < hi_i:
            swings.append(("trough", lo_i)); ext_type, ext_i = "peak", hi_i; break
        if rows[lo_i][1] <= rows[hi_i][2] * (1 - t) and hi_i < lo_i:
            swings.append(("peak", hi_i)); ext_type, ext_i = "trough", lo_i; break
    if ext_type is None:
        return []
    for i in range(ext_i + 1, len(rows)):
        _, lo, hi, _ = rows[i]
        if ext_type == "peak":
            if hi >= rows[ext_i][2]:
                ext_i = i
            elif lo <= rows[ext_i][2] * (1 - t):
                swings.append(("peak", ext_i)); ext_type, ext_i = "trough", i
        else:
            if lo <= rows[ext_i][1]:
                ext_i = i
            elif hi >= rows[ext_i][1] * (1 + t):
                swings.append(("trough", ext_i)); ext_type, ext_i = "peak", i
    swings.append((ext_type, ext_i, "open"))

    out, prev = [], None
    for s in swings:
        kind, i = s[0], s[1]
        price = rows[i][2] if kind == "peak" else rows[i][1]
        item = {"type": kind, "period": rows[i][0], "price": round(price, 2)}
        if prev is not None:
            item["move_pct"] = round((price / prev - 1) * 100, 1)
        if len(s) == 3:
            item["status"] = "open (not yet confirmed)"
        out.append(item)
        prev = price
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--threshold", type=float, default=30.0, help="reversal %% needed to confirm a swing (default 30)")
    ap.add_argument("--out")
    a = ap.parse_args()
    res = zigzag(load(a.csv), a.threshold)
    text = json.dumps(res, indent=2)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    print(text)


if __name__ == "__main__":
    main()
