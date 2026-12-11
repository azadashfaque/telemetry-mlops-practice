import csv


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
    return average, flagged


if __name__ == "__main__":
    data = load_latencies("data/latency.csv")
    avg, anomalies = detect_spikes(data)
    print(f"Average latency: {avg:.2f} ms")
    print("Flagged rows (timestamp, latency_ms, threshold_ms):")
    for item in anomalies:
        print(" ", item)