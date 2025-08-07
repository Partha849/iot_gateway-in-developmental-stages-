import json
import os
import time
import psycopg2

from SX127x.LoRa import *
from SX127x.board_config import BOARD

# Setup SPI and Board
BOARD.setup()

# PostgreSQL connection
conn = psycopg2.connect(
    dbname=os.environ.get("DB_NAME", "iotdata"),
    user=os.environ.get("DB_USER", "iotuser"),
    password=os.environ.get("DB_PASSWORD", "iotpass"),
    host=os.environ.get("DB_HOST", "192.168.184.199"),
    port=os.environ.get("DB_PORT", "5432")
)
cursor = conn.cursor()

# Create necessary tables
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

# LoRa Receiver Class
class LoRaReceiver(LoRa):
    def __init__(self, verbose=False):
        super(LoRaReceiver, self).__init__(verbose)
        self.set_mode(MODE.SLEEP)
        self.set_freq(433.0)
        self.set_pa_config(pa_select=1)
        self.set_spreading_factor(7)
        self.set_bw(7)
        self.set_coding_rate(5)
        self.set_preamble(8)
        self.set_sync_word(0x12)
        self.set_rx_crc(True)
        self.set_mode(MODE.RXCONT)
        print("LoRa Receiver Ready")

    def on_rx_done(self):
        self.clear_irq_flags(RxDone=1)
        payload = self.read_payload(nocheck=True)
        message = bytes(payload).decode('utf-8', errors='ignore')
        print("Received:", message)

        try:
            data = json.loads(message)
            sensor_id = data.get("sensor_id")
            temperature = data.get("temperature")

            if sensor_id and temperature is not None:
                # Insert into sensor_data table
                cursor.execute(
                    "INSERT INTO sensor_data (sensor_id, temperature) VALUES (%s, %s)",
                    (sensor_id, temperature)
                )
                conn.commit()

                # Insert into alerts if condition met
                if temperature > 30:
                    cursor.execute(
                        "INSERT INTO alerts (sensor_id, temperature) VALUES (%s, %s)",
                        (sensor_id, temperature)
                    )
                    conn.commit()

        except Exception as e:
            print("Error processing LoRa data:", e)
            conn.rollback()

        self.set_mode(MODE.SLEEP)
        self.set_mode(MODE.RXCONT)

# Start the receiver
lora = LoRaReceiver(verbose=False)

try:
    print("Starting LoRa listener (no MQTT)...")
    while True:
        if lora.get_irq_flags()['rx_done']:
            lora.on_rx_done()
        time.sleep(0.1)

except KeyboardInterrupt:
    print("Stopping...")
    conn.close()
    BOARD.teardown()
