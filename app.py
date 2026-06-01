import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from db_connect import get_engine

st.set_page_config(
    page_title="E-Commerce Sales Intelligence",
    page_icon="🛒",
    layout="wide"
)

engine = get_engine()

@st.cache_data
def load_orders():
    df = pd.read_sql("""
        SELECT o.order_id, o.order_date, o.amount, o.status, o.quantity,
               c.name AS customer, c.region,
               p.name AS product, p.category
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN products p ON o.product_id = p.product_id
    """, engine)
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df

@st.cache_data
def load_forecast():
    return pd.read_csv("data/sales_forecast.csv", parse_dates=["ds"])

@st.cache_data
def load_churn():
    return pd.read_csv("data/churn_predictions.csv")

orders    = load_orders()
forecast  = load_forecast()
churn     = load_churn()
completed = orders[orders["status"] == "Completed"].copy()

# ── Header ──────────────────────────────────────────
st.title("🛒 E-Commerce Sales Intelligence Platform")
st.markdown("**Power BI + Python + MySQL** | Built by Kausik")
st.divider()

# ── KPI Cards ───────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
k1.metric("💰 Total Revenue",    f"₹{completed['amount'].sum():,.0f}")
k2.metric("📦 Total Orders",     f"{len(completed):,}")
k3.metric("👥 Unique Customers", f"{orders['customer'].nunique()}")
k4.metric("⚠️ High Churn Risk",  f"{(churn['churn_risk']=='High').sum()} customers")

st.divider()

# ── Row 1 ────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Monthly Revenue Trend")
    monthly = completed.copy()
    monthly["month"] = monthly["order_date"].dt.strftime("%Y-%m")
    monthly_rev = monthly.groupby("month")["amount"].sum().reset_index()
    monthly_rev = monthly_rev.sort_values("month")
    fig1 = px.bar(
        monthly_rev, x="month", y="amount",
        labels={"amount": "Revenue (₹)", "month": "Month"},
        color_discrete_sequence=["#378ADD"]
    )
    fig1.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("🗂️ Revenue by Category")
    cat_rev = completed.groupby("category")["amount"].sum().reset_index()
    fig2 = px.pie(
        cat_rev, names="category", values="amount",
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    st.plotly_chart(fig2, use_container_width=True)

# ── Row 2 ────────────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("🔮 30-Day Sales Forecast")
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=forecast["ds"], y=forecast["yhat"],
        name="Forecast",
        line=dict(color="#7F77DD", width=2)
    ))
    fig3.add_trace(go.Scatter(
        x=forecast["ds"], y=forecast["yhat_upper"],
        mode="lines", name="Upper bound",
        line=dict(color="#CECBF6", width=0.5)
    ))
    fig3.add_trace(go.Scatter(
        x=forecast["ds"], y=forecast["yhat_lower"],
        mode="lines", name="Lower bound",
        fill="tonexty",
        line=dict(color="#CECBF6", width=0.5)
    ))
    fig3.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("⚠️ Churn Risk Distribution")
    churn_count = churn["churn_risk"].value_counts().reset_index()
    churn_count.columns = ["Risk Level", "Count"]
    fig4 = px.bar(
        churn_count, x="Risk Level", y="Count",
        color="Risk Level",
        color_discrete_map={
            "High":   "#E24B4A",
            "Medium": "#EF9F27",
            "Low":    "#1D9E75"
        }
    )
    st.plotly_chart(fig4, use_container_width=True)

# ── Churn Table ──────────────────────────────────────
st.divider()
st.subheader("🧾 High-Risk Churn Customers")
high_risk = churn[churn["churn_risk"] == "High"][[
    "customer_id", "region", "total_orders",
    "total_spent", "days_since_last_order", "churn_probability"
]].sort_values("churn_probability", ascending=False).head(20)
st.dataframe(high_risk, use_container_width=True)

# ── Region Filter ────────────────────────────────────
st.divider()
st.subheader("🌍 Sales by Region")
region = st.selectbox("Select Region", ["All"] + sorted(orders["region"].unique().tolist()))
filtered = completed if region == "All" else completed[completed["region"] == region]
reg_monthly = filtered.copy()
reg_monthly["month"] = reg_monthly["order_date"].dt.strftime("%Y-%m")
reg_data = reg_monthly.groupby("month")["amount"].sum().reset_index()
reg_data = reg_data.sort_values("month")
fig5 = px.line(
    reg_data, x="month", y="amount",
    labels={"amount": "Revenue (₹)", "month": "Month"},
    line_shape="spline",
    color_discrete_sequence=["#1D9E75"]
)
fig5.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig5, use_container_width=True)