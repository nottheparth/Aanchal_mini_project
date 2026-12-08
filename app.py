
import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from CoolProp.CoolProp import PropsSI

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Rankine Cycle Analyzer",
    page_icon="⚙️",
    layout="wide"
)

# =====================================================
# APPLICATION HEADER
# =====================================================

st.title("Rankine Cycle Efficiency Analyzer")

st.subheader(
    "Evaluate efficiency gains as condenser pressure decreases"
)


# STUDENT DETAILS
st.write("### Student Details")

st.write("**1. PATIL AANCHAL PARMESHWAR**")
st.write("Enrollment No: 250280102093")

st.write("**2. PATEL PURAB HITESHKUMAR**")
st.write("Enrollment No: 250280102089")

st.write("**3. PATEL SOHAM PRAVINKUMAR**")
st.write("Enrollment No: 250280102091")

st.write("**4. PATEL VANSH HIRENBHAI**")
st.write("Enrollment No: 250280102092")

st.write("**Group:** G21")
st.write("**Division:** 3CA1")

st.write("### helloooooooooooo aanchal yooooooooooooooooooooooooooooooooooooooosjdcvbdvjsdbvjdvbjvbkjvbkjvskjvbkjvbkj")
st.divider()

st.markdown(
    "An Engineering Thermodynamics Micro Project "
    "based on the Ideal Rankine Power Cycle."
)

st.divider()

# =====================================================
# SIDEBAR INPUTS
# =====================================================

st.sidebar.header("Operating Parameters")

P_boiler_MPa = st.sidebar.number_input(
    "Boiler Pressure (MPa)",
    min_value=0.1,
    max_value=22.0,
    value=10.0,
    step=0.5
)

T_turbine_C = st.sidebar.number_input(
    "Turbine Inlet Temperature (°C)",
    min_value=100.0,
    max_value=800.0,
    value=500.0,
    step=10.0
)

P_cond_min = st.sidebar.number_input(
    "Minimum Condenser Pressure (kPa)",
    min_value=1.0,
    max_value=100.0,
    value=5.0
)

P_cond_max = st.sidebar.number_input(
    "Maximum Condenser Pressure (kPa)",
    min_value=2.0,
    max_value=200.0,
    value=20.0
)

number_of_points = st.sidebar.slider(
    "Simulation Points",
    min_value=10,
    max_value=100,
    value=40
)

P_cond_base = st.sidebar.number_input(
    "Base Condenser Pressure (kPa)",
    min_value=1.0,
    max_value=200.0,
    value=10.0
)

# =====================================================
# VALIDATION
# =====================================================

P_boiler = P_boiler_MPa * 1e6
T_turbine = T_turbine_C + 273.15

if P_cond_min >= P_cond_max:
    st.error("Minimum condenser pressure must be lower than maximum pressure.")
    st.stop()

if P_cond_max * 1000 >= P_boiler:
    st.error("Condenser pressure must be below boiler pressure.")
    st.stop()

if not P_cond_min <= P_cond_base <= P_cond_max:
    st.error("Base condenser pressure must be within the simulation range.")
    st.stop()

try:
    T_sat = PropsSI("T", "P", P_boiler, "Q", 0, "Water")

    if T_turbine <= T_sat:
        st.error("Turbine inlet temperature must exceed boiler saturation temperature.")
        st.stop()

except Exception as e:
    st.error(f"Input validation error: {e}")
    st.stop()

# =====================================================
# RANKINE CYCLE CALCULATION FUNCTION
# =====================================================

