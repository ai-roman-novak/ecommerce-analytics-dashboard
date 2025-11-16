"""
Analysis Page
Advanced analytics including basket analysis, correlations, and network graphs.
"""

import streamlit as st
import sys
sys.path.append('src')

from data_loader import EcommerceDataLoader
from analytics import EcommerceAnalytics
from visualizations import EcommerceVisualizations

st.set_page_config(page_title="Analysis", page_icon="🔍", layout="wide")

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
st.title("🔍 Advanced Analysis")
st.markdown("Deep dive into patterns, correlations, and relationships")

# Tabs for different analyses
tab1, tab2, tab3, tab4 = st.tabs([
    "🛒 Basket Analysis",
    "📊 Correlations",
    "🌊 Flow Analysis",
    "🕸️ Network Graphs"
])

# ==========================================
# TAB 1: Basket Analysis
# ==========================================

with tab1:
    st.subheader("🛒 Market Basket Analysis")
    st.markdown("Discover which products are frequently bought together")

    # Settings
    col1, col2 = st.columns([1, 3])

    with col1:
        min_support = st.slider(
            "Minimum Support",
            min_value=3,
            max_value=15,
            value=5,
            help="Minimum number of times products must appear together"
        )

    # Get basket analysis
    basket = analytics.get_frequently_bought_together(min_support=min_support)

    if len(basket) > 0:
        st.success(f"✅ Found {len(basket)} product pairs!")

        # Top pairs table
        st.markdown("### 📊 Top Product Pairs")
        st.dataframe(
            basket.head(20),
            use_container_width=True,
            hide_index=True
        )

        # Download
        csv = basket.to_csv(index=False)
        st.download_button(
            label="📥 Download Basket Analysis (CSV)",
            data=csv,
            file_name="basket_analysis.csv",
            mime="text/csv"
        )

        st.markdown("---")

        # Co-purchase network
        st.markdown("### 🕸️ Product Co-Purchase Network")
        fig = viz.plot_product_copurchase_network(min_frequency=min_support, max_products=20)
        st.plotly_chart(fig, use_container_width=True)

        st.info("""
        💡 **How to use this**:
        - Products with more connections are bought with many other products
        - Thicker lines = bought together more frequently
        - Use for cross-selling and product placement strategies
        """)

    else:
        st.warning(f"⚠️ No product pairs found with minimum support of {min_support}. Try lowering the threshold.")

# ==========================================
# TAB 2: Correlations
# ==========================================

with tab2:
    st.subheader("📊 Correlation Analysis")
    st.markdown("Explore relationships between different metrics")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🛍️ Product Features")
        fig = viz.plot_product_correlation_matrix()
        st.plotly_chart(fig, use_container_width=True)

        st.info("""
        **Interpreting correlations**:
        - **+1**: Perfect positive correlation
        - **0**: No correlation
        - **-1**: Perfect negative correlation
        """)

    with col2:
        st.markdown("### 👥 Customer Metrics")
        fig = viz.plot_customer_metrics_correlation()
        st.plotly_chart(fig, use_container_width=True)

        st.info("""
        **Key insights**:
        - Strong correlation between order count and total spent
        - Age shows varying correlation with spending patterns
        """)

# ==========================================
# TAB 3: Flow Analysis (Sankey)
# ==========================================

with tab3:
    st.subheader("🌊 Flow Analysis")
    st.markdown("Visualize customer journey and transaction flows")

    st.markdown("### 👥 Customer Journey")
    fig = viz.plot_customer_journey_sankey()
    st.plotly_chart(fig, use_container_width=True)

    st.info("""
    **Customer Journey Flow**:
    - Shows how customers progress from registration to purchase behavior
    - Track VIP conversion rates
    - Identify high-frequency customer patterns
    """)

    st.markdown("---")

    st.markdown("### 💳 Category → Payment Method Flow")
    fig = viz.plot_category_payment_sankey()
    st.plotly_chart(fig, use_container_width=True)

    st.info("""
    **Payment Flow Insights**:
    - Which categories drive which payment methods
    - Useful for optimizing payment options per category
    - Revenue flow visualization
    """)

# ==========================================
# TAB 4: Network Graphs
# ==========================================

with tab4:
    st.subheader("🕸️ Network Visualizations")
    st.markdown("Explore relationships between categories, products, and customers")

    st.markdown("### 🔗 Category-Product Network")

    top_n = st.slider("Number of Top Products", min_value=10, max_value=25, value=15, step=5)

    fig = viz.plot_category_product_network(top_n_products=top_n)
    st.plotly_chart(fig, use_container_width=True)

    st.info("""
    💡 **Interactive Features**:
    - **Drag nodes** to rearrange the network
    - **Hover** over nodes for details
    - **Zoom** in/out for better view
    - Node size and color represent revenue
    """)

    st.markdown("---")

    # Additional insights
    st.markdown("### 📈 Network Insights")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 📂 Categories")
        categories = loader.categories[loader.categories['parent_id'] == '']
        st.metric("Main Categories", len(categories))

    with col2:
        st.markdown("#### 🛍️ Products")
        products = loader.products
        st.metric("Total Products", len(products))

    with col3:
        st.markdown("#### 🔗 Connections")
        st.metric("Category-Product Links", len(products))

# Footer
st.markdown("---")
st.info("""
🎓 **Analysis Tips**:
- Use basket analysis for cross-selling strategies
- Correlation analysis helps identify key drivers
- Flow diagrams reveal customer behavior patterns
- Network graphs show product relationships

📊 All visualizations are interactive - hover, zoom, and explore!
""")
