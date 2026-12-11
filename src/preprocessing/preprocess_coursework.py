import csv
import math
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter
from statistics import median

# Configuration
DATA_FOLDER = Path.home() / "Documents" / "Python" / "klaipeda_analysis"
INPUT_FILE = DATA_FOLDER / "coursework_trajectories.csv"
OUTPUT_FILE = DATA_FOLDER / "coursework_preprocessed.csv"

MAX_TIME_GAP = 120
MAX_GPS_SPEED = 120
MAX_SPEED_DIFFERENCE = 30

trajectories = defaultdict(list)
stats = Counter()

# Calculate GPS distance in metres
def haversine(lat1, lon1, lat2, lon2):
    radius = 6371000
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    return 2 * radius * math.asin(min(1, math.sqrt(a)))

# Read extracted observations
print("===== COURSEWORK GPS PREPROCESSING =====")

with INPUT_FILE.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        stats["input_rows"] += 1
        try:
            timestamp = datetime.fromisoformat(
                row["matavimo_data"] + "T" + row["matavimo_laikas"]
            )
            lat = float(row["platuma_wgs"])
            lon = float(row["ilguma_wgs"])
            speed = float(row["greitis_kmh"])
            key = (
                row["marsrutas"], row["matavimo_data"],
                row["reiso_id"], row["masinos_numeris"]
            )
            if (
                not all(key)
                or not (-90 <= lat <= 90)
                or not (-180 <= lon <= 180)
                or not math.isfinite(speed)
                or speed < 0
            ):
                stats["invalid_rows"] += 1
                continue
            trajectories[key].append({
                "timestamp": timestamp,
                "lat": lat, "lon": lon, "speed": speed
            })
        except (ValueError, KeyError, TypeError):
            stats["invalid_rows"] += 1

# Calculate movement features
results = []

for key, records in sorted(trajectories.items()):
    records.sort(key=lambda r: r["timestamp"])
    route, date, trip_id, vehicle = key

    # Remove repeated timestamps
    unique_records = []
    for record in records:
        if unique_records and record["timestamp"] == unique_records[-1]["timestamp"]:
            stats["duplicate_timestamps"] += 1
            continue
        unique_records.append(record)
    records = unique_records

    # Exclude entirely stationary groups
    if not any(r["speed"] > 0 for r in records):
        stats["stationary_groups"] += 1
        continue

    for previous, current in zip(records, records[1:]):
        seconds = (current["timestamp"] - previous["timestamp"]).total_seconds()
        if seconds <= 0:
            stats["invalid_intervals"] += 1
            continue
        if seconds > MAX_TIME_GAP:
            stats["long_gaps"] += 1
            continue
        distance = haversine(
            previous["lat"], previous["lon"],
            current["lat"], current["lon"]
        )
        gps_speed = distance / seconds * 3.6
        speed_difference = abs(gps_speed - current["speed"])
        acceleration = (current["speed"] - previous["speed"]) / 3.6 / seconds

        suspicious_speed = gps_speed > MAX_GPS_SPEED
        large_difference = speed_difference > MAX_SPEED_DIFFERENCE
        stats["high_gps_speed"] += suspicious_speed
        stats["large_speed_difference"] += large_difference

        results.append({
            "date": date, "route": route, "trip_id": trip_id, "vehicle": vehicle,
            "timestamp": current["timestamp"].isoformat(),
            "latitude": current["lat"],
            "longitude": current["lon"],
            "time_gap_seconds": seconds,
            "distance_metres": round(distance, 2),
            "gps_speed_kmh": round(gps_speed, 2),
            "reported_speed_kmh": current["speed"],
            "speed_difference_kmh": round(speed_difference, 2),
            "acceleration_ms2": round(acceleration, 4),
            "suspicious_gps_speed": suspicious_speed,
            "large_speed_difference": large_difference
        })

# Save processed dataset
if not results:
    raise SystemExit("No valid movement segments found.")

with OUTPUT_FILE.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=list(results[0].keys()))
    writer.writeheader()
    writer.writerows(results)

print("\n===== PREPROCESSING RESULTS =====")
print("Input observations:", stats["input_rows"])
print("Trajectory groups:", len(trajectories))
print("Invalid observations:", stats["invalid_rows"])
print("Duplicate timestamps:", stats["duplicate_timestamps"])
print("Stationary groups excluded:", stats["stationary_groups"])
print("Invalid time intervals:", stats["invalid_intervals"])
print("Long gaps excluded:", stats["long_gaps"])
print("Processed segments:", len(results))
print("GPS speeds above 120 km/h:", stats["high_gps_speed"])
print("Speed differences above 30 km/h:", stats["large_speed_difference"])
print("Median GPS-derived speed:", round(median(r["gps_speed_kmh"] for r in results), 2), "km/h")
print("\n===== SEGMENTS PER ROUTE =====")
route_counts = Counter(r["route"] for r in results)
for route, count in sorted(route_counts.items(), key=lambda x: int(x[0])):
    print(f"Route {route}: {count}")
print("\nOutput file:", OUTPUT_FILE)
print("Original dataset was not modified.")
print("Preprocessing completed.")
