
import paho.mqtt.client as mqtt
from datetime import datetime
from database import create_database, save_stock

BROKER = "test.mosquitto.org"
PORT = 1883
TOPIC = "snakesafe-demo-a050939/dhanusha/stock"

HOSPITAL_ID = "DHANUSHA_01"


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker!")
        client.subscribe(TOPIC, qos=1)
        print("Subscribed to:", TOPIC)
    else:
        print("Connection failed:", reason_code)


def on_message(client, userdata, message):
    try:
        stock = int(message.payload.decode("utf-8").strip())

        if stock < 0:
            raise ValueError("Negative stock is not allowed")

        received_at = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

        print("-----------------------------")
        print("Hospital: Dhanusha")
        print("Received stock:", stock)
        print("Received at:", received_at)

        save_stock(HOSPITAL_ID, stock)

    except (ValueError, UnicodeDecodeError) as error:
        print("Invalid MQTT message:", error)


if __name__ == "__main__":
    create_database()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message

    print("Connecting to MQTT broker...")
    client.connect(BROKER, PORT, 60)
    client.loop_forever()
