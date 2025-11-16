"""
Customers Page
Customer analytics, segmentation, and RFM analysis.
"""

import streamlit as st
import sys
sys.path.append('src')

from data_loader import EcommerceDataLoader
from analytics import EcommerceAnalytics
from visualizations import EcommerceVisualizations

st.set_page_config(page_title="Customers", page_icon="👥", layout="wide")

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
st.title("👥 Customer Analysis")
st.markdown("Customer segmentation, RFM analysis, and lifetime value")

# Customer Overview
st.subheader("📊 Customer Overview")

customers = loader.customers

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Customers", f"{len(customers)}")

with col2:
    vip_count = customers['vip'].sum()
    vip_pct = (vip_count / len(customers)) * 100
    st.metric("VIP Customers", f"{vip_count}", delta=f"{vip_pct:.1f}%")

with col3:
    avg_spent = customers['total_spent'].mean()
    st.metric("Avg Spent", f"{avg_spent:,.0f} CZK")

with col4:
    avg_orders = customers['order_count'].mean()
    st.metric("Avg Orders", f"{avg_orders:.1f}")

st.markdown("---")

# Age vs Spending
st.subheader("📈 Age vs Spending Analysis")

col1, col2 = st.columns([2, 1])

with col1:
    fig = viz.plot_customer_age_vs_spending()
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### 💡 Insights")

    age_groups = {
        '18-30': customers[(customers['age'] >= 18) & (customers['age'] < 30)],
        '30-45': customers[(customers['age'] >= 30) & (customers['age'] < 45)],
        '45-60': customers[(customers['age'] >= 45) & (customers['age'] < 60)],
        '60+': customers[customers['age'] >= 60]
    }

    for group_name, group_data in age_groups.items():
        if len(group_data) > 0:
            avg = group_data['total_spent'].mean()
            st.metric(f"Age {group_name}", f"{avg:,.0f} CZK")

st.markdown("---")

# RFM Analysis
st.subheader("🎯 RFM Analysis")

st.info("""
**RFM Analysis** segments customers based on:
- **Recency**: How recently they purchased
- **Frequency**: How often they purchase
- **Monetary**: How much they spend
""")

rfm = analytics.calculate_rfm()
rfm_summary = analytics.get_rfm_summary(rfm)

col1, col2 = st.columns([1, 2])

with col1:
    st.markdown("### 📊 Segment Distribution")
    st.dataframe(
        rfm_summary[['segment', 'customer_count', 'percentage']].style.format({
            'percentage': '{:.1f}%'
        }),
        use_container_width=True,
        hide_index=True
    )

with col2:
    st.markdown("### 📈 RFM Scatter Plot")
    fig = viz.plot_rfm_scatter()
    st.plotly_chart(fig, use_container_width=True)

# RFM Segments Comparison
st.markdown("---")
st.subheader("📊 RFM Segments Comparison")
fig = viz.plot_rfm_segments_comparison()
st.plotly_chart(fig, use_container_width=True)

# Detailed RFM Table
st.markdown("---")
st.subheader("📋 RFM Customer Details")

# Segment filter
segments = ['All'] + sorted(rfm['segment'].unique().tolist())
selected_segment = st.selectbox("Filter by Segment", segments)

if selected_segment != 'All':
    rfm_display = rfm[rfm['segment'] == selected_segment]
else:
    rfm_display = rfm

st.dataframe(
    rfm_display[['customer_id', 'first_name', 'last_name', 'city', 'recency',
                 'frequency', 'monetary', 'segment', 'vip']].head(50),
    use_container_width=True,
    hide_index=True
)

# Download button
csv = rfm_display.to_csv(index=False)
st.download_button(
    label="📥 Download RFM Data (CSV)",
    data=csv,
    file_name="rfm_analysis.csv",
    mime="text/csv"
)

st.markdown("---")

# Customer Lifetime Value
st.subheader("💎 Customer Lifetime Value (CLV)")

clv = analytics.get_customer_lifetime_value()

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### Top 20 Customers by CLV")
    st.dataframe(
        clv[['customer_id', 'first_name', 'last_name', 'city', 'total_spent',
             'order_count', 'estimated_clv', 'vip']].head(20),
        use_container_width=True,
        hide_index=True
    )

with col2:
    st.markdown("### 📊 CLV Metrics")

    avg_clv = clv['estimated_clv'].mean()
    top_clv = clv['estimated_clv'].max()
    high_clv_count = len(clv[clv['estimated_clv'] > avg_clv * 1.5])

    st.metric("Average CLV", f"{avg_clv:,.0f} CZK")
    st.metric("Highest CLV", f"{top_clv:,.0f} CZK")
    st.metric("High-Value Customers", f"{high_clv_count}")

    st.info("""
    **High-Value Customers**: CLV > 1.5× average

    These customers are worth focusing retention efforts on!
    """)

st.markdown("---")

# Spending Segments
st.subheader("💰 Customer Spending Segments")

spending_segments = analytics.get_customer_segments_by_spending()

col1, col2 = st.columns(2)

with col1:
    st.dataframe(
        spending_segments[['segment', 'customer_count', 'percentage', 'avg_spent', 'total_revenue']],
        use_container_width=True,
        hide_index=True
    )

with col2:
    import plotly.graph_objects as go

    fig = go.Figure(data=[go.Pie(
        labels=spending_segments['segment'],
        values=spending_segments['customer_count'],
        hole=0.4,
        marker=dict(colors=['#d62728', '#ff7f0e', '#2ca02c', '#1f77b4'])
    )])

    fig.update_layout(
        title='Customer Distribution by Spending Level',
        template='plotly_white',
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)