def calculate_rankine(P_cond_kPa):

    P_cond = P_cond_kPa * 1000

    # STATE 1: CONDENSER OUTLET
    h1 = PropsSI("Hmass", "P", P_cond, "Q", 0, "Water")
    s1 = PropsSI("Smass", "P", P_cond, "Q", 0, "Water")
    T1 = PropsSI("T", "P", P_cond, "Q", 0, "Water")

    # STATE 2: PUMP OUTLET
    h2 = PropsSI(
        "Hmass", "P", P_boiler,
        "Smass", s1, "Water"
    )

    s2 = s1

    T2 = PropsSI(
        "T", "P", P_boiler,
        "Hmass", h2, "Water"
    )

    # STATE 3: TURBINE INLET
    h3 = PropsSI(
        "Hmass", "P", P_boiler,
        "T", T_turbine, "Water"
    )

    s3 = PropsSI(
        "Smass", "P", P_boiler,
        "T", T_turbine, "Water"
    )

    T3 = T_turbine

    # STATE 4: TURBINE OUTLET
    h4 = PropsSI(
        "Hmass", "P", P_cond,
        "Smass", s3, "Water"
    )

    s4 = s3

    T4 = PropsSI(
        "T", "P", P_cond,
        "Hmass", h4, "Water"
    )

    # STEAM QUALITY
    x4 = PropsSI(
        "Q", "P", P_cond,
        "Smass", s3, "Water"
    )

    if not (0 <= x4 <= 1):
        x4 = np.nan

    # ENERGY CALCULATIONS
    W_pump = h2 - h1
    W_turbine = h3 - h4
    W_net = W_turbine - W_pump

    Q_in = h3 - h2
    Q_out = h4 - h1

    efficiency = (W_net / Q_in) * 100

    back_work_ratio = W_pump / W_turbine

    energy_error = Q_in - Q_out - W_net

    return {
        "P_cond_kPa": P_cond_kPa,
        "h1": h1 / 1000,
        "h2": h2 / 1000,
        "h3": h3 / 1000,
        "h4": h4 / 1000,
        "s1": s1 / 1000,
        "s2": s2 / 1000,
        "s3": s3 / 1000,
        "s4": s4 / 1000,
        "T1_C": T1 - 273.15,
        "T2_C": T2 - 273.15,
        "T3_C": T3 - 273.15,
        "T4_C": T4 - 273.15,
        "W_pump": W_pump / 1000,
        "W_turbine": W_turbine / 1000,
        "W_net": W_net / 1000,
        "Q_in": Q_in / 1000,
        "Q_out": Q_out / 1000,
        "Efficiency": efficiency,
        "Back_work_ratio": back_work_ratio,
        "Turbine_outlet_quality": x4,
        "Energy_balance_error": energy_error / 1000
    }

# =====================================================
# CALCULATE RESULTS
# =====================================================

try:

    pressure_values = np.linspace(
        P_cond_min,
        P_cond_max,
        number_of_points
    )

    results = [
        calculate_rankine(p)
        for p in pressure_values
    ]

    df = pd.DataFrame(results)

    base_results = calculate_rankine(P_cond_base)

except Exception as e:
    st.error(f"Calculation failed: {e}")
    st.stop()

reference_efficiency = df["Efficiency"].iloc[-1]

df["Efficiency_Gain_pp"] = (
    df["Efficiency"] - reference_efficiency
)

df["Efficiency_Gain_percent"] = (
    df["Efficiency_Gain_pp"] /
    reference_efficiency * 100
)

# =====================================================
# PERFORMANCE METRICS
# =====================================================

st.header("Cycle Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Thermal Efficiency",
    f"{base_results['Efficiency']:.3f} %"
)

col2.metric(
    "Turbine Work",
    f"{base_results['W_turbine']:.2f} kJ/kg"
)

col3.metric(
    "Net Work",
    f"{base_results['W_net']:.2f} kJ/kg"
)

col4.metric(
    "Pump Work",
    f"{base_results['W_pump']:.2f} kJ/kg"
)

st.divider()

# =====================================================
# EFFICIENCY GRAPH
# =====================================================

st.header("Thermal Efficiency vs Condenser Pressure")

fig, ax = plt.subplots(figsize=(10, 5))

ax.plot(
    df["P_cond_kPa"],
    df["Efficiency"],
    marker="o",
    linewidth=2
)

ax.set_xlabel("Condenser Pressure (kPa)")
ax.set_ylabel("Thermal Efficiency (%)")

ax.set_title("Rankine Cycle Efficiency Analysis")

ax.invert_xaxis()
ax.grid(True, linestyle="--", alpha=0.5)

st.pyplot(fig)
plt.close(fig)

# =====================================================
# EFFICIENCY GAIN GRAPH
# =====================================================

st.header("Efficiency Gain Analysis")

fig2, ax2 = plt.subplots(figsize=(10, 5))

ax2.plot(
    df["P_cond_kPa"],
    df["Efficiency_Gain_pp"],
    marker="s",
    linewidth=2
)

ax2.set_xlabel("Condenser Pressure (kPa)")
ax2.set_ylabel("Efficiency Gain (Percentage Points)")

ax2.set_title("Efficiency Improvement with Reduced Pressure")

ax2.invert_xaxis()
ax2.grid(True, linestyle="--", alpha=0.5)

st.pyplot(fig2)
plt.close(fig2)

# =====================================================
# WORK COMPARISON GRAPH
# =====================================================

st.header("Work Output Analysis")

fig3, ax3 = plt.subplots(figsize=(10, 5))

