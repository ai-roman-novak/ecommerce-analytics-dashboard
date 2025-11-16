"""
Overview Page
High-level business metrics and key visualizations.
"""

import streamlit as st
import sys
sys.path.append('src')

from data_loader import EcommerceDataLoader
from analytics import EcommerceAnalytics
from visualizations import EcommerceVisualizations
import pandas as pd

st.set_page_config(page_title="Overview", page_icon="📊", layout="wide")

# Load data
@st.cache_resource
def load_data():
    loader = EcommerceDataLoader(data_dir="data")
    loader.load_all()
    analytics = EcommerceAnalytics(loader)
    viz = EcommerceVisualizations(analytics)
    return loader, analytics, viz

loader, analytics, viz = load_data()

# Header
st.title("📊 Business Overview")
st.markdown("High-level metrics and key performance indicators")

# Sidebar filters
st.sidebar.header("📅 Filters")

# Date range filter
orders = loader.orders
min_date = orders['order_date'].min().date()
max_date = orders['order_date'].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) == 2:
    start_date, end_date = date_range
    # Filter data
    mask = (orders['order_date'].dt.date >= start_date) & (orders['order_date'].dt.date <= end_date)
    filtered_orders = orders[mask]
else:
    filtered_orders = orders

# Status filter
status_filter = st.sidebar.multiselect(
    "Order Status",
    options=['Delivered', 'In Progress', 'Cancelled'],
    default=['Delivered']
)

filtered_orders = filtered_orders[filtered_orders['status'].isin(status_filter)]

# KPI Metrics
st.subheader("🎯 Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

total_revenue = filtered_orders['total'].sum()
total_orders = len(filtered_orders)
avg_order = filtered_orders['total'].mean()
unique_customers = filtered_orders['customer_id'].nunique()

# Calculate growth (compare to previous period)
if len(date_range) == 2:
    period_days = (end_date - start_date).days
    prev_start = start_date - pd.Timedelta(days=period_days)
    prev_mask = (orders['order_date'].dt.date >= prev_start) & (orders['order_date'].dt.date < start_date)
    prev_orders = orders[prev_mask]
    prev_revenue = prev_orders['total'].sum()
    revenue_growth = ((total_revenue - prev_revenue) / prev_revenue * 100) if prev_revenue > 0 else 0
else:
    revenue_growth = 0

with col1:
    st.metric(
        "💰 Revenue",
        f"{total_revenue:,.0f} CZK",
        delta=f"{revenue_growth:+.1f}%" if len(date_range) == 2 else None
    )

with col2:
    st.metric(
        "📦 Orders",
        f"{total_orders:,}",
        delta=f"{total_orders - len(prev_orders)}" if len(date_range) == 2 else None
    )

with col3:
    st.metric(
        "💵 Avg Order",
        f"{avg_order:,.0f} CZK"
    )

with col4:
    st.metric(
        "👥 Customers",
        f"{unique_customers}"
    )

with col5:
    delivery_rate = (filtered_orders['status'] == 'Delivered').sum() / len(filtered_orders) * 100
    st.metric(
        "✅ Delivery Rate",
        f"{delivery_rate:.1f}%"
    )

st.markdown("---")

# Revenue trends
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📈 Revenue Trends")

    period = st.selectbox(
        "Time Period",
        options=['D', 'W', 'M'],
        format_func=lambda x: {'D': 'Daily', 'W': 'Weekly', 'M': 'Monthly'}[x],
        index=2,
        key='overview_period'
    )

    fig = viz.plot_revenue_over_time(period=period, show_trend=True)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🥧 Order Status")
    fig = viz.plot_order_status_distribution()
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Category performance
st.subheader("📂 Category Performance")

col1, col2 = st.columns(2)

with col1:
    fig = viz.plot_category_performance()
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = viz.plot_category_distribution()
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Seasonality
st.subheader("📅 Seasonality Patterns")

tab1, tab2, tab3 = st.tabs(["📊 By Month", "📆 By Day", "🕐 By Hour"])

seasonality = analytics.detect_seasonality()

with tab1:
    import plotly.graph_objects as go
    fig = go.Figure(go.Bar(
        x=seasonality['by_month']['month_name'],
        y=seasonality['by_month']['total_revenue'],
        marker_color='#1f77b4'
    ))
    fig.update_layout(
        title='Revenue by Month',
        xaxis_title='Month',
        yaxis_title='Revenue (CZK)',
        template='plotly_white',
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    fig = go.Figure(go.Bar(
        x=seasonality['by_day_of_week']['day_of_week'],
        y=seasonality['by_day_of_week']['total_revenue'],
        marker_color='#ff7f0e'
    ))
    fig.update_layout(
        title='Revenue by Day of Week',
        xaxis_title='Day',
        yaxis_title='Revenue (CZK)',
        template='plotly_white',
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    fig = go.Figure(go.Scatter(
        x=seasonality['by_hour']['hour'],
        y=seasonality['by_hour']['total_revenue'],
        mode='lines+markers',
        line=dict(color='#2ca02c', width=3),
        marker=dict(size=8)
    ))
    fig.update_layout(
        title='Revenue by Hour of Day',
        xaxis_title='Hour',
        yaxis_title='Revenue (CZK)',
        template='plotly_white',
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)

# Activity heatmap
st.markdown("---")
st.subheader("🗺️ Customer Activity Heatmap")
fig = viz.plot_activity_heatmap()
st.plotly_chart(fig, use_container_width=True)
