from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from src.analytics import audit_and_clean_wells, build_monthly_trend, build_well_summary
from src.data_gen import generate_well_dataset

st.set_page_config(page_title="Well Production & OpEx Efficiency", layout="wide")
sns.set_theme(style="whitegrid")


@st.cache_data
def load_data():
    raw = generate_well_dataset(180, 42)
    clean, audit = audit_and_clean_wells(raw)
    return clean, audit


df, audit = load_data()
st.title("Well Production Decline, Workover & OpEx Efficiency")
st.caption("Data Analyst Portfolio Project • Oil & Gas Operations")

fields = sorted(df["field"].unique())
lifts = sorted(df["lift_method"].unique())
sel_f = st.sidebar.multiselect("Field", fields, default=fields)
sel_l = st.sidebar.multiselect("Lift Method", lifts, default=lifts)
only_anom = st.sidebar.checkbox("Only OpEx anomaly days", value=False)

sub = df[df["field"].isin(sel_f) & df["lift_method"].isin(sel_l)]
if only_anom:
    sub = sub[sub["opex_anomaly"]]
if sub.empty:
    st.warning("No rows match current filters.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Avg Oil Rate (BOPD)", f"{sub['oil_bopd'].mean():,.1f}")
c2.metric("Avg Unit OpEx ($/bbl)", f"${sub['opex_per_bbl'].mean():,.2f}")
c3.metric("Avg Water Cut (%)", f"{sub['water_cut_pct'].mean():.1f}%")
c4.metric("OpEx Anomaly Days", f"{int(sub['opex_anomaly'].sum())}")

t_ov, t1, t2, t3 = st.tabs(["Overview", "Analytics & Charts", "Data Audit", "Source Code"])

with t_ov:
    st.subheader("Problem")
    st.write(
        "Oil wells naturally lose production over time while water cut rises and workover events spike daily OpEx. "
        "Looking at raw production or total operating cost alone hides which wells or lift methods are quietly driving high unit cost ($/bbl)."
    )
    st.subheader("Solution")
    st.write(
        "This application standardizes well production logs, computes net oil rate and unit OpEx ($/bbl), flags anomalous high-cost days via IQR fences, "
        "and lets operations teams filter by field, lift method, and anomaly status."
    )
    st.subheader("Process")
    st.markdown(
        "- **1. Audit & Clean (`src/analytics.py`):** Remove duplicate rows, parse timestamps, and impute missing pressure/water-cut values using per-well medians with a global median fallback.\n"
        "- **2. Feature Engineering:** Calculate net oil production (`oil_bopd`), unit cost (`opex_per_bbl`), and IQR-based anomaly flags.\n"
        "- **3. Visualize & Rank:** Track monthly oil decline, compare unit OpEx spread by lift method, and rank wells by unit OpEx and anomaly days."
    )

with t1:
    m = build_monthly_trend(sub)
    lcol, rcol = st.columns(2)
    with lcol:
        fig, ax = plt.subplots(figsize=(6, 3.6))
        ax.plot(m["month"], m["avg_oil_bopd"], marker="o", color="#1D4ED8")
        ax.set_title("Monthly Avg Oil Rate (BOPD)")
        ax.tick_params(axis="x", rotation=25)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    with rcol:
        fig, ax = plt.subplots(figsize=(6, 3.6))
        sns.boxplot(data=sub, x="lift_method", y="opex_per_bbl", ax=ax)
        ax.set_title("Unit OpEx ($/bbl) by Lift Method")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    st.dataframe(build_well_summary(sub), use_container_width=True)

with t2:
    st.json(audit)

with t3:
    code_path = Path(__file__).resolve().parent / "src" / "analytics.py"
    st.code(code_path.read_text(encoding="utf-8"), language="python")