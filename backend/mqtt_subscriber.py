
import paho.mqtt.client as mqtt
from datetime import datetime

BROKER = "test.mosquitto.org"
PORT = 1883
TOPIC = "snakesafe-demo-a050939/dhanusha/stock"

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker!")
        client.subscribe(TOPIC)
        print("Subscribed to:", TOPIC)
    else:
        print("Connection failed:", reason_code)

def on_message(client, userdata, message):
    stock = message.payload.decode("utf-8")
    received_at = datetime.now().astimezone().isoformat(timespec="seconds")

    print("-----------------------------")
    print("Hospital: Dhanusha")
    print("Received stock:", stock)
    print("Received at:", received_at)
    print("Topic:", message.topic)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

print("Connecting to MQTT broker...")
client.connect(BROKER, PORT, 60)
client.loop_forever()
