# Coursework experimental results

The comparison CSV records the values displayed in the successful local execution of `isolation_forest_vs_dbscan.py`. It was transcribed from the terminal screenshot; it is not a byte-for-byte copy of the locally generated CSV. Timings are from that single run.

The sample contains 5,319 GPS observations across 24 selected journey groups, 19 vehicles and four routes (9, 15, 17 and 115). Preprocessing produced 5,255 segments: 3,074 training, 1,022 validation and 1,159 test segments.

The controlled test contained 58 injected anomalies. Precision, recall and F1-score refer to injected feature-level anomalies, not independently verified real-world incidents. Flags on unmodified data are potential irregularities, not confirmed security threats.

The four coursework scripts were restored from the previously supplied code with formatting condensed; the local files themselves were not accessible for byte-for-byte verification. The scripts retain the original local Windows data paths.
