import os
import sqlite3
from datetime import datetime
from typing import Optional
import joblib
import numpy as np
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="AI-Based Intelligent Underground Cable Fault Detection System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = os.path.join(os.path.dirname(__file__), "cable_data.db")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "rf_model.pkl")
RISK_LABELS = ["STABLE", "WATCH", "WARNING", "CRITICAL"]

# Initialize SQLite Database
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            si REAL NOT NULL,
            tr REAL NOT NULL,
            strain REAL NOT NULL,
            temp REAL NOT NULL,
            risk_level INTEGER NOT NULL,
            risk_label TEXT NOT NULL,
            buzzer_on INTEGER NOT NULL,
            source TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# Load trained Random Forest model if available
rf_model = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None

class SensorInput(BaseModel):
    si: float
    tr: float
    strain: float
    temp: float
    source: Optional[str] = "ESP32"

def safety_check(si: float, tr: float, strain: float) -> int:
    warn_count = 0
    max_level = 0
    for val, w1, w2, crit in [(si, 0.5, 0.7, 0.85), (tr, 0.05, 0.2, 0.5), (strain, 300, 600, 1000)]:
        if val > crit:
            max_level = max(max_level, 3)
        elif val >= w2:
            max_level = max(max_level, 2)
            warn_count += 1
        elif val >= w1:
            max_level = max(max_level, 1)
    if warn_count >= 2:
        max_level = 3
    return max_level

def predict_risk(si: float, tr: float, strain: float, temp: float) -> int:
    rule_risk = safety_check(si, tr, strain)
    if rf_model is not None:
        features = np.array([[si, tr, strain, temp]])
        ai_risk = int(rf_model.predict(features)[0])
        return max(ai_risk, rule_risk)
    return rule_risk

@app.get("/")
def root():
    return {"status": "online", "system": "AI-Based Intelligent Underground Cable Fault Detection System"}

@app.post("/api/readings")
def add_reading(data: SensorInput):
    risk_level = predict_risk(data.si, data.tr, data.strain, data.temp)
    risk_label = RISK_LABELS[risk_level]
    buzzer_on = 1 if risk_level >= 2 else 0
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO sensor_readings (timestamp, si, tr, strain, temp, risk_level, risk_label, buzzer_on, source)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (timestamp, data.si, data.tr, data.strain, data.temp, risk_level, risk_label, buzzer_on, data.source),
    )
    conn.commit()
    conn.close()

    return {
        "timestamp": timestamp,
        "risk_level": risk_level,
        "risk_label": risk_label,
        "buzzer_on": bool(buzzer_on),
    }

@app.get("/api/readings/latest")
def get_latest():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM sensor_readings ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return dict(row) if row else {}

@app.get("/api/readings/history")
def get_history(limit: int = 50):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM sensor_readings ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]
