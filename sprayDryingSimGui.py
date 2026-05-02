import streamlit as st

# --- 1. The Backend Engine (From Previous Step) ---
class SprayDryerSimulator:
    def __init__(self):
        self.k_nozzle = 15.0      
        self.k_moisture = 40.0    
        self.max_yield = 95.0     
        self.moisture_limit = 5.0 
        self.degradation_temp = 180.0 

    def calculate_outputs(self, inlet_temp_c, feed_rate_ml_min, pressure_bar):
        safe_pressure = max(pressure_bar, 0.1) 
        particle_size = self.k_nozzle * (feed_rate_ml_min / (safe_pressure ** 0.5))
        residual_moisture = 0.5 + (self.k_moisture * (feed_rate_ml_min / inlet_temp_c))
        
        current_yield = self.max_yield
        warnings = []

        if residual_moisture > self.moisture_limit:
            wet_penalty = (residual_moisture - self.moisture_limit) * 8.5
            current_yield -= wet_penalty
            warnings.append("⚠️ Wet Wall Deposition (Moisture too high)")

        if inlet_temp_c > self.degradation_temp:
            thermal_penalty = (inlet_temp_c - self.degradation_temp) * 1.2
            current_yield -= thermal_penalty
            warnings.append("🔥 Thermal Degradation / Melting Risk")

        if pressure_bar < 0.5:
             warnings.append("🛑 Severe Nozzle Clogging Risk (Pressure too low)")

        current_yield = max(current_yield, 0.0)

        return {
            "particle_size_um": round(particle_size, 2),
            "residual_moisture_pct": round(residual_moisture, 2),
            "yield_pct": round(current_yield, 2),
            "status_flags": warnings if warnings else ["✅ Process Stable"]
        }

# --- 2. The Frontend UI (Streamlit) ---
st.set_page_config(page_title="Spray Drying Simulator", layout="wide")

st.title("🌪️ OSD Spray Drying Process Simulator")

st.markdown("Adjust the Critical Process Parameters (CPPs) on the left to see how they impact the Critical Quality Attributes (CQAs) of the Amorphous Solid Dispersion.")

# Initialize the simulator
simulator = SprayDryerSimulator()

# Create a sidebar for user inputs (Sliders)
st.sidebar.header("Critical Process Parameters (CPPs)")

inlet_temp = st.sidebar.slider(
    "Inlet Temperature (°C)", 
    min_value=80, max_value=250, value=120, step=5,
    help="Drying gas temperature." # Too high causes thermal degradation.
)

feed_rate = st.sidebar.slider(
    "Feed Flow Rate (mL/min)", 
    min_value=1, max_value=50, value=10, step=1,
    help="Speed at which liquid is pumped." # Too high causes wet walls.
)

pressure = st.sidebar.slider(
    "Atomization Pressure (bar)", 
    min_value=0.1, max_value=6.0, value=3.0, step=0.1,
    help="Gas pressure breaking the liquid into droplets." # Too low causes large droplets and clogging.
)

# Run the backend calculation based on slider values
results = simulator.calculate_outputs(inlet_temp, feed_rate, pressure)

# Display the results using Streamlit columns for a dashboard look
st.subheader("Critical Quality Attributes (CQAs)")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="Estimated Particle Size", value=f"{results['particle_size_um']} µm")

with col2:
    st.metric(label="Residual Moisture", value=f"{results['residual_moisture_pct']} %")

with col3:
    # Change color visually based on yield
    yield_val = results['yield_pct']
    st.metric(label="Process Yield", value=f"{yield_val} %")

# Display warnings and status flags
st.subheader("System Diagnostics")
for flag in results['status_flags']:
    if "✅" in flag:
        st.success(flag)
    elif "⚠️" in flag or "🛑" in flag or "🔥" in flag:
        st.error(flag)