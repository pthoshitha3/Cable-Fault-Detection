from datetime import datetime
import pandas as pd
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AI-Based Intelligent Underground Cable Fault Detection System",
    layout="wide",
)
st.title("AI-Based Intelligent Underground Cable Fault Detection System")
st.caption("Underground Soil Movement Prediction — Real-Time Monitoring & AI Risk Analysis")

# Initialize cloud/offline fallback storage
if "local_readings" not in st.session_state:
    st.session_state["local_readings"] = []

def calculate_risk(si: float, tr: float, strain: float):
    warn_count = 0
    level = 0
    for val, w1, w2, crit in [(si, 0.5, 0.7, 0.85), (tr, 0.05, 0.2, 0.5), (strain, 300, 600, 1000)]:
        if val > crit:
            level = max(level, 3)
        elif val >= w2:
            level = max(level, 2)
            warn_count += 1
        elif val >= w1:
            level = max(level, 1)
    if warn_count >= 2:
        level = 3
    risk_label = ["STABLE", "WATCH", "WARNING", "CRITICAL"][level]
    buzzer_on = level >= 2
    return level, risk_label, buzzer_on

mode = st.sidebar.radio("Mode", ["Live Hardware (API)", "Simulation Mode"])
colors = {"STABLE": "green", "WATCH": "blue", "WARNING": "orange", "CRITICAL": "red"}

if mode == "Simulation Mode":
    st.sidebar.header("Simulate Sensor Input")
    si = st.sidebar.slider("Saturation Index (Si)", 0.0, 1.0, 0.40, 0.01)
    tr = st.sidebar.slider("Tilt Rate (Tr deg/h)", 0.0, 1.2, 0.02, 0.01)
    strain = st.sidebar.slider("Cable Strain (ue)", 0.0, 1600.0, 200.0, 10.0)
    temp = st.sidebar.slider("Soil Temp (C)", 15.0, 45.0, 28.0, 0.5)

    level, risk_label, buzzer_on = calculate_risk(si, tr, strain)

    if st.sidebar.button("Send Reading to Backend Database"):
        payload = {"si": si, "tr": tr, "strain": strain, "temp": temp, "source": "SIMULATOR"}
        try:
            r = requests.post(f"{API_URL}/api/readings", json=payload, timeout=2)
            r.raise_for_status()
            st.sidebar.success(f"Saved to API Database: {r.json()['risk_label']}")
        except Exception:
            # Fallback to cloud session memory if FastAPI backend is offline
            reading = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "si": si,
                "tr": tr,
                "strain": strain,
                "temp": temp,
                "risk_level": level,
                "risk_label": risk_label,
                "buzzer_on": int(buzzer_on),
                "source": "SIMULATOR (Cloud)",
            }
            st.session_state["local_readings"].append(reading)
            st.sidebar.success(f"Saved in Cloud Session: {risk_label}")

    st.markdown(f"### Current Risk Level: :{colors[risk_label]}[**{risk_label}**]")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Saturation (Si)", f"{si:.2f}")
    c2.metric("Tilt Rate", f"{tr:.2f} deg/h")
    c3.metric("Strain", f"{strain:.0f} ue")
    c4.metric("Temp", f"{temp:.1f} C")
    if buzzer_on:
        st.error("Buzzer Alert: ON — Preventive maintenance recommended!")
    else:
        st.success("Buzzer Alert: OFF — Soil condition normal.")

else:
    if st.sidebar.button("Refresh Live Data"):
        st.rerun()

    latest = {}
    history = []
    api_online = False

    try:
        latest = requests.get(f"{API_URL}/api/readings/latest", timeout=2).json()
        history = requests.get(f"{API_URL}/api/readings/history?limit=50", timeout=2).json()
        api_online = True
    except Exception:
        # Use cloud session readings when running on Streamlit Cloud without FastAPI
        history = st.session_state["local_readings"]
        latest = history[-1] if history else {}

    if not api_online:
        st.info("Running in Cloud Standalone Mode (local FastAPI backend offline). Showing readings saved in this session.")

    if not latest:
        st.info("No sensor readings yet. Switch to **Simulation Mode** → click **Send Reading to Backend Database** to add a reading.")
    else:
        risk_label = latest["risk_label"]
        st.markdown(
            f"### Current Risk Level: :{colors[risk_label]}[**{risk_label}**] "
            f"*(Last update: {latest['timestamp']} via {latest['source']})*"
        )
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Saturation (Si)", f"{latest['si']:.2f}")
        c2.metric("Tilt Rate", f"{latest['tr']:.2f} deg/h")
        c3.metric("Strain", f"{latest['strain']:.0f} ue")
        c4.metric("Temp", f"{latest['temp']:.1f} C")

        if latest["buzzer_on"]:
            st.error("Buzzer Alert: ON — Immediate inspection recommended!")
        else:
            st.success("Buzzer Alert: OFF — Soil condition normal.")

        if history:
            df = pd.DataFrame(history)
            st.subheader("Live Sensor Trends")
            t1, t2 = st.columns(2)
            with t1:
                st.line_chart(df.set_index("timestamp")[["si", "tr"]])
            with t2:
                st.line_chart(df.set_index("timestamp")[["strain", "temp"]])

            st.subheader("Recent Readings Log")
            st.dataframe(
                df.iloc[::-1][["timestamp", "source", "si", "tr", "strain", "temp", "risk_label", "buzzer_on"]],
                use_container_width=True,
            )