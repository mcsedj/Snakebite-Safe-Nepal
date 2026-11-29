# Snakebite Safe Nepal

## Project Overview

Snakebite Safe Nepal is a real-time distributed antivenom
availability and emergency referral information prototype.

The system simulates antivenom stock monitoring across
three hospitals in Nepal using ESP32, MQTT, Python,
SQLite and a Flask web dashboard.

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
- Wokwi Simulator
- MQTT and PubSubClient
- Python and Paho MQTT
- SQLite
- Flask
- HTML, CSS and JavaScript

## MQTT Configuration

- Broker: broker.emqx.io
- Port: 1883
- Communication: Publish/Subscribe
- Heartbeat interval: 30 seconds
- Communication timeout: 90 seconds

## Main Features

- Distributed hospital stock monitoring
- Pushbutton-based stock deduction
- MQTT stock and heartbeat messages
- Automatic MQTT reconnection
- Low-stock warning at 2 vials or fewer
- Out-of-stock warning at 0 vials
- UNKNOWN status when communication is unavailable
- Persistent backend data storage
- Automatic dashboard refresh every 5 seconds

## Repository Structure

- backend/ - Python subscriber, database and web dashboard
- esp32/dhanusha/ - Dhanusha ESP32 project
- esp32/saptari/ - Saptari ESP32 project
- esp32/siraha/ - Siraha ESP32 project

## Running the Backend

Install the required Python packages:

    pip install flask paho-mqtt

Open a terminal inside the backend directory:

    python mqtt_subscriber.py

Open another terminal inside the backend directory:

    python app.py

Access the dashboard:

    http://127.0.0.1:5000

## Running the ESP32 Nodes

1. Install Visual Studio Code.
2. Install the PlatformIO and Wokwi extensions.
3. Configure a valid Wokwi license.
4. Open the selected hospital project.
5. Compile the firmware using pio run.
6. Open diagram.json.
7. Start the Wokwi simulator.
8. Press the pushbutton to simulate stock deduction.

## Testing and Limitations

Individual ESP32 nodes are tested using Wokwi in VS Code.

Simultaneous graphical simulation of all three ESP32
nodes is currently limited in the development environment.

Performance and concurrent communication testing
are documented separately as testing progresses.

## Safety Notice

This system is an academic prototype using simulated data.
It is not a certified medical or emergency referral system.

The public MQTT broker must not be used for confidential
patient information or real hospital inventory data.

Stock values from disconnected hospitals must not be
treated as confirmed availability.

## Academic Context

Universidade da Maia (UMAIA)
Master in Information Technology
Real-Time Distributed Systems
Academic Year 2026/2027
