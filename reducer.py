#!/usr/bin/env python3
import sys

count = 0
distance_sum = 0.0
fare_sum = 0.0
total_sum = 0.0

for line in sys.stdin:
    try:
        key, value = line.rstrip("\n").split("\t", 1)
        if key != "summary":
            continue

        n, distance, fare, total = value.split(",")
        count += int(n)
        distance_sum += float(distance)
        fare_sum += float(fare)
        total_sum += float(total)

    except (ValueError, IndexError):
        continue

if count:
    print(f"Valid trips\t{count}")
    print(f"Average distance (miles)\t{distance_sum / count:.2f}")
    print(f"Average fare ($)\t{fare_sum / count:.2f}")
    print(f"Average total charge ($)\t{total_sum / count:.2f}")