ax3.plot(
    df["P_cond_kPa"],
    df["W_turbine"],
    label="Turbine Work"
)

ax3.plot(
    df["P_cond_kPa"],
    df["W_net"],
    label="Net Work"
)

ax3.set_xlabel("Condenser Pressure (kPa)")
ax3.set_ylabel("Work (kJ/kg)")

ax3.set_title("Work Output vs Condenser Pressure")

ax3.legend()
ax3.invert_xaxis()
ax3.grid(True, linestyle="--", alpha=0.5)

st.pyplot(fig3)
plt.close(fig3)

# =====================================================
# THERMODYNAMIC STATE TABLE
# =====================================================

st.header("Thermodynamic State Properties")

state_table = pd.DataFrame({
    "State": [
        "1 - Condenser Outlet",
        "2 - Pump Outlet",
        "3 - Turbine Inlet",
        "4 - Turbine Outlet"
    ],

    "Pressure (MPa)": [
        P_cond_base / 1000,
        P_boiler_MPa,
        P_boiler_MPa,
        P_cond_base / 1000
    ],

    "Temperature (°C)": [
        base_results["T1_C"],
        base_results["T2_C"],
        base_results["T3_C"],
        base_results["T4_C"]
    ],

    "Enthalpy (kJ/kg)": [
        base_results["h1"],
        base_results["h2"],
        base_results["h3"],
        base_results["h4"]
    ],

    "Entropy (kJ/kg K)": [
        base_results["s1"],
        base_results["s2"],
        base_results["s3"],
        base_results["s4"]
    ],

    "Steam Quality": [
        0,
        np.nan,
        np.nan,
        base_results["Turbine_outlet_quality"]
    ]
})

st.dataframe(
    state_table.round(4),
    use_container_width=True,
    hide_index=True
)

# =====================================================
# SIMULATION DATA
# =====================================================

st.header("Simulation Results")

st.dataframe(
    df.round(4),
    use_container_width=True,
    hide_index=True
)

# =====================================================
# ENGINEERING OBSERVATIONS
# =====================================================

st.header("Engineering Observations")

lowest = df.iloc[0]
highest = df.iloc[-1]

efficiency_gain = (
    lowest["Efficiency"] - highest["Efficiency"]
)

relative_gain = (
    efficiency_gain / highest["Efficiency"] * 100
)

st.write(
    f"""
    1. Reducing condenser pressure increases thermal efficiency.

    2. Turbine work generally increases as condenser pressure decreases.

    3. Lower condenser pressure improves net work output.

    4. Efficiency gain across the selected pressure range is
    **{efficiency_gain:.3f} percentage points**.

    5. Relative efficiency improvement is
    **{relative_gain:.3f}%**.
    """
)

quality = df["Turbine_outlet_quality"].dropna()

if not quality.empty:
    st.write(
        f"6. Minimum turbine outlet steam quality: "
        f"**{quality.min():.4f}**"
    )

    if quality.min() < 0.88:
        st.warning(
            "Low turbine outlet steam quality indicates "
            "high moisture content. Practical turbine "
            "operation requires consideration."
        )

# =====================================================
# ENERGY BALANCE VALIDATION
# =====================================================

st.header("Energy Balance Validation")

max_error = df["Energy_balance_error"].abs().max()

st.write(
    f"Maximum energy balance error: "
    f"**{max_error:.10f} kJ/kg**"
)

if max_error < 1e-6:
    st.success("Energy balance validation passed.")
else:
    st.warning("Check the energy balance calculations.")

# =====================================================
# DOWNLOAD RESULTS
# =====================================================

st.header("Download Results")

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Simulation Results (CSV)",
    data=csv,
    file_name="Rankine_Cycle_Results.csv",
    mime="text/csv"
)

# =====================================================
# PROJECT INFORMATION
# =====================================================

with st.expander("Project Information and Assumptions"):

    st.markdown("""
    **Project:** Rankine Cycle Efficiency Analyzer

    **Subject:** Engineering Thermodynamics

    **Working Fluid:** Water / Steam

    **Cycle:** Ideal Rankine Cycle

    **Assumptions:**

    - Isentropic pump process.
    - Isentropic turbine process.
    - Constant-pressure boiler process.
    - Constant-pressure condenser process.
    - Steady-state operation.
    - Negligible kinetic and potential energy changes.
    - No pressure losses in connecting pipes.

    **Software:** Python, Streamlit and CoolProp.
    """)

st.divider()

st.caption(
    "Rankine Cycle Analyzer | Engineering Thermodynamics Micro Project"
)
