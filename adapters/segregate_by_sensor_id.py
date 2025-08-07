import psycopg2
import time
import re

conn = psycopg2.connect(
    dbname="iotdata",
    user="iotuser",
    password="iotpass",
    host="192.168.184.199",
    port="5432"
)
cursor = conn.cursor()

def sanitize_table_name(sensor_id):
    # Replace anything that's not a letter, digit or underscore with "_"
    return re.sub(r'\W+', '_', sensor_id)

def create_table_if_not_exists(table_name):
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            id SERIAL PRIMARY KEY,
            temperature REAL
        );
    """)

def segregate_data():
    while True:
        cursor.execute("SELECT id, sensor_id, temperature FROM sensor_data")
        rows = cursor.fetchall()

        for row in rows:
            row_id, sensor_id, temperature = row
            table_name = sanitize_table_name(sensor_id)

            create_table_if_not_exists(table_name)

            cursor.execute(
                f"INSERT INTO {table_name} (temperature) VALUES (%s)",
                (temperature,)
            )

        conn.commit()
        time.sleep(5)  # Polling interval

if __name__ == "__main__":
    segregate_data()
