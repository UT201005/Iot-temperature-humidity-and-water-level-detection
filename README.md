# Iot-temperature-humidity-and-water-level-detection
Dash board code :
<!DOCTYPE html>
<html>
<head>
    <title>Microgreens IoT Dashboard</title>

    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

    <style>
        body {
            font-family: Arial;
            background: #e8f5e9;
            text-align: center;
        }

        h1 {
            color: #2e7d32;
        }

        .container {
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
        }

        .card {
            background: white;
            width: 200px;
            margin: 10px;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 0 0 10px gray;
        }

        .value {
            font-size: 28px;
            font-weight: bold;
            color: #1b5e20;
        }

        table {
            margin: auto;
            border-collapse: collapse;
            width: 60%;
            background: white;
        }

        th, td {
            border: 1px solid black;
            padding: 8px;
        }

        th {
            background: #4caf50;
            color: white;
        }

        img {
            width: 200px;
            margin: 10px;
            border-radius: 10px;
        }

        .alert {
            font-weight: bold;
        }

        .danger { color: red; }
        .safe { color: green; }
    </style>
</head>

<body>

<h1>🌱 Microgreens IoT Dashboard</h1>

<!-- IMAGE SECTION -->
<img src="https://images.unsplash.com/photo-1461354464878-ad92f492a5a0" />
<img src="https://images.unsplash.com/photo-1615486364462-ef6363b3b1f1" />

<div class="container">

    <div class="card">
        <h3>Temperature</h3>
        <div class="value" id="temp">0</div> °C
    </div>

    <div class="card">
        <h3>Humidity</h3>
        <div class="value" id="hum">0</div> %
    </div>

    <div class="card">
        <h3>Water Level</h3>
        <div class="value" id="water">0</div>
    </div>

    <div class="card">
        <h3>Status</h3>
        <div id="status" class="alert safe">NORMAL</div>
    </div>

</div>

<!-- CHART -->
<h2>📊 Temperature vs Humidity (Live Trend)</h2>
<canvas id="chart" width="600" height="300"></canvas>

<!-- TABLE -->
<h2>📋 History (Live Data Log)</h2>
<table>
    <thead>
        <tr>
            <th>Time</th>
            <th>Temperature</th>
            <th>Humidity</th>
        </tr>
    </thead>
    <tbody id="tableBody"></tbody>
</table>

<script>
let chart;

function initChart(){
    const ctx = document.getElementById('chart').getContext('2d');

    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Temperature',
                    borderColor: 'red',
                    data: []
                },
                {
                    label: 'Humidity',
                    borderColor: 'blue',
                    data: []
                }
            ]
        }
    });
}

function updateData(){

    fetch('/data')
    .then(res => res.json())
    .then(data => {

        document.getElementById("temp").innerHTML = data.temperature;
        document.getElementById("hum").innerHTML = data.humidity;
        document.getElementById("water").innerHTML = data.water_level;

        let status = document.getElementById("status");

        if(data.buzzer == 1){
            status.innerHTML = "ALERT ⚠️";
            status.className = "alert danger";
        } else {
            status.innerHTML = "NORMAL ✅";
            status.className = "alert safe";
        }
    });

    fetch('/history')
    .then(res => res.json())
    .then(history => {

        let labels = [];
        let tempData = [];
        let humData = [];

        let table = "";

        history.forEach(item => {
            labels.push(item.time);
            tempData.push(item.temperature);
            humData.push(item.humidity);

            table += `
                <tr>
                    <td>${item.time}</td>
                    <td>${item.temperature}</td>
                    <td>${item.humidity}</td>
                </tr>
            `;
        });

        document.getElementById("tableBody").innerHTML = table;

        chart.data.labels = labels;
        chart.data.datasets[0].data = tempData;
        chart.data.datasets[1].data = humData;
        chart.update();
    });
}

initChart();
setInterval(updateData, 2000);
</script>

</body>
</html>


Python flask:

from flask import Flask, render_template, jsonify
import serial
import threading
import time
from datetime import datetime

app = Flask(__name__)

arduino = serial.Serial('COM3', 9600, timeout=1)

latest_data = {
    "temperature": 0,
    "humidity": 0,
    "water_level": 0,
    "buzzer": 0
}

# Store history for chart/table
history = []

def read_serial():
    global latest_data, history

    while True:
        try:
            line = arduino.readline().decode().strip()

            if line:
                values = line.split(",")

                if len(values) == 4:
                    temp = float(values[0])
                    hum = float(values[1])
                    water = int(values[2])
                    buzzer = int(values[3])

                    latest_data.update({
                        "temperature": temp,
                        "humidity": hum,
                        "water_level": water,
                        "buzzer": buzzer
                    })

                    # store timestamped history
                    history.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "temperature": temp,
                        "humidity": hum
                    })

                    # keep last 50 records only
                    if len(history) > 50:
                        history.pop(0)

        except:
            pass

        time.sleep(0.5)

threading.Thread(target=read_serial, daemon=True).start()


@app.route("/")
def home():
    return render_template("dashboard.html")


@app.route("/data")
def data():
    return jsonify(latest_data)


@app.route("/history")
def get_history():
    return jsonify(history)


if __name__ == "__main__":
    app.run(debug=True)
    

Arduino ide code :

#include <DHT.h>

#define DHTPIN 7
#define DHTTYPE DHT11

DHT dht(DHTPIN, DHTTYPE);

// Pins
const int waterSensorPin = A0;
const int buzzerPin = 12;

// Thresholds (adjust after testing)
int waterLowThreshold = 300;   // dry condition
int waterHighThreshold = 800;  // full condition

void setup() {
  Serial.begin(9600);

  dht.begin();

  pinMode(waterSensorPin, INPUT);
  pinMode(buzzerPin, OUTPUT);

  digitalWrite(buzzerPin, LOW);
}

void loop() {

  // ---- DHT11 Reading ----
  float humidity = dht.readHumidity();
  float temperature = dht.readTemperature();

  // Check if readings failed
  if (isnan(humidity) || isnan(temperature)) {
    Serial.println("Failed to read from DHT sensor!");
  } else {
    Serial.print("Temperature: ");
    Serial.print(temperature);
    Serial.print(" °C  |  Humidity: ");
    Serial.print(humidity);
    Serial.println(" %");
  }

  // ---- Water Level Reading ----
  int waterLevel = analogRead(waterSensorPin);

  Serial.print("Water Level: ");
  Serial.println(waterLevel);

  // ---- Buzzer Logic ----
  if (waterLevel < waterLowThreshold) {
    Serial.println("Water LOW - Pump needed (Buzzer ON)");
    digitalWrite(buzzerPin, HIGH);
  }
  else if (waterLevel > waterHighThreshold) {
    Serial.println("Water FULL - Overflow alert (Buzzer ON)");
    digitalWrite(buzzerPin, HIGH);
  }
  else {
    Serial.println("Water level OK");
    digitalWrite(buzzerPin, LOW);
  }

  Serial.println("---------------------------");
  delay(2000);
}
