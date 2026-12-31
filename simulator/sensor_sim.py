import json
import os
import random
import time
import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = os.getenv("MQTT_TOPIC", "waste/bin/01")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(BROKER, PORT, 60)

print(f"Publishing simulated bin fill level to {BROKER}:{PORT} -> {TOPIC}")
fill_level = 20.0
while True:
    fill_level = round(fill_level + random.uniform(5.0, 18.0), 1)
    if fill_level > 100.0:
        fill_level = 15.0  # Simulate bin emptied
    payload = json.dumps({"fill_level": fill_level})
    client.publish(TOPIC, payload)
    print(f"Sent: {payload}")
    time.sleep(3)
