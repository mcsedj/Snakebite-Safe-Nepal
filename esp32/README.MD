# ESP32 Hospital Nodes

This directory contains three independent ESP32 hospital
simulations developed using PlatformIO and Wokwi in VS Code.

## Hospital Configuration

| Hospital | Identifier | Initial Stock |
|---|---|---:|
| Siraha | SIRAHA_01 | 10 |
| Dhanusha | DHANUSHA_01 | 15 |
| Saptari | SAPTARI_01 | 20 |

## Project Files

Each hospital directory contains:

- src/main.cpp - ESP32 application source code
- diagram.json - ESP32 circuit and pushbutton configuration
- platformio.ini - Build and library configuration
- wokwi.toml - Wokwi firmware configuration

## Hardware Simulation

- ESP32 development board
- Pushbutton connected to GPIO 18
- Internal pull-up configuration
- Simulated Wi-Fi connectivity

## MQTT Communication

Broker: broker.emqx.io
Port: 1883

Topic structure:

    snakesafe-demo-a050939/<hospital>/stock
    snakesafe-demo-a050939/<hospital>/heartbeat

Hospital topic names are lowercase:

- siraha
- dhanusha
- saptari

## Node Behaviour

- Publish initial stock after MQTT connection.
- Deduct one stock unit when the pushbutton is pressed.
- Prevent negative stock values.
- Publish heartbeat messages every 30 seconds.
- Attempt reconnection after communication failure.
- Publish current stock after reconnection.

## Compilation and Execution

Open the selected hospital directory in VS Code.

Compile the firmware:

    pio run

Open diagram.json and select Wokwi: Start Simulator.

The Python MQTT subscriber must be running to receive
stock and heartbeat messages.

## Current Limitations

The current graphical simulation environment is used
for individual ESP32 node testing.

Restarting a simulated node resets its stock to the
configured initial value.

Generated firmware and private credentials are excluded
from the repository.

This implementation is intended for academic simulation
and must not be used for real medical decisions.
