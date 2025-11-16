# 📊 E-commerce Analytics Dashboard

> **Interactive data visualization portfolio project showcasing advanced analytics and business intelligence capabilities**

> ⚠️ **Important Notice**: This project uses **completely fictional data** from a non-existent company "TechGadgets CZ" created solely for portfolio demonstration purposes. All data, including customer names, orders, products, and business metrics, is synthetically generated and does not represent any real persons or businesses.

[![Python](https://img.shields.io/badge/Python-3.12.3-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.29.0-red.svg)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-5.18.0-purple.svg)](https://plotly.com/)

---

## 🌟 Project Overview

**TechGadgets CZ** is a comprehensive e-commerce analytics dashboard built with Python, Streamlit, and Plotly. This portfolio project demonstrates advanced data analysis, visualization techniques, and business intelligence capabilities through a fictional Czech e-commerce store dataset.

### ✨ Key Features

- 📊 **Multi-page Interactive Dashboard** - 4 dedicated analysis pages
- 📈 **25+ Visualizations** - Time series, networks, hierarchical charts, Sankey diagrams
- 🎯 **RFM Customer Segmentation** - Advanced customer analytics
- 🛒 **Basket Analysis** - Market basket analysis for cross-selling
- 🔍 **Advanced Analytics** - Correlation matrices, flow analysis, network graphs
- 💾 **Data Export** - CSV export functionality
- 🎨 **Professional UI** - Modern, responsive design

---

## 📊 Dataset

**Fictional data** representing 2 years of e-commerce operations (2023-2024):

| Metric | Value |
|--------|-------|
| 📦 Orders | 6,725 |
| 👥 Customers | 100 |
| 🛍️ Products | 25 |
| 📂 Categories | 11 |
| 💰 Revenue | 527M CZK (~21M EUR) |
| 💵 Avg Order | 78,388 CZK (~3,135 EUR) |

### 🇨🇿 Localization Feature

This project demonstrates **real-world localization** capabilities:
- **Customer data**: Czech names (Jan Novák, Marie Svobodová...)
- **Interface & code**: English-first approach
- **Cities**: English translations (Prague, Brno, Pilsen...)

This mixed approach showcases both **local market expertise** (Central Europe) and **global readiness** (international tech stack).

---

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- pip

### Installation

```bash
# Clone repository
git clone https://github.com/ai-roman-novak/ecommerce-analytics-dashboard.git
cd ecommerce-analytics-dashboard

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run dashboard
streamlit run app.py
```

Dashboard opens automatically at `http://localhost:8501`

---

## 💻 Technology Stack

- **Python 3.12.3** - Programming language
- **Streamlit 1.29.0** - Web dashboard framework
- **Plotly 5.18.0** - Interactive visualizations
- **Pandas 2.1.4** - Data manipulation
- **NetworkX 3.2.1** - Network graph analysis

---

## 📈 Dashboard Pages

### 🏠 Home
Quick overview metrics, feature descriptions, navigation guide

### 📊 Overview
KPIs, revenue trends, seasonality, category performance, activity heatmap

### 📈 Products
Top products, hierarchical views (treemap/sunburst/icicle), stock alerts, product network

### 👥 Customers
RFM analysis, customer segmentation, lifetime value, spending patterns

### 🔍 Analysis
Basket analysis, correlation matrices, Sankey diagrams, network graphs

---

## 🎨 Visualizations

- 📈 **Time Series**: Revenue trends, order patterns
- 📊 **Bar/Pie Charts**: Top products, category distribution
- 🔵 **Scatter Plots**: Price vs Rating, Age vs Spending
- 🗺️ **Heatmaps**: Customer activity patterns
- 🕸️ **Network Graphs**: Product relationships
- 🌳 **Hierarchical**: Treemap, Sunburst, Icicle
- 🌊 **Sankey**: Customer journey, payment flows
- 📊 **Correlation**: Feature relationships

---

## 🏗️ Project Structure

```
ecommerce-analytics-dashboard/
├── app.py                      # Main application
├── pages/                      # Dashboard pages
│   ├── 1_📊_Overview.py
│   ├── 2_📈_Products.py
│   ├── 3_👥_Customers.py
│   └── 4_🔍_Analysis.py
├── src/                        # Python modules
│   ├── data_loader.py
│   ├── analytics.py
│   └── visualizations.py
├── data/                       # CSV data files
│   ├── categories_EN.csv
│   ├── products_EN.csv
│   ├── customers_EN.csv
│   ├── orders_EN.csv
│   ├── order_items_EN.csv
│   └── README.md              # Data documentation
├── screenshots/                # Dashboard screenshots
├── requirements.txt            # Dependencies
├── README.md                   # This file
├── INSTALLATION.md             # Installation guide
├── LICENSE                     # MIT License
└── .gitignore                  # Git exclusions
```

---

## 🎯 Analytics Capabilities

### Customer Analytics
- **RFM Segmentation**: Champions, Loyal, At Risk, Lost
- **Customer Lifetime Value**: Future value estimation
- **Spending Segments**: High/Medium/Low spenders

### Product Analytics
- **Top Performers**: By revenue and quantity
- **Category Analysis**: Performance metrics
- **Stock Management**: Low stock alerts

### Business Intelligence
- **Seasonality**: Monthly/weekly/hourly patterns
- **Basket Analysis**: Cross-selling opportunities
- **Correlation Analysis**: Feature relationships

---

## 📚 Learning Outcomes

This project demonstrates:

### Technical Skills
✅ Python (OOP, modules, functions)
✅ Data analysis with Pandas
✅ Interactive visualizations with Plotly
✅ Web development with Streamlit
✅ Network analysis with NetworkX

### Business Skills
✅ E-commerce analytics
✅ Customer segmentation (RFM)
✅ KPI tracking and reporting
✅ Data-driven decision making

---

## 📸 Screenshots

### Dashboard Home
![Home Page](screenshots/home.png)

### Overview Analytics
![Overview](screenshots/overview.png)

### Customer RFM Analysis
![RFM Analysis](screenshots/customers_rfm.png)

### Flow Analysis
![Sankey Diagram](screenshots/analysis_sankey.png)

### Network Visualization
![Network Graph](screenshots/network_graph.png)

---

## 🌐 Deployment

### Streamlit Cloud (Free!)
1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repo and deploy

### Local Network
```bash
streamlit run app.py --server.address 0.0.0.0
```

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file

---

## 👤 Author

**Roman Novak**

- 🐙 GitHub: [@ai-roman-novak](https://github.com/ai-roman-novak)
- 🌐 Website: [aidaro.ai](https://aidaro.ai)

---

## 🙏 Acknowledgments

- Dataset is completely fictional for portfolio purposes
- Built to demonstrate data analysis and visualization capabilities
- Inspired by real-world e-commerce platforms

---

<div align="center">

**⭐ If you found this helpful, please give it a star!**

Made with ❤️ using Python, Streamlit & Plotly

🇨🇿 Czech localization | 🌍 Global-ready tech stack

</div>
