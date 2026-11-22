

import paho.mqtt.client as mqtt
from datetime import datetime
from database import create_database, save_stock, save_heartbeat

# MQTT broker
BROKER = "test.mosquitto.org"
PORT = 1883

# MQTT topics
STOCK_TOPIC = "snakesafe-demo-a050939/dhanusha/stock"
HEARTBEAT_TOPIC = "snakesafe-demo-a050939/dhanusha/heartbeat"

# Hospital information
HOSPITAL_ID = "DHANUSHA_01"


# Called when MQTT connects
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker!", flush=True)

        client.subscribe(STOCK_TOPIC, qos=1)
        client.subscribe(HEARTBEAT_TOPIC, qos=1)

        print("Subscribed to stock:", STOCK_TOPIC, flush=True)
        print("Subscribed to heartbeat:", HEARTBEAT_TOPIC, flush=True)

    else:
        print("Connection failed:", reason_code, flush=True)


# Called when MQTT disconnects
def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    print("--------------------------------", flush=True)
    print("MQTT disconnected!", flush=True)
    print("Reason:", reason_code, flush=True)
    print("Waiting for automatic reconnection...", flush=True)


# Called when an MQTT message arrives
def on_message(client, userdata, message):
    try:
        payload = message.payload.decode("utf-8").strip()

        received_at = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

        # Receive hospital stock
        if message.topic == STOCK_TOPIC:
            stock = int(payload)

            if stock < 0:
                raise ValueError("Negative stock is not allowed")

            print("-----------------------------")
            print("Hospital: Dhanusha")
            print("Received stock:", stock)
            print("Received at:", received_at)

            save_stock(HOSPITAL_ID, stock)

        # Receive hospital heartbeat
        elif message.topic == HEARTBEAT_TOPIC:
            if payload != HOSPITAL_ID:
                print("Ignoring unknown heartbeat:", payload)
                return

            print("-----------------------------")
            print("Hospital: Dhanusha")
            print("Heartbeat received:", payload)
            print("Received at:", received_at)

            save_heartbeat(HOSPITAL_ID)

    except (ValueError, UnicodeDecodeError) as error:
        print("Invalid MQTT message:", error)

    except Exception as error:
        print("Error processing MQTT message:", error)


# Start MQTT subscriber
if __name__ == "__main__":
    create_database()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    # Wait progressively longer between failed reconnect attempts
    client.reconnect_delay_set(min_delay=1, max_delay=10)

    print("Connecting to MQTT broker...")
    client.connect(BROKER, PORT, 60)
    client.loop_forever()
