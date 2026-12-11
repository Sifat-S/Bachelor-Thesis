from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import precision_recall_fscore_support

DATA_FOLDER = Path.home() / "Documents" / "Python" / "klaipeda_analysis"
INPUT_FILE = DATA_FOLDER / "coursework_preprocessed.csv"
FEATURES = [
    "gps_speed_kmh",
    "reported_speed_kmh",
    "speed_difference_kmh",
    "distance_metres",
    "time_gap_seconds"
]
KEYS = ["route", "date", "trip_id", "vehicle"]
df = pd.read_csv(INPUT_FILE)

# 1. Split complete journeys
journeys = df[KEYS].drop_duplicates().sort_values(KEYS).copy()
journeys["split"] = ""

for route, group in journeys.groupby("route"):
    indices = group.index.tolist()
    if len(indices) != 6:
        raise ValueError(f"Expected 6 journeys for route {route}")
    journeys.loc[indices[:3], "split"] = "train"
    journeys.loc[indices[3:4], "split"] = "validation"
    journeys.loc[indices[4:], "split"] = "test"

df = df.merge(journeys, on=KEYS, how="left")
train = df[df["split"] == "train"].reset_index(drop=True)
validation = df[df["split"] == "validation"].reset_index(drop=True)
test = df[df["split"] == "test"].reset_index(drop=True)

print("===== COURSEWORK MODEL COMPARISON =====")
print("Training segments:", len(train))
print("Validation segments:", len(validation))
print("Testing segments:", len(test))

scaler = StandardScaler()
X_train = scaler.fit_transform(train[FEATURES])
X_test = scaler.transform(test[FEATURES])

# 2. Controlled anomalies
def inject_anomalies(data, seed):
    modified = data.copy()
    rng = np.random.default_rng(seed)
    labels = np.zeros(len(modified), dtype=int)
    count = max(2, round(len(modified) * 0.05))

    # Artificial speed discrepancies
    eligible = modified.index[
        modified["speed_difference_kmh"] <= 15
    ].to_numpy()
    speed_ids = rng.choice(eligible, size=count // 2, replace=False)

    for i in speed_ids:
        gps = modified.at[i, "gps_speed_kmh"]
        difference = rng.uniform(35, 50)
        new_speed = gps + difference
        if new_speed > 120:
            new_speed = gps - difference
        modified.at[i, "reported_speed_kmh"] = new_speed
        modified.at[i, "speed_difference_kmh"] = abs(gps - new_speed)
        labels[i] = 1

    # Artificial recording-interval irregularities
    eligible = modified.index[
        (modified["time_gap_seconds"] <= 30) & (labels == 0)
    ].to_numpy()
    gap_ids = rng.choice(
        eligible, size=count - len(speed_ids), replace=False
    )
    for i in gap_ids:
        gap = int(rng.integers(60, 101))
        distance = modified.at[i, "distance_metres"]
        gps_speed = distance / gap * 3.6
        modified.at[i, "time_gap_seconds"] = gap
        modified.at[i, "gps_speed_kmh"] = gps_speed
        modified.at[i, "speed_difference_kmh"] = abs(
            gps_speed - modified.at[i, "reported_speed_kmh"]
        )
        labels[i] = 1

    return modified, labels

validation_modified, y_validation = inject_anomalies(validation, seed=42)
test_modified, y_test = inject_anomalies(test, seed=43)
X_validation = scaler.transform(validation_modified[FEATURES])
X_test_modified = scaler.transform(test_modified[FEATURES])

# 3. Model implementation
def fit_isolation_forest(contamination):
    model = IsolationForest(
        n_estimators=200, contamination=contamination,
        random_state=42, n_jobs=-1
    )
    model.fit(X_train)
    return lambda X: (model.predict(X) == -1).astype(int)

def fit_dbscan(eps):
    model = DBSCAN(eps=eps, min_samples=10, n_jobs=-1)
    model.fit(X_train)
    core = model.components_
    if len(core) == 0:
        return lambda X: np.ones(len(X), dtype=int)
    neighbours = NearestNeighbors(n_neighbors=1)
    neighbours.fit(core)

    def predict(X):
        distances, _ = neighbours.kneighbors(X)
        return (distances[:, 0] > eps).astype(int)

    return predict

def calculate_metrics(actual, predicted):
    precision, recall, f1, _ = precision_recall_fscore_support(
        actual, predicted, average="binary", zero_division=0
    )
    return precision, recall, f1

# 4. Parameter selection
print("\n===== PARAMETER SELECTION =====")
nn = NearestNeighbors(n_neighbors=10)
nn.fit(X_train)
distances, _ = nn.kneighbors(X_train)
eps_candidates = [
    max(0.000001, float(np.quantile(distances[:, -1], q)))
    for q in [0.85, 0.90, 0.95]
]

configurations = [
    ("Isolation Forest", fit_isolation_forest, [0.01, 0.02, 0.05]),
    ("DBSCAN", fit_dbscan, eps_candidates)
]
results = []
real_results = test.copy()
controlled_results = test_modified.copy()
controlled_results["injected_anomaly"] = y_test

# 5. Experimental evaluation
for name, fit_model, parameters in configurations:
    best_parameter = None
    best_f1 = -1

    # Select parameter using validation data
    for parameter in parameters:
        predict = fit_model(parameter)
        _, _, f1 = calculate_metrics(y_validation, predict(X_validation))
        print(f"{name}: parameter={parameter:.4f}, validation F1={f1:.4f}")
        if f1 > best_f1:
            best_f1 = f1
            best_parameter = parameter

    start = perf_counter()
    predict = fit_model(best_parameter)
    training_time = perf_counter() - start

    start = perf_counter()
    real_predictions = predict(X_test)
    prediction_time = perf_counter() - start

    controlled_predictions = predict(X_test_modified)
    precision, recall, f1 = calculate_metrics(y_test, controlled_predictions)

    column = name.lower().replace(" ", "_")
    real_results[column] = real_predictions
    controlled_results[column] = controlled_predictions

    results.append({
        "model": name,
        "parameter": round(best_parameter, 6),
        "test_segments": len(test),
        "real_flags": int(real_predictions.sum()),
        "injected_anomalies": int(y_test.sum()),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "training_seconds": round(training_time, 4),
        "prediction_seconds": round(prediction_time, 4)
    })

# 6. Save results
summary = pd.DataFrame(results)
print("\n===== FINAL MODEL COMPARISON =====")
print(summary.to_string(index=False))
summary.to_csv(DATA_FOLDER / "coursework_model_comparison.csv", index=False)
real_results.to_csv(DATA_FOLDER / "coursework_real_predictions.csv", index=False)
controlled_results.to_csv(DATA_FOLDER / "coursework_controlled_results.csv", index=False)
print("\nAll results saved in:", DATA_FOLDER)
print("Original dataset was not modified.")
print("Experiment completed.")
