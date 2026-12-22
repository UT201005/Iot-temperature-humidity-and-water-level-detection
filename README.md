## Tech Stack

- **Backend:** Python, Flask, PySerial, SQLite3, Threading
- **Frontend:** HTML5, CSS3 (plus `templates/dashboard.html`)
- **Hardware:** Arduino (or compatible microcontroller) streaming CSV lines at 9600 baud
IOT/
├── app.py                  # Flask server, serial reader, SQLite logging
├── microgreen.db           # SQLite database (created automatically)
├── templates/
│   └── dashboard.html      # Dashboard UI template
├── static/                 # Optional CSS / JS assets
└── README.md
# Microgreen IoT Monitoring Dashboard

A real-time IoT monitoring web application for tracking microgreen growing conditions using an Arduino-connected sensor rig, a **Python (Flask)** backend, **SQLite** storage, and an **HTML/CSS** dashboard.

## Overview

The system reads comma-separated telemetry over a USB serial connection (`temperature,humidity,water_level,buzzer`), updates live in-memory state for the web UI, keeps a rolling recent history, and persists readings to `microgreen.db` for historical inspection.
