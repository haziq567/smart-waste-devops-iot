import json
import os
import sqlite3
import threading
from datetime import datetime
from flask import Flask, jsonify, render_template
import paho.mqtt.client as mqtt

app = Flask(__name__)

DB_PATH = os.getenv("DB_PATH", "waste_data.db")
MQTT_BROKER = os.getenv("MQTT_BROKER", "mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "waste/bin/01")
BIN_FULL_THRESHOLD = float(os.getenv("BIN_FULL_THRESHOLD", "80.0"))


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS bin_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fill_level REAL,
            status TEXT,
            timestamp TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def save_reading(fill_level):
    status = "FULL BIN ALERT" if fill_level >= BIN_FULL_THRESHOLD else "NORMAL"
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO bin_readings (fill_level, status, timestamp) VALUES (?, ?, ?)",
        (fill_level, status, ts),
    )
    conn.commit()
    conn.close()
    return {"fill_level": fill_level, "status": status, "timestamp": ts}


def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected to MQTT broker with code: {reason_code}")
    client.subscribe(MQTT_TOPIC)


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        fill_level = float(payload["fill_level"])
        record = save_reading(fill_level)
        print(f"Saved: {record}")
    except Exception as e:
        print(f"Error processing message: {e}")


def start_mqtt():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_forever()
    except Exception as e:
        print(f"MQTT connection failed: {e}")


@app.route("/")
def index():
    return render_template("index.html", threshold=BIN_FULL_THRESHOLD)


@app.route("/api/latest")
def get_latest():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT fill_level, status, timestamp FROM bin_readings ORDER BY id DESC LIMIT 1"
    )
    row = c.fetchone()
    conn.close()
    if row:
        return jsonify(
            {
                "fill_level": row[0],
                "status": row[1],
                "timestamp": row[2],
            }
        )
    return jsonify({"fill_level": 0, "status": "NO DATA", "timestamp": "-"})


@app.route("/api/history")
def get_history():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT fill_level, status, timestamp FROM bin_readings ORDER BY id DESC LIMIT 10"
    )
    rows = c.fetchall()
    conn.close()
    data = [
        {"fill_level": r[0], "status": r[1], "timestamp": r[2]}
        for r in rows
    ]
    return jsonify(data)


if __name__ == "__main__":
    init_db()
    if os.getenv("DISABLE_MQTT", "false").lower() != "true":
        t = threading.Thread(target=start_mqtt, daemon=True)
        t.start()
    app.run(host="0.0.0.0", port=5000)
