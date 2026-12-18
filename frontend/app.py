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

mode = st.sidebar.radio("Mode", ["Live Hardware (API)", "Simulation Mode"])

colors = {"STABLE": "green", "WATCH": "blue", "WARNING": "orange", "CRITICAL": "red"}

if mode == "Simulation Mode":
    st.sidebar.header("Simulate Sensor Input")
    si = st.sidebar.slider("Saturation Index (Si)", 0.0, 1.0, 0.40, 0.01)
    tr = st.sidebar.slider("Tilt Rate (Tr deg/h)", 0.0, 1.2, 0.02, 0.01)
    strain = st.sidebar.slider("Cable Strain (ue)", 0.0, 1600.0, 200.0, 10.0)
    temp = st.sidebar.slider("Soil Temp (C)", 15.0, 45.0, 28.0, 0.5)

    if st.sidebar.button("Send Reading to Backend Database"):
        try:
            r = requests.post(
                f"{API_URL}/api/readings",
                json={"si": si, "tr": tr, "strain": strain, "temp": temp, "source": "SIMULATOR"},
                timeout=3,
            )
            st.sidebar.success(f"Saved: {r.json()['risk_label']}")
        except Exception as e:
            st.sidebar.error(f"Backend offline: {e}")

    # Local preview calculation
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

    try:
        latest = requests.get(f"{API_URL}/api/readings/latest", timeout=3).json()
        history = requests.get(f"{API_URL}/api/readings/history?limit=50", timeout=3).json()
    except Exception:
        st.warning("Cannot connect to Backend API. Start it with: `uvicorn backend.api:app --reload`")
        st.stop()

    if not latest:
        st.info("Backend is online! No sensor readings yet. Send data from ESP32 or use Simulation Mode → 'Send Reading to Backend Database'.")
    else:
        risk_label = latest["risk_label"]
        st.markdown(f"### Current Risk Level: :{colors[risk_label]}[**{risk_label}**] *(Last update: {latest['timestamp']} via {latest['source']})*")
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
            st.dataframe(df.iloc[::-1][["timestamp", "source", "si", "tr", "strain", "temp", "risk_label", "buzzer_on"]], use_container_width=True)
