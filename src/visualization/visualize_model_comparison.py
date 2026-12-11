from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

DATA_FOLDER = Path.home() / "Documents" / "Python" / "klaipeda_analysis"
df = pd.read_csv(DATA_FOLDER / "coursework_model_comparison.csv")

# 1. Detection performance comparison
metrics = df.set_index("model")[["precision", "recall", "f1_score"]] * 100
metrics.columns = ["Precision", "Recall", "F1-score"]
ax = metrics.T.plot(
    kind="bar", figsize=(10, 6), color=["steelblue", "seagreen"], rot=0
)
ax.set_title("Isolation Forest vs DBSCAN")
ax.set_ylabel("Performance (%)")
ax.set_ylim(0, 115)
ax.grid(axis="y", alpha=0.3)
for container in ax.containers:
    ax.bar_label(container, fmt="%.2f%%", padding=3)
plt.tight_layout()
plt.savefig(DATA_FOLDER / "model_performance_comparison.png", dpi=300)
plt.close()

# 2. Computational performance comparison
runtime = df.set_index("model")[["training_seconds", "prediction_seconds"]]
runtime.columns = ["Training", "Prediction"]
ax = runtime.T.plot(
    kind="bar", figsize=(10, 6), color=["steelblue", "seagreen"], rot=0
)
ax.set_title("Computational Performance Comparison")
ax.set_ylabel("Execution time (seconds)")
ax.grid(axis="y", alpha=0.3)
ax.margins(y=0.15)
for container in ax.containers:
    ax.bar_label(container, fmt="%.4f", padding=3)
plt.tight_layout()
plt.savefig(DATA_FOLDER / "runtime_comparison.png", dpi=300)
plt.close()

# 3. Flagged segments on unmodified test data
ax = df.set_index("model")["real_flags"].plot(
    kind="bar", figsize=(8, 6), color=["steelblue", "seagreen"], rot=0
)
ax.set_title("Flagged Segments on Unmodified GPS Data")
ax.set_ylabel("Number of flagged segments")
ax.grid(axis="y", alpha=0.3)
ax.margins(y=0.15)
for container in ax.containers:
    ax.bar_label(container, padding=3)
plt.tight_layout()
plt.savefig(DATA_FOLDER / "detected_anomalies_comparison.png", dpi=300)
plt.close()
print("===== VISUALISATION COMPLETED =====")
print("1. model_performance_comparison.png")
print("2. runtime_comparison.png")
print("3. detected_anomalies_comparison.png")
print("Output folder:", DATA_FOLDER)
