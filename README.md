# Snakebite Safe Nepal

## Project Overview

Snakebite Safe Nepal is a real-time distributed antivenom
availability and emergency referral information prototype.

The system simulates antivenom stock monitoring across
three hospitals in Nepal using ESP32, MQTT, Python,
SQLite and a Flask web dashboard.

The objective is to demonstrate distributed communication,
real-time monitoring, fault detection, persistent storage
and performance evaluation.

## System Architecture

ESP32 Hospital Nodes -> MQTT Broker -> Python Subscriber
-> SQLite Database -> Flask Web Dashboard

## Hospital Nodes

| Hospital | Hospital ID | Initial Stock |
|---|---|---:|
| Siraha | SIRAHA_01 | 10 |
| Dhanusha | DHANUSHA_01 | 15 |
| Saptari | SAPTARI_01 | 20 |

## Technologies

- ESP32 and Arduino C++
- Visual Studio Code
- PlatformIO
- Wokwi Simulator and Wokwi CLI
- MQTT and PubSubClient
- Python and Paho MQTT
- SQLite
- Flask
- HTML, CSS and JavaScript
- NumPy and Matplotlib

## MQTT Configuration

- Broker: broker.emqx.io
- Port: 1883
- Communication: Publish/Subscribe
- ESP32 publication QoS: 0
- Backend subscription QoS: 1
- Heartbeat interval: 30 seconds
- Communication timeout: 90 seconds
- Dashboard refresh interval: 5 seconds

### MQTT Topics

Topic prefix: snakesafe-demo-a050939

| Hospital | Stock Topic Suffix | Heartbeat Topic Suffix |
|---|---|---|
| Siraha | siraha/stock | siraha/heartbeat |
| Dhanusha | dhanusha/stock | dhanusha/heartbeat |
| Saptari | saptari/stock | saptari/heartbeat |

## Main Features

- Distributed hospital stock monitoring
- Pushbutton-based stock deduction
- Serial command-based stock deduction
- Prevention of negative stock quantities
- MQTT stock and heartbeat messages
- Automatic MQTT reconnection
- Low-stock warning at 2 vials or fewer
- Empty-stock warning at 0 vials
- UNKNOWN status after communication timeout
- Last known stock identification
- STOCK UNVERIFIED warning for disconnected hospitals
- Low-stock counters restricted to online hospitals
- Persistent backend data storage
- Automatic dashboard refresh every 5 seconds
- Dashboard API failure handling
- Concurrent monitoring of three simulated hospitals

## Repository Structure

- backend/ - Python subscriber, database and dashboard
- esp32/dhanusha/ - Dhanusha ESP32 project
- esp32/saptari/ - Saptari ESP32 project
- esp32/siraha/ - Siraha ESP32 project
- tests/evidence/functional/ - Functional test evidence
- tests/ft14_button_analysis.py - Button response time analysis
- tests/performance/ - Performance testing scripts
- tests/performance/results/ - Raw experimental results
- tests/performance/comparison/ - Validated comparisons

## Running the Backend

Install the required Python packages:

    python -m pip install flask paho-mqtt

Open a terminal inside the backend directory:

    python mqtt_subscriber.py

Open another terminal inside the backend directory:

    python app.py

Access the dashboard:

    http://127.0.0.1:5000

Access the JSON API:

    http://127.0.0.1:5000/api/hospitals

## Running the ESP32 Nodes

### Option 1 - Graphical Simulation

1. Install Visual Studio Code.
2. Install PlatformIO and Wokwi extensions.
3. Configure a valid Wokwi license.
4. Open the selected hospital project.
5. Compile the firmware using pio run.
6. Open diagram.json.
7. Start the Wokwi simulator.
8. Press the pushbutton to simulate stock deduction.

### Option 2 - Wokwi CLI

Install and configure Wokwi CLI with a valid token.

Open a separate terminal for each hospital project.

Compile the firmware:

    pio run

