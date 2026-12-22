from flask import Flask, render_template, jsonify
import serial
import serial.tools.list_ports
import threading
import time
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

SERIAL_PORT = os.getenv("ARDUINO_PORT", "COM3")
BAUD_RATE = 9600
DB_PATH = "microgreen.db"

latest_data = {
    "temperature": 0,
    "humidity": 0,
    "water_level": 0,
    "buzzer": 0
}

history = []
state_lock = threading.Lock()


def init_db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time TEXT,
            temperature REAL,
            humidity REAL,
            water_level INTEGER,
            buzzer INTEGER
        )
    """)
    conn.commit()
    conn.close()


def open_serial(port, baudrate):
    return serial.Serial(port, baudrate, timeout=1)


def read_serial():
    global latest_data, history
    ser = None

    while True:
        if ser is None or not ser.is_open:
            try:
                ser = open_serial(SERIAL_PORT, BAUD_RATE)
                print(f"Connected to {SERIAL_PORT} at {BAUD_RATE} baud.")
            except serial.SerialException as e:
                available = [p.device for p in serial.tools.list_ports.comports()]
                print(f"Waiting for {SERIAL_PORT} ({e}). Detected ports: {available}")
                time.sleep(2)
                continue

        try:
            raw = ser.readline()
            if not raw:
                continue

            line = raw.decode("utf-8", errors="replace").strip()
            values = line.split(",")

            if len(values) == 4:
                temp = float(values[0])
                hum = float(values[1])
                water = int(float(values[2]))
                buzzer = int(float(values[3]))

                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                clock_str = datetime.now().strftime("%H:%M:%S")

                with state_lock:
                    latest_data = {
                        "temperature": temp,
                        "humidity": hum,
                        "water_level": water,
                        "buzzer": buzzer
                    }
                    history.append({
                        "time": clock_str,
                        "temperature": temp,
                        "humidity": hum,
                        "water_level": water,
                        "buzzer": buzzer
                    })
                    if len(history) > 50:
                        history.pop(0)

                conn = sqlite3.connect(DB_PATH, timeout=10)
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO sensor_data
                    (time, temperature, humidity, water_level, buzzer)
                    VALUES (?, ?, ?, ?, ?)
                """, (now_str, temp, hum, water, buzzer))
                conn.commit()
                conn.close()

        except serial.SerialException as e:
            print("Serial disconnected:", e)
            try:
                ser.close()
            except Exception:
                pass
            ser = None
            time.sleep(2)
        except Exception as e:
            print("Error:", e)
            time.sleep(0.5)


@app.route("/")
def home():
    return render_template("dashboard.html")


@app.route("/data")
def data():
    with state_lock:
        return jsonify(latest_data)


@app.route("/history")
def get_history():
    with state_lock:
        return jsonify(history)


@app.route("/database")
def database():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT time, temperature, humidity, water_level, buzzer
        FROM sensor_data
        ORDER BY id DESC
        LIMIT 100
    """)
    rows = cursor.fetchall()
    conn.close()

    return jsonify([
        {
            "time": row[0],
            "temperature": row[1],
            "humidity": row[2],
            "water_level": row[3],
            "buzzer": row[4]
        }
        for row in rows
    ])


if __name__ == "__main__":
    init_db()
    # Avoid starting two serial threads when Werkzeug reloader is active
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true" or not app.debug:
        threading.Thread(target=read_serial, daemon=True).start()
    app.run(debug=True)
