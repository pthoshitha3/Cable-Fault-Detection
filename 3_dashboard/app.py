import streamlit as st

st.set_page_config(page_title="AI-Based Intelligent Underground Cable Fault Detection System", layout="centered")
st.title("AI-Based Intelligent Underground Cable Fault Detection System")

st.sidebar.header("Simulate Sensor Input")
si = st.sidebar.slider("Saturation Index (Si)", 0.0, 1.0, 0.40, 0.01)
tr = st.sidebar.slider("Tilt Rate (Tr deg/h)", 0.0, 1.2, 0.02, 0.01)
strain = st.sidebar.slider("Cable Strain (ue)", 0.0, 1600.0, 200.0, 10.0)
temp = st.sidebar.slider("Soil Temp (C)", 15.0, 45.0, 28.0, 0.5)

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

labels = ["STABLE", "WATCH", "WARNING", "CRITICAL"]
colors = ["green", "blue", "orange", "red"]

st.markdown(f"### Current Risk Level: :{colors[level]}[**{labels[level]}**]")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Saturation (Si)", f"{si:.2f}")
col2.metric("Tilt Rate", f"{tr:.2f} deg/h")
col3.metric("Strain", f"{strain:.0f} ue")
col4.metric("Temp", f"{temp:.1f} C")

if level >= 2:
    st.error("Buzzer Alert: ON - Preventive maintenance recommended!")
else:
    st.success("Buzzer Alert: OFF - Soil condition normal.")