Start the interactive simulation:

    wokwi-cli . --interactive --timeout 300000

Press D or d to simulate stock deduction.

Three hospital nodes were successfully monitored
concurrently using separate CLI sessions.

Simulation duration depends on Wokwi account limits.

Never publish Wokwi authentication tokens in the repository.

## Functional Testing

Fourteen functional test scenarios were covered.

| Test | Description |
|---|---|
| FT01 | Hospital connectivity |
| FT02 | Initial stock validation |
| FT03 | Stock deduction |
| FT04 | Low-stock warning |
| FT05 | Empty-stock warning |
| FT06 | Negative stock prevention |
| FT07 | Communication timeout detection |
| FT08 | Communication recovery after restart |
| FT09 | SQLite database persistence |
| FT10 | Periodic heartbeat validation |
| FT11 | Concurrent hospital monitoring |
| FT12 | Automatic dashboard refresh |
| FT13 | UNKNOWN stock information validation |
| FT14 | Button detection response time validation |

Functional testing demonstrated the principal
monitoring and fault-detection features of the prototype.

The observed heartbeat interval was approximately
30.010 seconds in simulation time.

### FT14 - Button Response Time Validation

Button response time was measured on the simulated Siraha ESP32 node under normal operating conditions. Two runs provided 10 stock deduction measurements each.

| Metric | Result |
|---|---:|
| Recorded samples | 20 |
| Deadline | 100 ms |
| Minimum response time | 4.6160 ms |
| Maximum response time | 29.0330 ms |
| Mean response time | 16.9196 ms |
| Jitter (population standard deviation) | 8.1669 ms |
| Recorded samples within deadline | 20/20 |
| Recorded sample compliance | 100% |

Four additional button detections at zero stock demonstrated negative stock prevention. These are excluded from the planned 20-sample stock deduction analysis.

Raw logs, screenshots, CSV, statistics and histogram are stored in `tests/evidence/functional/`. The earlier screenshots illustrate preliminary or supplementary runs; the final statistics use the two saved raw logs.

To reproduce the analysis from the repository root (requires Matplotlib):

    python tests/ft14_button_analysis.py

## Performance Testing

Performance experiments were conducted using Python
MQTT clients and an isolated experimental topic.

A preliminary experiment with 20 messages was completed
before conducting two experiments of 1000 messages each.

### Experimental Conditions

| Parameter | Condition A | Condition B |
|---|---:|---:|
| Attempted messages | 1000 | 1000 |
| MQTT QoS | 0 | 0 |
| Controlled application delay | 0 ms | 200 ms |
| Approximate publication rate | 10 msg/s | 3.33 msg/s |
| Deadline | 2000 ms | 2000 ms |

### Validated Performance Results

| Metric | Condition A | Condition B |
|---|---:|---:|
| Received messages | 898 | 1000 |
| Messages not received | 102 | 0 |
| Minimum latency (ms) | 162.3734 | 242.3929 |
| Maximum latency (ms) | 406.0914 | 393.0097 |
| Mean latency (ms) | 248.2554 | 248.4156 |
| Jitter (ms) | 48.1971 | 15.0509 |
| P95 latency (ms) | 320.7504 | 267.9768 |
| P99 latency (ms) | 329.6374 | 330.0103 |
| Delivery rate | 89.80% | 100% |
| Observed message loss | 10.20% | 0% |
| Deadline compliance | 89.80% | 100% |

### Comparative Analysis

- Mean latency difference: 0.1601 ms
- Observed jitter reduction: 68.7723%
- Delivery improvement: 10.20 percentage points

Both experimental datasets passed independent
statistical recalculation and CSV validation.

Jitter is defined in this experiment as the population
standard deviation of received-message latencies.

Condition B demonstrated improved delivery and lower
jitter during the observed experiment.

However, the publication rate also differed between
the two conditions. Therefore, the improvement cannot
be attributed solely to the controlled delay.

