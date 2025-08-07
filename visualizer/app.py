import os
import psycopg2
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Database config
DB_HOST = os.getenv("DB_HOST", "192.168.184.199")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "iotdata")
DB_USER = os.getenv("DB_USER", "iotuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "iotpass")

def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

# ✅ List all sensor tables
@app.route("/iotdata", methods=["GET"])
def get_sensor_ids():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT table_name FROM information_schema.tables
            WHERE table_schema = 'public' AND table_name LIKE 'sensor_%';
        """)
        tables = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify([t[0].replace("sensor_", "") for t in tables])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ Latest reading
@app.route("/sensor/<sensor_id>/latest", methods=["GET"])
def get_latest(sensor_id):
    if not sensor_id.isalnum():
        return jsonify({"error": "Invalid ID"}), 400
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(f"SELECT temperature FROM sensor_{sensor_id} ORDER BY id DESC LIMIT 1;")
        row = cur.fetchone()
        cur.close()
        conn.close()
        return jsonify(row[0]) if row else jsonify(None), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ History for chart
@app.route("/sensor/<sensor_id>/history", methods=["GET"])
def get_history(sensor_id):
    if not sensor_id.isalnum():
        return jsonify({"error": "Invalid ID"}), 400
    try:
        limit = request.args.get("limit", 20, type=int)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(f"""
            SELECT temperature FROM sensor_{sensor_id}
            ORDER BY id DESC
            LIMIT %s;
        """, (limit,))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify([{"temperature": r[0]} for r in reversed(rows)])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ Full table for CSV download
@app.route("/sensor/<sensor_id>/all", methods=["GET"])
def get_all(sensor_id):
    if not sensor_id.isalnum():
        return jsonify({"error": "Invalid ID"}), 400
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(f"""
            SELECT temperature FROM sensor_{sensor_id}
            ORDER BY id ASC;
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify([{"temperature": r[0]} for r in rows])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ Serve index.html
@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
