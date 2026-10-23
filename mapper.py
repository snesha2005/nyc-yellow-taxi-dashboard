#!/usr/bin/env python3
import sys
import csv

reader = csv.reader(sys.stdin)

for row in reader:
    try:
        if not row or row[0].strip().lower() == "vendorid":
            continue

        trip_distance = float(row[4])
        fare_amount = float(row[10])
        total_amount = float(row[16])

        if trip_distance <= 0 or total_amount <= 0:
            continue

        print(f"summary\t1,{trip_distance},{fare_amount},{total_amount}")

    except (ValueError, IndexError):
        continue