## Reproducing Performance Tests

Install the required analysis packages:

    python -m pip install paho-mqtt numpy matplotlib

From the repository root, run a preliminary experiment:

    python tests/performance/performance_test.py --condition A --count 20

Run Condition A:

    python tests/performance/performance_test.py --condition A --count 1000

Run Condition B:

    python tests/performance/performance_test.py --condition B --count 1000

Each experiment generates:

- latency.csv
- summary.json
- histogram.png

The comparison script validates the original recorded
experimental datasets:

    python tests/performance/compare_results.py

To compare newly generated experiments, update the
experiment folder names in compare_results.py.

The comparison script generates:

- performance_comparison.csv
- latency_comparison.png
- jitter_comparison.png
- deadline_comparison.png
- delivery_comparison.png

## Limitations

- FT14 measures local button response in simulation on the Siraha node only, not complete MQTT or dashboard latency.
- Observed button response times are not guaranteed worst-case bounds.
- Missed button presses were not independently quantified.

- This system uses simulated hospital inventory data.
- Simultaneous graphical simulation is limited in
  the development environment.
- Concurrent simulation was demonstrated using Wokwi CLI.
- Wokwi session duration depends on account limits.
- ESP32 stock values reset after simulation restart.
- QoS 0 does not guarantee message delivery.
- The public MQTT broker introduces external variability.
- Public MQTT topics do not provide production-grade
  authentication or confidentiality.
- Performance tests measure Python-to-MQTT-to-Python
  application latency, not complete ESP32-to-dashboard
  latency.
- Condition B introduces application-level delay,
  not actual network congestion.
- Different publication rates limit causal comparison.
- Experimental deadline compliance does not establish
  a deterministic hard real-time guarantee.
- An ONLINE heartbeat indicates communication activity,
  not independently verified physical inventory.

## Future Improvements

- Authenticated and encrypted MQTT communication
- Private or dedicated MQTT broker
- QoS 1 publication with duplicate detection
- Persistent stock storage at hospital nodes
- Restocking functionality
- Complete end-to-end latency instrumentation
- Controlled network impairment experiments
- Repeated experiments at identical publication rates
- Improved stock freshness and integrity validation

## Safety Notice

This system is an academic prototype using simulated data.

It is not a certified medical or emergency referral system
and must not be used for real clinical decisions.

The public MQTT broker must not be used for confidential
patient information or real hospital inventory data.

Stock values from disconnected hospitals must not be
treated as confirmed availability.


## Author and Academic Context

**Project developed by / Projeto desenvolvido por:**  
Dhananjaya Acharya

**University / Universidade:**  
University of Maia — Universidade da Maia (UMAIA), Portugal 🇵🇹

**Degree / Curso:**  
Master's in Information Technology — Mestrado em Informática

**Course Unit / Unidade Curricular:**  
Real-Time Distributed Systems — Sistemas Distribuídos de Tempo Real

**Professor / Docente:**  
Prof.ª Célia Maria Martins Soares

**Academic Year / Ano Letivo:**  
2026/2027

---

## Beyond an Academic Project — A Vision for Nepal 🇳🇵

Snakebite Safe Nepal was developed as an academic prototype at the University of Maia, Portugal. However, the inspiration behind this project comes from a real healthcare challenge faced by communities in Nepal.

My vision is to continue developing this solution beyond the academic environment, with the hope that one day it can be implemented in Nepal as a reliable real-time information system connecting hospitals and snakebite treatment centres.

Although the current version uses simulated data, its purpose is inspired by real problems, real communities and the importance of timely access to healthcare.

If this project can one day help even one family reach the right treatment centre in time, I will consider it a meaningful success.

---

**“An academic project today, a hope for saving lives tomorrow.”**

*Connecting technology, healthcare and humanity.*

**Developed in Portugal 🇵🇹 — Inspired by Nepal 🇳🇵 — Designed for a better tomorrow.**