# import json
# import psycopg2
# import paho.mqtt.client as mqtt
# import os

# # PostgreSQL connection
# # Read DB config from environment variables
# conn = psycopg2.connect(
#     dbname=os.environ.get("DB_NAME", "iotdata"),
#     user=os.environ.get("DB_USER", "iotuser"),
#     password=os.environ.get("DB_PASSWORD", "iotpass"),
#     host=os.environ.get("DB_HOST", "192.168.152.199"),
#     port=os.environ.get("DB_PORT", "5432")
# )

# cursor = conn.cursor()

# # Ensure table exists
# cursor.execute("""
#     CREATE TABLE IF NOT EXISTS sensor_data (
#         id SERIAL PRIMARY KEY,
#         device_id TEXT NOT NULL,
#         temperature REAL,
#         humidity REAL,
#         timestamp TIMESTAMPTZ
#     );
# """)
# conn.commit()

# # MQTT callbacks
# def on_connect(client, userdata, flags, rc):
#     print("Connected to MQTT broker with result code", rc)
#     client.subscribe("sensors/#")

# def on_message(client, userdata, msg):
#     try:
#         payload = json.loads(msg.payload.decode())
#         print(f"Received on {msg.topic}: {payload}")

#         cursor.execute("""
#             INSERT INTO sensor_data (device_id, temperature, humidity, timestamp)
#             VALUES (%s, %s, %s, %s)
#         """, (
#             payload.get("device_id"),
#             payload.get("temperature"),
#             payload.get("humidity"),
#             payload.get("timestamp")
#         ))
#         conn.commit()
#     except Exception as e:
#         print("Error handling message:", e)

# # Setup MQTT client
# client = mqtt.Client()
# client.on_connect = on_connect
# client.on_message = on_message

# client.connect("mqtt-broker", 1883)
# client.loop_forever()

import json
import psycopg2
import paho.mqtt.client as mqtt
import os

# PostgreSQL connection
conn = psycopg2.connect(
    dbname=os.environ.get("DB_NAME", "iotdata"),
    user=os.environ.get("DB_USER", "iotuser"),
    password=os.environ.get("DB_PASSWORD", "iotpass"),
    host=os.environ.get("DB_HOST", "192.168.184.199"),
    port=os.environ.get("DB_PORT", "5432")
)

cursor = conn.cursor()

# Create unified staging table with sensor_id
cursor.execute("""
    CREATE TABLE IF NOT EXISTS sensor_data (
        id SERIAL PRIMARY KEY,
        sensor_id TEXT NOT NULL,
        temperature REAL
    );
""")

# Alerts table (optional)
cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id SERIAL PRIMARY KEY,
        sensor_id TEXT,
        temperature REAL
    );
""")
conn.commit()

# MQTT callbacks
def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT broker with result code", rc)
    client.subscribe("sensors/#")

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        print(f"Received on {msg.topic}: {payload}")

        sensor_id = payload.get("sensor_id")
        temperature = payload.get("temperature")

        if sensor_id and temperature is not None:
            cursor.execute(
                "INSERT INTO sensor_data (sensor_id, temperature) VALUES (%s, %s)",
                (sensor_id, temperature)
            )
            conn.commit()

            if temperature > 30:
                cursor.execute(
                    "INSERT INTO alerts (sensor_id, temperature) VALUES (%s, %s)",
                    (sensor_id, temperature)
                )
                conn.commit()

    except Exception as e:
        print("Error handling message:", e)
        conn.rollback()

# Setup MQTT client
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect("mqtt-broker", 1883)
client.loop_forever()
# import json
# import psycopg2
# import paho.mqtt.client as mqtt
# import os

# # Load credentials strictly from environment variables
# DB_NAME = "iotdata"
# DB_USER = os.environ["DB_USER"]
# DB_PASSWORD = os.environ["DB_PASS"]
# DB_HOST = os.environ["GATEWAY_HOST_IP"]
# DB_PORT = os.environ.get("DB_PORT", "5432")
# MQTT_BROKER = os.environ["MQTT_BROKER"]
# MQTT_PORT = int(os.environ.get("MQTT_PORT", 1883))

# # PostgreSQL connection
# conn = psycopg2.connect(
#     dbname=DB_NAME,
#     user=DB_USER,
#     password=DB_PASSWORD,
#     host=DB_HOST,
#     port=DB_PORT
# )

# cursor = conn.cursor()

# # Create unified staging table with sensor_id
# cursor.execute("""
#     CREATE TABLE IF NOT EXISTS sensor_data (
#         id SERIAL PRIMARY KEY,
#         sensor_id TEXT NOT NULL,
#         temperature REAL
#     );
# """)

# # Alerts table (optional)
# cursor.execute("""
#     CREATE TABLE IF NOT EXISTS alerts (
#         id SERIAL PRIMARY KEY,
#         sensor_id TEXT,
#         temperature REAL
#     );
# """)
# conn.commit()

# # MQTT callbacks
# def on_connect(client, userdata, flags, rc):
#     print("Connected to MQTT broker with result code", rc)
#     client.subscribe("sensors/#")

# def on_message(client, userdata, msg):
#     try:
#         payload = json.loads(msg.payload.decode())
#         print(f"Received on {msg.topic}: {payload}")

#         sensor_id = payload.get("sensor_id")
#         temperature = payload.get("temperature")

#         if sensor_id and temperature is not None:
#             cursor.execute(
#                 "INSERT INTO sensor_data (sensor_id, temperature) VALUES (%s, %s)",
#                 (sensor_id, temperature)
#             )
#             conn.commit()

#             if temperature > 30:
#                 cursor.execute(
#                     "INSERT INTO alerts (sensor_id, temperature) VALUES (%s, %s)",
#                     (sensor_id, temperature)
#                 )
#                 conn.commit()

#     except Exception as e:
#         print("Error handling message:", e)
#         conn.rollback()

# # Setup MQTT client
# client = mqtt.Client()
# client.on_connect = on_connect
# client.on_message = on_message

# client.connect(MQTT_BROKER, MQTT_PORT)
# client.loop_forever()
