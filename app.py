import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Top25 Queries Scatter", layout="wide")

# ---- Load data
CSV_PATH = "top25_queries_cluster.csv"  # if same folder as app.py
df = pd.read_csv(CSV_PATH)

# Ensure types
df["cluster"] = df["cluster"].astype(int)

# ✅ Rename clusters into business-friendly labels
# (Based on your dataset behavior: 0 is mostly near-zero; 1 is the highest value)
CLUSTER_LABEL_MAP = {
    0: "Sleeper",
    3: "Opportunity",
    2: "Dragger",
    1: "Driver",
}

# Apply mapping (fallback to raw cluster if new/unexpected cluster appears)
df["cluster_label"] = df["cluster"].map(CLUSTER_LABEL_MAP).fillna(df["cluster"].astype(str))

# Keep stable ordering in legend + filter
cluster_order = ["Driver", "Opportunity", "Dragger", "Sleeper"]

# ✅ Compute GLOBAL axis max (so chart scale never changes)
x_max = float(df["total_predicted_leads"].max()) + 2
y_max = float(df["total_predicted_sessions"].max()) + 2

# Optional padding so points aren't stuck on border
x_pad = x_max * 0.05 if x_max > 0 else 1.0
y_pad = y_max * 0.05 if y_max > 0 else 1.0

# ✅ Start x-axis from -1 to make zeros more visible
x_range = [-1, x_max + x_pad]
y_range = [-1, y_max + y_pad]

# ---- UI filters
st.title("Top 25 Queries — Predicted Leads vs Sessions (Clustered)")

col1, col2 = st.columns(2)

with col1:
    month = st.selectbox(
        "Select Month",
        ["All"] + sorted(df["month_year"].dropna().unique().tolist())
    )

with col2:
    clean_path = st.selectbox(
        "Select Outlet (clean_path)",
        ["All"] + sorted(df["clean_path"].dropna().unique().tolist())
    )

# ✅ New filter: cluster_label
cluster_filter = st.multiselect(
    "Select Cluster Category (cluster_label)",
    options=cluster_order,
    default=cluster_order
)

filtered = df.copy()
if month != "All":
    filtered = filtered[filtered["month_year"] == month]
if clean_path != "All":
    filtered = filtered[filtered["clean_path"] == clean_path]

# Apply cluster filter
if cluster_filter:
    filtered = filtered[filtered["cluster_label"].isin(cluster_filter)]
else:
    # if user clears all selections, show empty result instead of all
    filtered = filtered.iloc[0:0]

# ---- Visualization options
st.subheader("Visualization Options")

opt1, opt2, opt3 = st.columns([1, 1, 1])

with opt1:
    show_labels = st.checkbox("Show query labels on points", value=False)

with opt2:
    truncate_labels = st.checkbox("Truncate labels (recommended)", value=True)

# ✅ Reset zoom button (forces re-render)
if "chart_reset_counter" not in st.session_state:
    st.session_state.chart_reset_counter = 0

with opt3:
    if st.button("Reset Zoom"):
        st.session_state.chart_reset_counter += 1

plot_df = filtered.copy()
if truncate_labels:
    plot_df["query_label"] = plot_df["query"].astype(str).str.slice(0, 25) + "..."
else:
    plot_df["query_label"] = plot_df["query"].astype(str)

# ---- Plot
fig = px.scatter(
    plot_df,
    x="total_predicted_leads",
    y="total_predicted_sessions",
    color="cluster_label",
    category_orders={"cluster_label": cluster_order},
    text="query_label" if show_labels else None,
    hover_data=["query", "clean_path", "month_year", "combined_score"],
    title="Scatter: Predicted Leads (X) vs Predicted Sessions (Y)",
    range_x=x_range,
    range_y=y_range
)

fig.update_traces(marker=dict(size=10, opacity=0.75))

if show_labels:
    fig.update_traces(textposition="top center")

fig.update_layout(template="plotly_white")

# ✅ key changes when reset is clicked -> chart re-renders with fixed global range
st.plotly_chart(
    fig,
    use_container_width=True,
    key=f"scatter_{st.session_state.chart_reset_counter}"
)

# ---- Optional: show table
with st.expander("Show filtered data"):
    st.dataframe(filtered, use_container_width=True)
