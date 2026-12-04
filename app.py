
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------
# ZettaCloud FinOps Dashboard
# ---------------------------------

st.set_page_config(
    page_title="ZettaCloud FinOps Dashboard",
    page_icon="☁️",
    layout="wide"
)

# Dark Navy Styling
st.markdown("""
<style>
.stApp {
    background-color: #071827;
    color: #FFFFFF;
}

/* Main headings */
h1, h2, h3 {
    color: #40E0D0 !important;
}

/* Normal text */
p, label, span, div {
    color: #FFFFFF;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #102B40;
    padding: 18px;
    border-radius: 10px;
}

/* Metric labels and values */
[data-testid="stMetricLabel"] {
    color: #FFFFFF !important;
}

[data-testid="stMetricValue"] {
    color: #40E0D0 !important;
}
/* Black text for recommendations and alerts */
[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span {
    color: #000000 !important;
}

/* Light background for recommendations */
[data-testid="stAlert"] {
    background-color: #E8F4F8 !important;
}

/* Budget warning background */
[data-testid="stAlert"][kind="error"] {
    background-color: #FFE5E5 !important;
}
</style>
""", unsafe_allow_html=True)
# Dashboard Title
st.title("☁️ ZettaCloud FinOps Dashboard")
st.write("Cloud Cost Monitoring and Optimization Dashboard")
st.caption("Portfolio demonstration using simulated cloud billing data.")

st.divider()

# ---------------------------------
# Load Billing Data
# ---------------------------------

df = pd.read_csv("data/cloud_costs.csv")

df["Cost"] = pd.to_numeric(df["Cost"], errors="coerce")
df = df.dropna(subset=["Cost"])

# ---------------------------------
# Interactive Filters
# ---------------------------------

st.subheader("🔎 Dashboard Filters")

col1, col2 = st.columns(2)

with col1:
    selected_month = st.selectbox(
        "Select Month",
        ["All"] + df["Month"].drop_duplicates().tolist()
    )

with col2:
    selected_service = st.selectbox(
        "Select Service",
        ["All"] + sorted(df["Service"].unique().tolist())
    )

filtered_df = df.copy()

if selected_month != "All":
    filtered_df = filtered_df[
        filtered_df["Month"] == selected_month
    ]

if selected_service != "All":
    filtered_df = filtered_df[
        filtered_df["Service"] == selected_service
    ]

st.divider()

# ---------------------------------
# Cloud Spending Overview
# ---------------------------------

st.subheader("💰 Cloud Spending Overview")

if not filtered_df.empty:

    total_spend = filtered_df["Cost"].sum()

    highest_service = (
        filtered_df.groupby("Service")["Cost"].sum().idxmax()
    )

    average_monthly_spend = (
        filtered_df.groupby("Month")["Cost"].sum().mean()
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Cloud Spending",
        f"₹{total_spend:,.0f}"
    )

    col2.metric(
        "Highest Cost Service",
        highest_service
    )

    col3.metric(
        "Average Monthly Spending",
        f"₹{average_monthly_spend:,.0f}"
    )

else:
    st.warning("No billing data found for these filters.")

st.divider()

# ---------------------------------
# Monthly Budget Monitoring
# ---------------------------------

st.subheader("🎯 Monthly Budget Monitoring")

monthly_budget = 30000

latest_month_name = df["Month"].iloc[-1]

latest_month_spend = df[
    df["Month"] == latest_month_name
]["Cost"].sum()

remaining_budget = monthly_budget - latest_month_spend

col1, col2, col3 = st.columns(3)

col1.metric(
    "Monthly Budget",
    f"₹{monthly_budget:,.0f}"
)

col2.metric(
    "Latest Month Spending",
    f"₹{latest_month_spend:,.0f}"
)

col3.metric(
    "Budget Remaining",
    f"₹{remaining_budget:,.0f}"
)

budget_usage = latest_month_spend / monthly_budget

st.progress(min(budget_usage, 1.0))

if latest_month_spend > monthly_budget:
    st.error("Monthly budget exceeded!")
else:
    st.success(
        f"{latest_month_name}: Within the monthly budget."
    )

st.caption("Budget monitoring uses the latest month in the full dataset, regardless of filters.")

st.divider()

# ---------------------------------
# Cost by Service
# ---------------------------------

st.subheader("📊 Cloud Cost by Service")

if not filtered_df.empty:

    service_cost = (
        filtered_df.groupby("Service")["Cost"]
        .sum()
        .reset_index()
    )

    fig1 = px.bar(
        service_cost,
        x="Service",
        y="Cost",
        title="Cloud Spending by Service",
        color="Service"
    )

    st.plotly_chart(fig1, use_container_width=True)

st.divider()

# ---------------------------------
# Monthly Cloud Spending
# ---------------------------------

st.subheader("📈 Monthly Cloud Spending")

if not filtered_df.empty:

    monthly_cost = (
        filtered_df.groupby("Month", sort=False)["Cost"]
        .sum()
        .reset_index()
    )

    fig2 = px.line(
        monthly_cost,
        x="Month",
        y="Cost",
        markers=True,
        title="Monthly Cloud Spending"
    )

    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ---------------------------------
# Billing Details
# ---------------------------------

st.subheader("📋 Billing Details")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# ---------------------------------
# Download Cost Report
# ---------------------------------

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Cost Report",
    data=csv,
    file_name="zettacloud_cost_report.csv",
    mime="text/csv"
)

st.divider()

# ---------------------------------
# Cost Optimization Recommendations
# ---------------------------------

st.subheader("💡 Cost Optimization Recommendations")

recommendations = {
    "EC2": "Review instance sizes and check whether any instances are running unnecessarily.",
    "RDS": "Review database utilization and storage requirements.",
    "S3": "Check storage classes and identify old or unused data.",
    "Lambda": "Review function execution duration and invocation patterns."
}

if not filtered_df.empty:

    service_cost = (
        filtered_df.groupby("Service")["Cost"]
        .sum()
        .sort_values(ascending=False)
    )

    for service, cost in service_cost.items():

        st.markdown(f"### {service}")

        st.write(f"Total spending: ₹{cost:,.0f}")

        suggestion = recommendations.get(
            service,
            "Review this service's resource usage."
        )

        st.info("Recommendation: " + suggestion)

else:
    st.info("Select different filters to view recommendations.")

st.divider()

st.caption("© ZettaCloud | Cloud FinOps Demonstration Project")
