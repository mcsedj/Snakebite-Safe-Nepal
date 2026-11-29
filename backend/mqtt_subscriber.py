
import paho.mqtt.client as mqtt
from datetime import datetime

from database import (
    create_database,
    save_stock,
    save_heartbeat
)

# ======================================
# MQTT BROKER SETTINGS
# ======================================

##BROKER = "127.0.0.1"
BROKER = "broker.emqx.io"
PORT = 1883

TOPIC_PREFIX = "snakesafe-demo-a050939"

# ======================================
# ALL THREE HOSPITALS
# ======================================

HOSPITALS = {
    "dhanusha": "DHANUSHA_01",
    "saptari": "SAPTARI_01",
    "siraha": "SIRAHA_01"
}

# ======================================
# MQTT CONNECTION
# ======================================

def on_connect(
    client,
    userdata,
    flags,
    reason_code,
    properties
):

    if reason_code == 0:

        print(
            "Connected to MQTT broker!",
            flush=True
        )

        for hospital in HOSPITALS:

            stock_topic = (
                f"{TOPIC_PREFIX}/{hospital}/stock"
            )

            heartbeat_topic = (
                f"{TOPIC_PREFIX}/{hospital}/heartbeat"
            )

            client.subscribe(
                stock_topic,
                qos=1
            )

            client.subscribe(
                heartbeat_topic,
                qos=1
            )

            print(
                "Subscribed to stock:",
                stock_topic,
                flush=True
            )

            print(
                "Subscribed to heartbeat:",
                heartbeat_topic,
                flush=True
            )

    else:

        print(
            "MQTT connection failed:",
            reason_code,
            flush=True
        )


# ======================================
# MQTT DISCONNECTION
# ======================================

def on_disconnect(
    client,
    userdata,
    disconnect_flags,
    reason_code,
    properties
):

    print(
        "MQTT disconnected. Reason:",
        reason_code,
        flush=True
    )


# ======================================
# PROCESS RECEIVED MESSAGES
# ======================================

def on_message(client, userdata, message):

    try:

        topic = message.topic

        payload = message.payload.decode(
            "utf-8"
        ).strip()

        parts = topic.split("/")

        if len(parts) != 3:
            print("Invalid MQTT topic:", topic)
            return

        prefix, hospital_name, message_type = parts

        if prefix != TOPIC_PREFIX:
            return

        if hospital_name not in HOSPITALS:
            print("Unknown hospital:", hospital_name)
            return

        hospital_id = HOSPITALS[hospital_name]

        received_at = (
            datetime.now()
            .astimezone()
            .isoformat(timespec="seconds")
        )

        # ==============================
        # STOCK UPDATE
        # ==============================

        if message_type == "stock":

            stock = int(payload)

            if stock < 0:
                raise ValueError(
                    "Negative stock is not allowed"
                )

            print("-----------------------------")
            print("Hospital:", hospital_name.title())
            print("Hospital ID:", hospital_id)
            print("Received stock:", stock)
            print("Received at:", received_at)

            save_stock(
                hospital_id,
                stock
            )

        # ==============================
        # HEARTBEAT UPDATE
        # ==============================

        elif message_type == "heartbeat":

            if payload != hospital_id:

                print(
                    "Invalid heartbeat payload:",
                    payload
                )

                return

            print("-----------------------------")
            print("Hospital:", hospital_name.title())
            print("Hospital ID:", hospital_id)
            print("Heartbeat received:", payload)
            print("Received at:", received_at)

            save_heartbeat(
                hospital_id
            )

        else:

            print(
                "Unknown MQTT message type:",
                message_type
            )

    except (ValueError, UnicodeDecodeError) as error:

        print(
            "Invalid MQTT message:",
            error,
            flush=True
        )

    except Exception as error:

        print(
            "Error processing MQTT message:",
            error,
            flush=True
        )


# ======================================
# START MQTT SUBSCRIBER
# ======================================

if __name__ == "__main__":

    create_database()

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2
    )

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    client.reconnect_delay_set(
        min_delay=1,
        max_delay=10
    )

    print(
        "Connecting to MQTT broker...",
        flush=True
    )

    client.connect(
        BROKER,
        PORT,
        60
    )

    client.loop_forever()