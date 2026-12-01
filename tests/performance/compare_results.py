import csv
import json
import math
import statistics
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ==========================================
# CONFIGURATION
# ==========================================

BASE = Path(__file__).resolve().parent
RESULTS = BASE / "results"
OUTPUT = BASE / "comparison"

OUTPUT.mkdir(parents=True, exist_ok=True)

DEADLINE_MS = 2000

EXPERIMENTS = {
    "A": RESULTS / "A_1000_32bfb12e",
    "B": RESULTS / "B_1000_e6a1ac32"
}

comparison = []

print("=" * 60)
print("SNAKEBITE SAFE NEPAL")
print("PERFORMANCE COMPARISON AND VALIDATION")
print("=" * 60)

# ==========================================
# INDEPENDENT CSV VALIDATION
# ==========================================

for condition, folder in EXPERIMENTS.items():

    csv_file = folder / "latency.csv"
    json_file = folder / "summary.json"

    with open(
        csv_file, encoding="utf-8"
    ) as file:
        rows = list(csv.DictReader(file))

    with open(
        json_file, encoding="utf-8"
    ) as file:
        original = json.load(file)

    total = len(rows)

    sequences = [
        int(row["sequence"])
        for row in rows
    ]

    unique = len(set(sequences))

    latencies = []
    deadline_met = 0
    errors = []

    if total != 1000:
        errors.append("Unexpected record count")

    if sorted(sequences) != list(range(1, 1001)):
        errors.append("Invalid sequence numbers")

    for row in rows:

        if row["delivery_status"] == "RECEIVED":

            sent_ns = int(row["sent_ns"])
            received_ns = int(row["received_ns"])

            latency = (
                received_ns - sent_ns
            ) / 1_000_000

            latencies.append(latency)

            if latency < 0:
                errors.append("Negative latency")

            if not math.isclose(
                latency,
                float(row["latency_ms"]),
                rel_tol=0,
                abs_tol=0.000001
            ):
                errors.append("Latency mismatch")

            met = latency <= DEADLINE_MS

            if met:
                deadline_met += 1

            expected = "YES" if met else "NO"

            if row["deadline_met"] != expected:
                errors.append("Deadline mismatch")

        elif row["delivery_status"] == "NOT RECEIVED":

            if row["deadline_met"] != "NO":
                errors.append("Missing message deadline error")

            if row["received_ns"] or row["latency_ms"]:
                errors.append("Invalid missing message data")

        else:
            errors.append("Invalid delivery status")

    received = len(latencies)
    lost = total - received

    if not latencies:
        raise RuntimeError(
            f"Condition {condition}: no latency data"
        )

    result = {
        "condition": condition,
        "attempted_messages": total,
        "unique_sequences": unique,
        "received_messages": received,
        "not_received_messages": lost,
        "minimum_ms": min(latencies),
        "maximum_ms": max(latencies),
        "mean_ms": statistics.mean(latencies),
        "jitter_ms": statistics.pstdev(latencies),
        "p95_ms": float(
            np.percentile(latencies, 95)
        ),
        "p99_ms": float(
            np.percentile(latencies, 99)
        ),
        "delivery_percent":
            received / total * 100,
        "loss_percent":
            lost / total * 100,
        "deadline_met": deadline_met,
        "deadline_missed":
            total - deadline_met,
        "deadline_compliance_percent":
            deadline_met / total * 100
    }

    # Compare independently calculated results
    # against original JSON statistics.

    for key, value in result.items():

        if key in original:

            if isinstance(value, (int, float)):

                if not math.isclose(
                    value,
                    original[key],
                    rel_tol=0,
                    abs_tol=0.0001
                ):
                    errors.append(
                        f"JSON mismatch: {key}"
                    )

    result["validation"] = (
        "PASS" if not errors else "FAIL"
    )

    comparison.append(result)

    print(f"\nCONDITION {condition}")
    print("-" * 60)

    for key, value in result.items():

        if isinstance(value, float):
            print(f"{key}: {value:.4f}")
        else:
            print(f"{key}: {value}")

    if errors:
        print("Validation errors:")
        for error in errors:
            print(error)

# ==========================================
# STOP IF VALIDATION FAILS
# ==========================================

if any(
    item["validation"] != "PASS"
    for item in comparison
):
    raise RuntimeError(
        "Validation failed. Review source data."
    )

