"""
Products Page
Product analytics and performance metrics.
"""

import streamlit as st
import sys
sys.path.append('src')

from data_loader import EcommerceDataLoader
from analytics import EcommerceAnalytics
from visualizations import EcommerceVisualizations

st.set_page_config(page_title="Products", page_icon="📈", layout="wide")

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
st.title("📈 Product Analysis")
st.markdown("Detailed product performance metrics and insights")

# Sidebar
st.sidebar.header("⚙️ Settings")

# Top N products slider
top_n = st.sidebar.slider("Number of Top Products", min_value=5, max_value=25, value=10, step=5)

# Metric selection
metric = st.sidebar.radio("Sort Products By", options=['revenue', 'quantity'])

# Category filter
categories = ['All'] + sorted(loader.categories['category_name'].unique().tolist())
selected_category = st.sidebar.selectbox("Filter by Category", categories)

# Top Products
st.subheader(f"🏆 Top {top_n} Products")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**By Revenue**")
    fig = viz.plot_top_products(n=top_n, metric='revenue', horizontal=True)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("**By Quantity Sold**")
    fig = viz.plot_top_products(n=top_n, metric='quantity', horizontal=True)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Product Details Table
st.subheader("📋 Product Details")

top_products = analytics.get_top_products(n=25, metric=metric)

if selected_category != 'All':
    top_products = top_products[top_products['category_name'] == selected_category]

# Display table
st.dataframe(
    top_products[['product_name', 'category_name', 'revenue', 'quantity_sold', 'price', 'rating', 'supplier']],
    use_container_width=True,
    hide_index=True
)

# Download button
csv = top_products.to_csv(index=False)
st.download_button(
    label="📥 Download Product Data (CSV)",
    data=csv,
    file_name="product_analysis.csv",
    mime="text/csv"
)

st.markdown("---")

# Price vs Rating Analysis
st.subheader("💰 Price vs Rating Analysis")

col1, col2 = st.columns([2, 1])

with col1:
    fig = viz.plot_price_vs_rating()
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### 📊 Insights")

    products = loader.products
    avg_price = products['price'].mean()
    avg_rating = products['rating'].mean()
    high_price_high_rating = len(products[(products['price'] > avg_price) & (products['rating'] > avg_rating)])

    st.metric("Average Price", f"{avg_price:,.0f} CZK")
    st.metric("Average Rating", f"{avg_rating:.2f}")
    st.metric("Premium Products", f"{high_price_high_rating}")

    st.info("""
    **Premium Products**: Products with above-average price AND rating.

    These are your high-value, high-satisfaction products!
    """)

st.markdown("---")

# Category Hierarchical Views
st.subheader("🌳 Category Hierarchical Views")

tab1, tab2, tab3 = st.tabs(["Treemap", "Sunburst", "Icicle"])

with tab1:
    fig = viz.plot_category_treemap()
    st.plotly_chart(fig, use_container_width=True)
    st.info("💡 **Tip**: Click on a category to drill down into products!")

with tab2:
    fig = viz.plot_category_sunburst()
    st.plotly_chart(fig, use_container_width=True)
    st.info("💡 **Tip**: Click on segments to zoom in/out!")

with tab3:
    fig = viz.plot_category_icicle()
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Low Stock Alert
st.subheader("⚠️ Low Stock Products")

stock_threshold = st.slider("Stock Threshold", min_value=5, max_value=50, value=20, step=5)
low_stock = analytics.get_low_stock_products(threshold=stock_threshold)

if len(low_stock) > 0:
    st.warning(f"⚠️ {len(low_stock)} products below threshold!")
    st.dataframe(low_stock, use_container_width=True, hide_index=True)
else:
    st.success("✅ All products have sufficient stock!")

st.markdown("---")

# Product Network
st.subheader("🕸️ Product-Category Network")
fig = viz.plot_category_product_network(top_n_products=15)
st.plotly_chart(fig, use_container_width=True)
st.info("💡 **Interactive**: Drag nodes around to explore relationships!")
