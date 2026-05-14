import streamlit as st
import os
import requests
from math import ceil

from modules.calculations import calculate_area, calculate_volume, calculate_tons
from modules.database import (
    init_db, save_project, get_projects,
    delete_project, restore_project
)

# -----------------------------
# CONFIG
# -----------------------------
st.set_page_config(
    page_title="PREFERRED MATERIAL INC – AI",
    layout="centered"
)

init_db()

# -----------------------------
# STYLE
# -----------------------------
st.markdown("""
<style>
.big-title {
    font-size:40px;
    font-weight:bold;
    color:#00ff55;
    text-align:center;
    letter-spacing:1px;
}

.sub-title {
    text-align:center;
    color:#cccccc;
    font-size:18px;
}

.section-title {
    font-size:22px;
    font-weight:bold;
    color:#00ff55;
    margin-top:20px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# HEADER
# -----------------------------
st.markdown("<div class='big-title'>PREFERRED MATERIAL INC – AI</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-title'>Asphalt Estimation System – Field Mode</div>", unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# WEATHER SYSTEM
# -----------------------------
def get_weather():
    try:
        geo = requests.get("http://ip-api.com/json/", timeout=5).json()
        lat, lon = geo.get("lat"), geo.get("lon")
        city = geo.get("city", "Unknown")

        if lat is None or lon is None:
            return None

        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        data = requests.get(url, timeout=5).json()

        w = data["current_weather"]
        temp_c = w["temperature"]
        temp_f = temp_c * 9/5 + 32

        return {
            "city": city,
            "temp_c": temp_c,
            "temp_f": temp_f,
            "wind": w["windspeed"],
            "code": w["weathercode"]
        }
    except:
        return None

st.markdown("<div class='section-title'>🌦️ Weather Conditions</div>", unsafe_allow_html=True)

if st.button("CHECK WEATHER"):
    weather = get_weather()
    if weather:
        st.metric("Location", weather["city"])
        st.metric("Temperature (°F)", f"{weather['temp_f']:.1f}")
        st.metric("Wind Speed", f"{weather['wind']} mph")
    else:
        st.error("Weather system unavailable.")

st.markdown("---")

# -----------------------------
# PROJECT INPUT
# -----------------------------
st.markdown("<div class='section-title'>📏 Project Measurements</div>", unsafe_allow_html=True)

project_name = st.text_input("Project Name")

colA, colB, colC = st.columns(3)
with colA:
    length_ft = st.number_input("Length (ft)", min_value=0.0)
with colB:
    width_ft = st.number_input("Width (ft)", min_value=0.0)
with colC:
    depth_in = st.number_input("Depth (in)", min_value=0.0)

st.markdown("---")

# -----------------------------
# TRUCK SETTINGS
# -----------------------------
st.markdown("<div class='section-title'>🚚 Truck & Material Settings</div>", unsafe_allow_html=True)

colT1, colT2, colT3 = st.columns(3)
with colT1:
    truck_capacity = st.number_input("Truck Capacity (tons)", value=21.0)
with colT2:
    manual_trucks = st.number_input("Manual Trucks Planned", min_value=0)
with colT3:
    extra_tons = st.number_input("Extra Tons (correction)", min_value=0.0)

st.markdown("---")

# -----------------------------
# CALCULATE
# -----------------------------
area = volume = base_tons = total_tons = 0.0
ai_loads = 0

if st.button("CALCULATE"):

    if project_name.strip() == "":
        st.error("Project Name is required.")
    elif length_ft <= 0 or width_ft <= 0 or depth_in <= 0:
        st.error("All dimensions must be greater than zero.")
    else:
        area = calculate_area(length_ft, width_ft)
        volume = calculate_volume(area, depth_in)
        base_tons = calculate_tons(volume)
        total_tons = base_tons + extra_tons
        ai_loads = ceil(total_tons / truck_capacity)

        st.success("CALCULATION COMPLETE")

        # BASE RESULTS
        st.markdown("### 📊 Base Results")
        st.metric("Area", f"{area:.2f} sq ft")
        st.metric("Volume", f"{volume:.2f} cu ft")
        st.metric("Base Tons", f"{base_tons:.2f}")

        # SUMMARY
        st.markdown("### 📦 Tons & Loads Summary")
        st.metric("Extra Tons", f"{extra_tons:.2f}")
        st.metric("Total Tons (AI)", f"{total_tons:.2f}")
        st.metric("AI Required Loads", ai_loads)

        # AI DECISION ENGINE
        st.markdown("### 🧠 AI Decision Engine")

        if manual_trucks > 0:
            diff = manual_trucks - ai_loads

            if diff > 0:
                st.error(f"AI DECISION: Manual order has {diff} extra truck(s).")
            elif diff < 0:
                st.warning(f"AI DECISION: Manual order is short by {abs(diff)} truck(s).")
            else:
                st.success("AI DECISION: Manual order matches AI calculation.")
        else:
            st.info("Enter manual truck count to compare AI vs Manual.")

        # SAVE PROJECT
        save_project({
            "project_name": project_name,
            "length_ft": length_ft,
            "width_ft": width_ft,
            "depth_in": depth_in,
            "area_sqft": area,
            "volume_cuft": volume,
            "tons": total_tons
        })

# -----------------------------
# AI VISION MODE (REAL)
# -----------------------------
st.markdown("---")
st.markdown("### 📷 AI VISION MODE (CoreML/YOLO Ready)")

photo = st.camera_input("Take a photo of the project area")

if photo and project_name.strip() != "":
    st.success("AI Vision Mode: Image captured successfully.")
    st.info("This image will be used for automated measurement in the next AI release.")

    os.makedirs(os.path.join("data", "projects"), exist_ok=True)
    photo_bytes = photo.getvalue()
    safe_name = project_name.replace(" ", "_")
    photo_path = os.path.join("data", "projects", f"{safe_name}_vision.jpg")

    with open(photo_path, "wb") as f:
        f.write(photo_bytes)

    st.write("📁 Saved to:", photo_path)
elif photo and project_name.strip() == "":
    st.warning("Set a Project Name before capturing AI Vision images.")

# -----------------------------
# HISTORY + DELETE
# -----------------------------
st.markdown("---")
st.markdown("<div class='section-title'>📂 Project History</div>", unsafe_allow_html=True)

projects = get_projects(active_only=True)

if not projects:
    st.info("No projects saved.")
else:
    for p in projects:
        pid, name, L, W, D, A, V, T, _ = p
        col1, col2 = st.columns([4,1])

        with col1:
            st.write(f"🚧 **{name}** | TONS: **{T:.2f}** | L:{L} W:{W} D:{D}")

        with col2:
            if st.button("🗑️ Delete", key=f"del_{pid}"):
                delete_project(pid)
                st.warning(f"Project '{name}' moved to Trash.")
                st.experimental_rerun()

# -----------------------------
# TRASH / RECOVERY
# -----------------------------
st.markdown("---")
st.markdown("<div class='section-title'>🗑️ Trash (Recover Projects)</div>", unsafe_allow_html=True)

trash = get_projects(active_only=False, deleted_only=True)

if not trash:
    st.info("Trash is empty.")
else:
    for p in trash:
        pid, name, _, _, _, _, _, T, _ = p
        col1, col2 = st.columns([4,1])

        with col1:
            st.write(f"🗂️ {name} | TONS: {T:.2f}")

        with col2:
            if st.button("♻️ Restore", key=f"restore_{pid}"):
                restore_project(pid)
                st.success(f"Project '{name}' restored.")
                st.experimental_rerun()