# ==========================================
# SAVE COMPARISON CSV
# ==========================================

with open(
    OUTPUT / "performance_comparison.csv",
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=comparison[0].keys()
    )

    writer.writeheader()
    writer.writerows(comparison)

a, b = comparison

# ==========================================
# GRAPH 1 - LATENCY COMPARISON
# ==========================================

labels = [
    "Minimum",
    "Mean",
    "Maximum",
    "P95",
    "P99"
]

keys = [
    "minimum_ms",
    "mean_ms",
    "maximum_ms",
    "p95_ms",
    "p99_ms"
]

x = np.arange(len(labels))
width = 0.35

plt.figure(figsize=(10, 6))

plt.bar(
    x - width / 2,
    [a[key] for key in keys],
    width,
    label="Condition A",
    color="#2563eb"
)

plt.bar(
    x + width / 2,
    [b[key] for key in keys],
    width,
    label="Condition B",
    color="#16a34a"
)

plt.xticks(x, labels)
plt.ylabel("Latency (ms)")
plt.title("MQTT Latency Comparison")
plt.legend()
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "latency_comparison.png",
    dpi=300
)

plt.close()

# ==========================================
# GRAPH 2 - JITTER COMPARISON
# ==========================================

plt.figure(figsize=(8, 5))

bars = plt.bar(
    ["Condition A", "Condition B"],
    [a["jitter_ms"], b["jitter_ms"]],
    color=["#2563eb", "#16a34a"]
)

plt.bar_label(bars, fmt="%.2f ms")
plt.ylim(0, max(
    a["jitter_ms"], b["jitter_ms"]
) * 1.2)

plt.ylabel("Standard deviation (ms)")
plt.title("MQTT Latency Jitter Comparison")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "jitter_comparison.png",
    dpi=300
)

plt.close()

# ==========================================
# GRAPH 3 - DEADLINE COMPLIANCE
# ==========================================

plt.figure(figsize=(8, 5))

bars = plt.bar(
    ["Condition A", "Condition B"],
    [
        a["deadline_compliance_percent"],
        b["deadline_compliance_percent"]
    ],
    color=["#2563eb", "#16a34a"]
)

plt.bar_label(bars, fmt="%.2f%%")
plt.ylim(0, 110)
plt.ylabel("Deadline compliance (%)")
plt.title("Deadline Compliance - 2000 ms")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "deadline_comparison.png",
    dpi=300
)

plt.close()

# ==========================================
# GRAPH 4 - MESSAGE DELIVERY
# ==========================================

plt.figure(figsize=(8, 5))

conditions = ["Condition A", "Condition B"]

received = [
    a["received_messages"],
    b["received_messages"]
]

lost = [
    a["not_received_messages"],
    b["not_received_messages"]
]

bars = plt.bar(
    conditions,
    received,
    color="#16a34a",
    label="Received"
)

plt.bar_label(
    bars,
    label_type="center"
)

lost_bars = plt.bar(
    conditions,
    lost,
    bottom=received,
    color="#dc2626",
    label="Not received"
)

plt.bar_label(
    lost_bars,
    labels=[
        str(value) if value > 0 else ""
        for value in lost
    ],
    label_type="center"
)

plt.ylim(0, 1100)
plt.ylabel("Number of messages")
plt.title("MQTT Message Delivery Comparison")
plt.legend()
plt.tight_layout()

plt.savefig(
    OUTPUT / "delivery_comparison.png",
    dpi=300
)

plt.close()

# ==========================================
# FINAL COMPARATIVE CALCULATIONS
# ==========================================

mean_difference = (
    b["mean_ms"] - a["mean_ms"]
)

jitter_reduction = (
    (a["jitter_ms"] - b["jitter_ms"])
    / a["jitter_ms"] * 100
)

delivery_improvement = (
    b["delivery_percent"]
    - a["delivery_percent"]
)

print("\n" + "=" * 60)
print("FINAL COMPARATIVE ANALYSIS")
print("=" * 60)

print(
    f"Mean latency difference: "
    f"{mean_difference:.4f} ms"
)

print(
    f"Jitter reduction: "
    f"{jitter_reduction:.4f}%"
)

print(
    f"Delivery improvement: "
    f"{delivery_improvement:.2f} percentage points"
)

print("\nAll comparison files saved in:")
print(OUTPUT)

print("\nALL VALIDATIONS PASSED")
print("COMPARISON COMPLETED")