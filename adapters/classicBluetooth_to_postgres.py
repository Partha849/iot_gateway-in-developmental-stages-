import json
import os
import time
import serial
from serial.serialutil import SerialException
import psycopg2

# --- Configuration ---
DB_CONFIG = {
    "dbname": os.environ.get("DB_NAME", "iotdata"),
    "user": os.environ.get("DB_USER", "iotuser"),
    "password": os.environ.get("DB_PASSWORD", "iotpass"),
    "host": os.environ.get("DB_HOST", "192.168.184.199"),
    "port": os.environ.get("DB_PORT", "5432")
}

SERIAL_PORT = os.environ.get("BT_SERIAL_PORT", "COM3")  # Use /dev/rfcomm0 on Linux
BAUD_RATE = 115200

# --- Connect to PostgreSQL ---
try:
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    print("[INFO] Connected to PostgreSQL.")
except Exception as e:
    print(f"[FATAL] Could not connect to DB: {e}")
    exit(1)

# --- Create Tables if not exist ---
cursor.execute("""
    CREATE TABLE IF NOT EXISTS sensor_data (
        id SERIAL PRIMARY KEY,
        sensor_id TEXT NOT NULL,
        temperature REAL
    );
""")
cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id SERIAL PRIMARY KEY,
        sensor_id TEXT,
        temperature REAL
    );
""")
conn.commit()
print("[INFO] Tables ensured.")

# --- Connect to Serial Port ---
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=2)
    print(f"[INFO] Connected to Bluetooth on {SERIAL_PORT}")
except Exception as e:
    print(f"[FATAL] Failed to open serial port {SERIAL_PORT}: {e}")
    exit(1)

# --- Main Loop ---
try:
    while True:
        try:
            line = ser.readline().decode('utf-8').strip()
            if not line:
                continue

            print("[RECV]", line)

            if not line.startswith("{"):
                print(f"[SKIP] Non-JSON: {line}")
                continue

            try:
                payload = json.loads(line)
                sensor_id = payload.get("sensor_id")
                temperature = payload.get("temperature")

                if sensor_id and temperature is not None:
                    cursor.execute(
                        "INSERT INTO sensor_data (sensor_id, temperature) VALUES (%s, %s)",
                        (sensor_id, temperature)
                    )
                    conn.commit()
                    print(f"[DB] Inserted: {sensor_id}, {temperature}")

                    if temperature > 30:
                        cursor.execute(
                            "INSERT INTO alerts (sensor_id, temperature) VALUES (%s, %s)",
                            (sensor_id, temperature)
                        )
                        conn.commit()
                        print(f"[ALERT] High temp: {sensor_id} -> {temperature}")

            except json.JSONDecodeError:
                print(f"[WARN] Invalid JSON: {line}")
            except Exception as e:
                print(f"[DB ERROR] Insert failed: {e}")
                conn.rollback()

        except SerialException as ser_err:
            print(f"[ERROR] Serial error: {ser_err}")
            break

except KeyboardInterrupt:
    print("\n[INFO] Interrupted by user. Exiting cleanly.")

finally:
    try:
        ser.close()
    except:
        pass
    try:
        conn.close()
    except:
        pass
