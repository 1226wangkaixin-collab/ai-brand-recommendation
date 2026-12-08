"""Recompute descriptive results using the public outcome tables (Python 3.10+)."""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT / "data" / name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))

def main():
    statuses = {row["status"]: int(row["count"]) for row in read("response_status.csv")}
    pairs = read("paired_outcomes.csv")
    totals = defaultdict(lambda: [0, 0])
    for row in read("brand_by_intent.csv"):
        n, d = int(row["recommended"]), int(row["supplied"])
        totals[row["brand"]][0] += n
        totals[row["brand"]][1] += d
        print(f'{row["brand"]:<16} {row["intent"]:<10} {n:>3}/{d:<3} {n/d:.1%}')
    assert all(denominator == statuses["valid"] for _, denominator in totals.values())
    print(f"Response status: {statuses}")
    for brand, (n, d) in totals.items():
        print(f"{brand}: {n}/{d} ({n/d:.1%})")
    changes = [int(row["aligned"]) - int(row["generic"]) for row in pairs]
    for arm in ("generic", "aligned"):
        n = sum(int(row[arm]) for row in pairs)
        print(f"{arm}: {n}/{len(pairs)} ({n/len(pairs):.1%})")
    print(f"Improved: {changes.count(1)} | Unchanged: {changes.count(0)} | Worsened: {changes.count(-1)}")

if __name__ == "__main__":
    main()
