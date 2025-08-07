# from flask import Flask, jsonify
# from flask_cors import CORS
# import psycopg2
# from psycopg2.extras import RealDictCursor
# import paho.mqtt.client as mqtt

# app = Flask(__name__)
# CORS(app)

# # PostgreSQL configuration with port 5432
# DB_CONFIG = {
#     'host': '192.168.243.199',
#     'port': 5432,
#     'database': 'iotdata',
#     'user': 'iotuser',
#     'password': 'iotpass'
# }

# # MQTT broker config (Your phone's IP where Mosquitto is running)
# MQTT_BROKER_IP = '192.168.243.216'  # Replace with your actual phone IP
# MQTT_PORT = 1883
# MQTT_TOPIC_TEMPLATE = 'sensor/{sensor_id}/temperature'

# @app.route('/iotdata', methods=['GET'])
# def get_sensor_ids():
#     try:
#         conn = psycopg2.connect(**DB_CONFIG)
#         cur = conn.cursor()
#         cur.execute("""
#             SELECT DISTINCT table_name 
#             FROM information_schema.tables 
#             WHERE table_schema='public' 
#             AND table_name LIKE 'sensor_%';
#         """)
#         tables = cur.fetchall()
#         sensor_ids = [t[0].replace('sensor_', '') for t in tables]
#         cur.close()
#         conn.close()
#         return jsonify(sensor_ids)
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/sensor/<sensor_id>/latest', methods=['GET'])
# def get_latest_temperature(sensor_id):
#     try:
#         conn = psycopg2.connect(**DB_CONFIG)
#         cur = conn.cursor()
#         cur.execute(f"""
#             SELECT temperature 
#             FROM sensor_{sensor_id} 
#             ORDER BY timestamp DESC 
#             LIMIT 1;
#         """)
#         row = cur.fetchone()
#         cur.close()
#         conn.close()

#         if row:
#             temperature = row[0]
#             publish_to_mqtt(sensor_id, temperature)
#             return jsonify([temperature])
#         else:
#             return jsonify([]), 404
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# def publish_to_mqtt(sensor_id, temperature):
#     try:
#         client = mqtt.Client()
#         client.connect(MQTT_BROKER_IP, MQTT_PORT, 60)
#         topic = MQTT_TOPIC_TEMPLATE.format(sensor_id=sensor_id)
#         payload = str(temperature)
#         client.publish(topic, payload)
#         client.disconnect()
#     except Exception as e:
#         print(f"MQTT publish error: {e}")

# if __name__ == '__main__':
#     app.run(debug=True, host='0.0.0.0', port=5001)
from flask import Flask, jsonify
from flask_cors import CORS
import psycopg2

app = Flask(__name__)
CORS(app)

# PostgreSQL configuration
DB_CONFIG = {
    'host': '192.168.184.199',
    'port': 5432,
    'database': 'iotdata',
    'user': 'iotuser',
    'password': 'iotpass'
}

@app.route('/iotdata', methods=['GET'])
def get_sensor_ids():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("""
            SELECT DISTINCT table_name 
            FROM information_schema.tables 
            WHERE table_schema='public' 
            AND table_name LIKE 'sensor_%';
        """)
        tables = cur.fetchall()
        sensor_ids = [t[0].replace('sensor_', '') for t in tables]
        cur.close()
        conn.close()
        return jsonify(sensor_ids)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/sensor/<sensor_id>/latest', methods=['GET'])
def get_latest_temperature(sensor_id):
    if not sensor_id.isalnum():
        return jsonify({'error': 'Invalid sensor ID'}), 400
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute(f"""
            SELECT temperature 
            FROM sensor_{sensor_id} 
            ORDER BY id DESC 
            LIMIT 1;
        """)
        row = cur.fetchone()
        cur.close()
        conn.close()

        if row:
            return jsonify(row[0])  # return the float value directly
        else:
            return jsonify(None), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
