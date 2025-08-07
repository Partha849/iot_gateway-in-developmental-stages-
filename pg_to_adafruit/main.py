import os
import time
import json
import psycopg2
import paho.mqtt.client as mqtt

# --- Config ---
INTERVAL = int(os.getenv("PUBLISH_INTERVAL", 30))
PG_HOST = os.getenv("PG_HOST", "db")
PG_DB = os.getenv("PG_DB", "iotdata")
PG_USER = os.getenv("PG_USER", "iotuser")
PG_PASS = os.getenv("PG_PASS", "iotpass")

ADAFRUIT_IO_USERNAME = os.getenv("ADAFRUIT_IO_USERNAME")
ADAFRUIT_IO_KEY = os.getenv("ADAFRUIT_IO_KEY")
ADAFRUIT_IO_FEED = os.getenv("ADAFRUIT_IO_FEED")

MQTT_HOST = "io.adafruit.com"
MQTT_PORT = 1883
MQTT_TOPIC = f"{ADAFRUIT_IO_USERNAME}/feeds/{ADAFRUIT_IO_FEED}"

# --- MQTT Setup ---
client = mqtt.Client()
client.username_pw_set(ADAFRUIT_IO_USERNAME, ADAFRUIT_IO_KEY)
client.connect(MQTT_HOST, MQTT_PORT, 60)

def fetch_all_data_and_clear():
    try:
        conn = psycopg2.connect(
            host=PG_HOST,
            dbname=PG_DB,
            user=PG_USER,
            password=PG_PASS
        )
        cur = conn.cursor()
        cur.execute("SELECT * FROM sensor_data;")
        rows = cur.fetchall()

        if rows:
            print(f"Fetched {len(rows)} rows.")

            # Convert rows to list of lists, then to JSON string
            json_payload = json.dumps([list(row) for row in rows])
            client.publish(MQTT_TOPIC, json_payload)
            print(f"Published JSON payload: {json_payload}")

            # Clear the table
            cur.execute("DELETE FROM sensor_data;")
            conn.commit()
            print("Table sensor_data cleared.")
        else:
            print("No data to publish.")

        cur.close()
        conn.close()
    except Exception as e:
        print("Error:", e)

# --- Main Loop ---
while True:
    fetch_all_data_and_clear()
    time.sleep(INTERVAL)
