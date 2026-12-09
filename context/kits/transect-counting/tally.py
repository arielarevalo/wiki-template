#!/usr/bin/env python3
"""Add the visits of a file of counts, by plant.

  python3 tally.py COUNTS.csv

The file has the columns date, plant, origin, native_bee_visits.
"""
import csv
import sys
from collections import Counter

totals = Counter()
with open(sys.argv[1], newline="") as handle:
    for row in csv.DictReader(handle):
        totals[row["plant"]] += int(row["native_bee_visits"])
for plant, visits in totals.most_common():
    print(f"{plant}\t{visits}")
