import csv
import math
import random
from pathlib import Path
from collections import defaultdict, Counter

# Configuration
INPUT_FILE = Path(r"C:\Downloads\KlaipedaViesasisTransportas.csv")
OUTPUT_FOLDER = Path.home() / "Documents" / "Python" / "klaipeda_analysis"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = OUTPUT_FOLDER / "coursework_trajectories.csv"

TARGET_ROUTES = {"9", "15", "17", "115"}
TRIPS_PER_ROUTE = 6
MIN_OBSERVATIONS = 50
MIN_MOVING = 20

rng = random.Random(42)
trip_stats = defaultdict(lambda: [0, 0])

def trip_key(row):
    return (
        row["marsrutas"],
        row["matavimo_data"],
        row["reiso_id"],
        row["masinos_numeris"]
    )

# First pass: identify suitable journeys
print("===== COURSEWORK DATASET SAMPLING =====")
print("Scanning original dataset...")
total_rows = 0

with INPUT_FILE.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        total_rows += 1
        key = trip_key(row)
        if key[0] not in TARGET_ROUTES:
            continue
        if not all(key):
            continue
        trip_stats[key][0] += 1
        try:
            speed = float(row["greitis_kmh"])
            if math.isfinite(speed) and speed > 0:
                trip_stats[key][1] += 1
        except (ValueError, TypeError):
            pass

print("Total records scanned:", total_rows)

# Select journeys
selected = set()
print("\n===== JOURNEY SELECTION =====")

for route in sorted(TARGET_ROUTES, key=int):
    candidates = [
        key for key, stats in trip_stats.items()
        if key[0] == route
        and stats[0] >= MIN_OBSERVATIONS
        and stats[1] >= MIN_MOVING
    ]
    candidates.sort()
    rng.shuffle(candidates)
    print(f"\nRoute {route}")
    print("Suitable journeys:", len(candidates))
    chosen = []
    date_counts = Counter()
    vehicle_counts = Counter()

    # Prefer different vehicles and dates
    while candidates and len(chosen) < TRIPS_PER_ROUTE:
        best = min(
            candidates,
            key=lambda key: (
                vehicle_counts[key[3]],
                date_counts[key[1]]
            )
        )
        chosen.append(best)
        candidates.remove(best)
        vehicle_counts[best[3]] += 1
        date_counts[best[1]] += 1

    selected.update(chosen)
    print("Selected journeys:", len(chosen))
    for key in chosen:
        print(key[1], key[3], f"Observations: {trip_stats[key][0]}")

if not selected:
    raise SystemExit("No suitable journeys found.")

# Second pass: extract selected journeys
print("\nExtracting selected journeys...")

columns = [
    "matavimo_data", "matavimo_laikas", "masinos_numeris",
    "marsrutas", "reiso_id", "platuma_wgs", "ilguma_wgs",
    "greitis_kmh", "azimutas", "nuokrypis_sekundemis"
]

route_counts = Counter()
extracted = 0

with INPUT_FILE.open("r", encoding="utf-8-sig", newline="") as source, OUTPUT_FILE.open("w", encoding="utf-8", newline="") as destination:
    reader = csv.DictReader(source)
    writer = csv.DictWriter(destination, fieldnames=columns)
    writer.writeheader()
    for row in reader:
        if trip_key(row) not in selected:
            continue
        writer.writerow({col: row.get(col, "") for col in columns})
        extracted += 1
        route_counts[row["marsrutas"]] += 1

print("\n===== EXTRACTION RESULTS =====")
print("Selected routes:", len(route_counts))
print("Selected journeys:", len(selected))
print("Unique vehicles:", len({k[3] for k in selected}))
print("Unique dates:", len({k[1] for k in selected}))
print("Total extracted observations:", extracted)
print("\nObservations per route:")
for route, count in sorted(route_counts.items(), key=lambda item: int(item[0])):
    print(f"Route {route}: {count}")
print("\nOutput file:", OUTPUT_FILE)
print("Original dataset was not modified.")
print("Extraction completed.")
