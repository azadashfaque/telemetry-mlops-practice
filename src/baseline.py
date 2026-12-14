import csv
import mlflow


def load_latencies(filepath):
    rows = []
    with open(filepath, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            rows.append((row["timestamp"], float(row["latency_ms"])))
    return rows


def detect_spikes(rows, multiplier=2.0):
    values = [latency for _, latency in rows]
    average = sum(values) / len(values)
    threshold = average * multiplier

    flagged = []
    for timestamp, latency in rows:
        if latency > threshold:
            flagged.append((timestamp, latency, round(threshold, 2)))
    return average, threshold, flagged

def detect_rolling_spikes(rows, window=3, multiplier=1.5):
    """Flag points that exceed `multiplier * median` of the prior `window` values."""
    if window < 1:
        raise ValueError("window must be at least 1")

    flagged = []
    history = []

    for timestamp, latency in rows:
        if len(history) >= window:
            recent = sorted(history[-window:])
            mid = window // 2
            if window % 2 == 1:
                median = recent[mid]
            else:
                median = (recent[mid - 1] + recent[mid]) / 2.0

            threshold = median * multiplier
            if latency > threshold:
                flagged.append((timestamp, latency, round(threshold, 2)))

        history.append(latency)

    return flagged

def run_rolling_experiment(
    window=3,
    multiplier=1.5,
    run_name="rolling-median-w3-m1.5",
    data_path="data/latency.csv",
):
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("latency-baseline-experiments")

    data = load_latencies(data_path)
    anomalies = detect_rolling_spikes(data, window=window, multiplier=multiplier)

    with mlflow.start_run(run_name=run_name):
        mlflow.log_param("detector", "rolling_median")
        mlflow.log_param("window", window)
        mlflow.log_param("multiplier", multiplier)
        mlflow.log_param("data_path", data_path)
        mlflow.log_metric("rolling_flagged_count", len(anomalies))

    print(f"Detector: rolling_median (window={window}, multiplier={multiplier})")
    print("Flagged rows (timestamp, latency_ms, threshold_ms):")
    for item in anomalies:
        print(" ", item)




def run_experiment(multiplier=2.0, run_name="average-multiplier-baseline", data_path="data/latency.csv"):
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("latency-baseline-experiments")

    data = load_latencies(data_path)
    avg, threshold, anomalies = detect_spikes(data, multiplier=multiplier)

    with mlflow.start_run(run_name=run_name):
        mlflow.log_param("multiplier", multiplier)
        mlflow.log_param("data_path", data_path)
        mlflow.log_metric("average_latency_ms", round(avg, 2))
        mlflow.log_metric("threshold_ms", round(threshold, 2))
        mlflow.log_metric("flagged_count", len(anomalies))

    print(f"Average latency: {avg:.2f} ms")
    print(f"Threshold: {threshold:.2f} ms")
    print("Flagged rows (timestamp, latency_ms, threshold_ms):")
    for item in anomalies:
        print(" ", item)


if __name__ == "__main__":
    run_rolling_experiment()