import argparse
import csv
import json
import time
import uuid
import threading
import statistics
from pathlib import Path

import paho.mqtt.client as mqtt
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ==========================================
# EXPERIMENT CONFIGURATION
# ==========================================

BROKER = "broker.emqx.io"
PORT = 1883
DEADLINE_MS = 2000
QOS = 0
INTERVAL_SECONDS = 0.1

parser = argparse.ArgumentParser()
parser.add_argument(
    "--condition",
    choices=["A", "B"],
    required=True
)
parser.add_argument(
    "--count",
    type=int,
    default=1000
)
args = parser.parse_args()

COUNT = args.count

if COUNT <= 0:
    parser.error("--count must be positive")

DELAY_MS = 0 if args.condition == "A" else 200

RUN_ID = uuid.uuid4().hex

TOPIC = (
    "snakesafe-demo-a050939/"
    f"performance/{RUN_ID}"
)

OUTPUT = (
    Path(__file__).resolve().parent
    / "results"
    / f"{args.condition}_{COUNT}_{RUN_ID[:8]}"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

sent = {}
received = {}
lock = threading.Lock()

subscriber_ready = threading.Event()
publisher_ready = threading.Event()

# ==========================================
# MQTT CALLBACKS
# ==========================================

def on_sub_connect(
    client, userdata, flags,
    reason_code, properties
):
    if reason_code == 0:
        client.subscribe(TOPIC, qos=QOS)


def on_subscribe(
    client, userdata, mid,
    reason_codes, properties
):
    if reason_codes and not any(
        code.is_failure for code in reason_codes
    ):
        subscriber_ready.set()


def on_pub_connect(
    client, userdata, flags,
    reason_code, properties
):
    if reason_code == 0:
        publisher_ready.set()


def on_message(client, userdata, message):

    received_ns = time.perf_counter_ns()

    try:
        data = json.loads(
            message.payload.decode("utf-8")
        )

        if data["run_id"] != RUN_ID:
            return

        sequence = int(data["sequence"])

        with lock:
            if sequence in sent:
                received.setdefault(
                    sequence, received_ns
                )

    except (ValueError, KeyError, TypeError):
        return


# ==========================================
# MQTT CLIENTS
# ==========================================

subscriber = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id=f"sub-{RUN_ID}"
)

publisher = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id=f"pub-{RUN_ID}"
)

subscriber.on_connect = on_sub_connect
subscriber.on_subscribe = on_subscribe
subscriber.on_message = on_message

publisher.on_connect = on_pub_connect

print("=" * 50)
print("SNAKEBITE SAFE NEPAL")
print("PERFORMANCE EXPERIMENT")
print("=" * 50)

print("Condition:", args.condition)
print("Messages:", COUNT)
print("Broker:", BROKER)
print("Publish QoS:", QOS)
print("Controlled delay:", DELAY_MS, "ms")
print("Deadline:", DEADLINE_MS, "ms")

# ==========================================
# CONNECT AND TRANSMIT
# ==========================================

try:

    subscriber.connect(BROKER, PORT, 60)
    subscriber.loop_start()

    if not subscriber_ready.wait(15):
        raise RuntimeError(
            "Subscriber not ready"
        )

    publisher.connect(BROKER, PORT, 60)
    publisher.loop_start()

    if not publisher_ready.wait(15):
        raise RuntimeError(
            "Publisher not ready"
        )

    print("Both MQTT clients connected.")
    print("Starting measurement...")

    for sequence in range(1, COUNT + 1):

        with lock:
            sent[sequence] = time.perf_counter_ns()

        # Controlled application-level delay
        if DELAY_MS > 0:
            time.sleep(DELAY_MS / 1000)

        payload = json.dumps({
            "run_id": RUN_ID,
            "sequence": sequence
        })

        result = publisher.publish(
            TOPIC,
            payload,
            qos=QOS,
            retain=False
        )

        if result.rc != mqtt.MQTT_ERR_SUCCESS:
            print("Publish error:", sequence)

        if sequence % 100 == 0 or sequence == COUNT:
            print(
                f"Attempted {sequence}/{COUNT}",
                flush=True
            )

        time.sleep(INTERVAL_SECONDS)

    print("Waiting for remaining messages...")
    time.sleep(10)

finally:

    publisher.disconnect()
    subscriber.disconnect()

    publisher.loop_stop()
    subscriber.loop_stop()

# ==========================================
# CALCULATE LATENCY
# ==========================================

latencies = []
rows = []
deadline_met = 0

for sequence, sent_ns in sorted(sent.items()):

    received_ns = received.get(sequence)

    if received_ns is not None:

        latency = (
            received_ns - sent_ns
        ) / 1_000_000

        latencies.append(latency)

        met = latency <= DEADLINE_MS

        if met:
            deadline_met += 1

        rows.append([
            sequence,
            sent_ns,
            received_ns,
            round(latency, 6),
            "RECEIVED",
            "YES" if met else "NO"
        ])

    else:

        rows.append([
            sequence,
            sent_ns,
            "",
            "",
            "NOT RECEIVED",
            "NO"
        ])

# ==========================================
# SAVE CSV EVIDENCE
# ==========================================

csv_path = OUTPUT / "latency.csv"

with open(
    csv_path, "w",
    newline="", encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "sequence",
        "sent_ns",
        "received_ns",
        "latency_ms",
        "delivery_status",
        "deadline_met"
    ])

    writer.writerows(rows)

# ==========================================
# STATISTICAL ANALYSIS
# ==========================================

total_sent = len(sent)
total_received = len(latencies)
lost = total_sent - total_received

summary = {
    "condition": args.condition,
    "broker": BROKER,
    "qos": QOS,
    "controlled_delay_ms": DELAY_MS,
    "deadline_ms": DEADLINE_MS,
    "attempted_messages": total_sent,
    "received_messages": total_received,
    "not_received_messages": lost,
    "delivery_percent":
        100 * total_received / total_sent,
    "loss_percent":
        100 * lost / total_sent,
    "deadline_met": deadline_met,
    "deadline_missed":
        total_sent - deadline_met,
    "deadline_compliance_percent":
        100 * deadline_met / total_sent
}

if latencies:

    summary.update({
        "minimum_ms": min(latencies),
        "maximum_ms": max(latencies),
        "mean_ms": statistics.mean(latencies),
        "jitter_ms": statistics.pstdev(latencies),
        "p95_ms": float(
            np.percentile(latencies, 95)
        ),
        "p99_ms": float(
            np.percentile(latencies, 99)
        )
    })

# ==========================================
# SAVE SUMMARY
# ==========================================

summary_path = OUTPUT / "summary.json"

with open(
    summary_path, "w", encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

print("\nPERFORMANCE RESULTS")
print("=" * 50)

for key, value in summary.items():

    if isinstance(value, float):
        print(f"{key}: {value:.4f}")
    else:
        print(f"{key}: {value}")

# ==========================================
# GENERATE HISTOGRAM
# ==========================================

if latencies:

    plt.figure(figsize=(10, 6))

    plt.hist(
        latencies,
        bins=30,
        edgecolor="black"
    )

    plt.axvline(
        statistics.mean(latencies),
        linestyle="--",
        label="Mean latency"
    )

    plt.title(
        "Snakebite Safe Nepal - "
        f"Condition {args.condition}"
    )

    plt.xlabel("Latency (ms)")
    plt.ylabel("Number of messages")
    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()

    plt.savefig(
        OUTPUT / "histogram.png",
        dpi=300
    )

    plt.close()

print("\nResults saved in:")
print(OUTPUT)

print("\nEXPERIMENT COMPLETED")