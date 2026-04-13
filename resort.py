#!/usr/bin/env python3
"""
Re-sorts songs_sorted_by_bpm.csv by BPM after manual edits.

Usage:
    python resort.py
"""

import csv

FILE = "songs_sorted_by_bpm.csv"

with open(FILE, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
    fieldnames = f.fieldnames if hasattr(f, 'fieldnames') else list(rows[0].keys())

# Re-read fieldnames properly
with open(FILE, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    fieldnames = reader.fieldnames

def sort_key(row):
    bpm = row.get("BPM", "").strip()
    try:
        return (0, float(bpm))
    except ValueError:
        return (1, 0)  # empty/invalid BPM goes to bottom

rows.sort(key=sort_key)

with open(FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Re-sorted {len(rows)} rows by BPM → {FILE}")