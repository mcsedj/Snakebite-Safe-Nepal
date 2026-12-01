import re
import csv
import statistics
from pathlib import Path
import matplotlib.pyplot as plt

base = Path(__file__).resolve().parent
folder = base / "evidence" / "functional"

results = []

for run in (1, 2):
    matches = list(folder.glob(f"F14_RUN{run}*.txt"))

    if len(matches) != 1:
        raise ValueError(f"Run {run}: expected exactly one raw file")

    file = matches[0]

    content = file.read_text(encoding="utf-8-sig")

    values = re.findall(
        r"Button Response Time \(ms\):\s*([\d.]+)",
        content
    )

    if len(values) < 10:
        raise ValueError(f"Run {run}: insufficient samples")

    for test, value in enumerate(values[:10], 1):
        latency = float(value)

        results.append([
            run,
            test,
            latency,
            "PASS" if latency <= 100 else "FAIL"
        ])

latencies = [row[2] for row in results]
passed = sum(v <= 100 for v in latencies)

summary = (
    "FT14 - Button Response Time Analysis\n"
    "====================================\n"
    f"Recorded samples: {len(latencies)}\n"
    f"Minimum: {min(latencies):.4f} ms\n"
    f"Maximum: {max(latencies):.4f} ms\n"
    f"Mean: {statistics.mean(latencies):.4f} ms\n"
    f"Jitter: {statistics.pstdev(latencies):.4f} ms\n"
    f"Deadline: 100 ms\n"
    f"Recorded samples within deadline: {passed}\n"
    f"Recorded sample compliance: "
    f"{passed / len(latencies) * 100:.2f}%\n"
)

print(summary)

with open(folder / "FT14_Results.csv",
          "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Run", "Test", "Response_ms", "Deadline_Result"
    ])

    writer.writerows(results)

(folder / "FT14_Statistics.txt").write_text(
    summary, encoding="utf-8"
)

plt.figure(figsize=(9, 5))
plt.hist(latencies, bins=10, edgecolor="black")

plt.title("FT14 - Button Detection Response Time")
plt.xlabel("Response Time (ms)")
plt.ylabel("Frequency")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    folder / "FT14_Histogram.png",
    dpi=300
)

plt.close()

print("FT14 analysis completed successfully.")