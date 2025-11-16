"""
Visualizations Module
Interactive charts and graphs using Plotly.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Optional, List, Dict


class EcommerceVisualizations:
    """
    Visualization functions for e-commerce analytics.

    All functions return Plotly figure objects that can be:
    - Displayed in Jupyter notebooks
    - Saved as HTML files
    - Embedded in Streamlit dashboards
    """

    def __init__(self, analytics):
        """
        Initialize visualizations with analytics instance.

        Args:
            analytics: EcommerceAnalytics instance
        """
        self.analytics = analytics
        self.loader = analytics.loader

        # Color scheme
        self.colors = {
            'primary': '#1f77b4',
            'secondary': '#ff7f0e',
            'success': '#2ca02c',
            'danger': '#d62728',
            'warning': '#ff9800',
            'info': '#17a2b8',
            'purple': '#9467bd',
            'pink': '#e377c2',
            'brown': '#8c564b',
            'gray': '#7f7f7f'
        }

        # Color palette for multiple categories
        self.palette = [
            '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
            '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
        ]

    # ==========================================
    # TIME SERIES CHARTS
    # ==========================================

    def plot_revenue_over_time(self, period: str = 'M',
                               show_trend: bool = True) -> go.Figure:
        """
        Plot revenue over time with optional trend line.

        Args:
            period: Time period ('D'=daily, 'W'=weekly, 'M'=monthly)
            show_trend: Whether to show trend line

        Returns:
            Plotly figure object
        """
        # Get revenue data
        revenue_df = self.analytics.get_revenue_by_period(period)

        # Create figure
        fig = go.Figure()

        # Add revenue line
        fig.add_trace(go.Scatter(
            x=revenue_df['period'],
            y=revenue_df['revenue'],
            mode='lines+markers',
            name='Revenue',
            line=dict(color=self.colors['primary'], width=3),
            marker=dict(size=8),
            hovertemplate='<b>%{x}</b><br>Revenue: %{y:,.0f} CZK<extra></extra>'
        ))

        # Add trend line if requested
        if show_trend and len(revenue_df) > 2:
            # Calculate trend
            x_numeric = np.arange(len(revenue_df))
            z = np.polyfit(x_numeric, revenue_df['revenue'], 1)
            p = np.poly1d(z)

            fig.add_trace(go.Scatter(
                x=revenue_df['period'],
                y=p(x_numeric),
                mode='lines',
                name='Trend',
                line=dict(color=self.colors['danger'], width=2, dash='dash'),
                hovertemplate='Trend: %{y:,.0f} CZK<extra></extra>'
            ))

        # Update layout
        period_names = {'D': 'Daily', 'W': 'Weekly', 'M': 'Monthly', 'Y': 'Yearly'}
        fig.update_layout(
            title=f'{period_names.get(period, "Period")} Revenue Trend',
            xaxis_title='Period',
            yaxis_title='Revenue (CZK)',
            hovermode='x unified',
            template='plotly_white',
            height=500
        )

        return fig

    def plot_orders_over_time(self, period: str = 'M') -> go.Figure:
        """
        Plot order count over time.

        Args:
            period: Time period ('D', 'W', 'M', 'Y')

        Returns:
            Plotly figure object
        """
        revenue_df = self.analytics.get_revenue_by_period(period)

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=revenue_df['period'],
            y=revenue_df['order_count'],
            name='Orders',
            marker_color=self.colors['secondary'],
            hovertemplate='<b>%{x}</b><br>Orders: %{y}<extra></extra>'
        ))

        period_names = {'D': 'Daily', 'W': 'Weekly', 'M': 'Monthly', 'Y': 'Yearly'}
        fig.update_layout(
            title=f'{period_names.get(period, "Period")} Order Count',
            xaxis_title='Period',
            yaxis_title='Number of Orders',
            template='plotly_white',
            height=500
        )

        return fig

    def plot_revenue_and_orders_dual_axis(self, period: str = 'M') -> go.Figure:
        """
        Plot revenue and order count on dual y-axes.

        Args:
            period: Time period

        Returns:
            Plotly figure with dual axes
        """
        revenue_df = self.analytics.get_revenue_by_period(period)

        # Create figure with secondary y-axis
        fig = make_subplots(specs=[[{"secondary_y": True}]])

        # Add revenue bars
        fig.add_trace(
            go.Bar(
                x=revenue_df['period'],
                y=revenue_df['revenue'],
                name='Revenue',
                marker_color=self.colors['primary'],
                hovertemplate='Revenue: %{y:,.0f} CZK<extra></extra>'
            ),
            secondary_y=False
        )

        # Add order count line
        fig.add_trace(
            go.Scatter(
                x=revenue_df['period'],
                y=revenue_df['order_count'],
                name='Orders',
                mode='lines+markers',
                line=dict(color=self.colors['danger'], width=3),
                marker=dict(size=8),
                hovertemplate='Orders: %{y}<extra></extra>'
            ),
            secondary_y=True
        )

        # Update axes
        fig.update_xaxes(title_text="Period")
        fig.update_yaxes(title_text="Revenue (CZK)", secondary_y=False)
        fig.update_yaxes(title_text="Number of Orders", secondary_y=True)

        period_names = {'D': 'Daily', 'W': 'Weekly', 'M': 'Monthly', 'Y': 'Yearly'}
        fig.update_layout(
            title=f'{period_names.get(period, "Period")} Revenue & Orders',
            hovermode='x unified',
            template='plotly_white',
            height=500
        )

        return fig

    # ==========================================
    # BAR CHARTS
    # ==========================================

    def plot_top_products(self, n: int = 10, metric: str = 'revenue',
                         horizontal: bool = True) -> go.Figure:
        """
        Plot top N products.

        Args:
            n: Number of products to show
            metric: 'revenue' or 'quantity'
            horizontal: Whether to use horizontal bars

        Returns:
            Plotly figure object
        """
        top_products = self.analytics.get_top_products(n=n, metric=metric)

        # Choose metric column
        y_col = 'revenue' if metric == 'revenue' else 'quantity_sold'
        y_title = 'Revenue (CZK)' if metric == 'revenue' else 'Quantity Sold'

        if horizontal:
            # Horizontal bars (reverse order for better display)
            fig = go.Figure(go.Bar(
                x=top_products[y_col][::-1],
                y=top_products['product_name'][::-1],
                orientation='h',
                marker_color=self.colors['primary'],
                hovertemplate='<b>%{y}</b><br>' + y_title + ': %{x:,.0f}<extra></extra>'
            ))

            fig.update_layout(
                title=f'Top {n} Products by {metric.capitalize()}',
                xaxis_title=y_title,
                yaxis_title='Product',
                height=400 + (n * 20)  # Dynamic height based on number of products
            )
        else:
            # Vertical bars
            fig = go.Figure(go.Bar(
                x=top_products['product_name'],
                y=top_products[y_col],
                marker_color=self.colors['primary'],
                hovertemplate='<b>%{x}</b><br>' + y_title + ': %{y:,.0f}<extra></extra>'
            ))

            fig.update_layout(
                title=f'Top {n} Products by {metric.capitalize()}',
                xaxis_title='Product',
                yaxis_title=y_title,
                height=500
            )

            # Rotate x-axis labels for better readability
            fig.update_xaxes(tickangle=-45)

        fig.update_layout(template='plotly_white')
        return fig

    def plot_category_performance(self) -> go.Figure:
        """
        Plot category performance comparison.

        Returns:
            Plotly figure object
        """
        category_perf = self.analytics.get_category_performance()

        # Sort by revenue
        category_perf = category_perf.sort_values('revenue', ascending=True)

        fig = go.Figure()

        # Add revenue bars
        fig.add_trace(go.Bar(
            x=category_perf['revenue'],
            y=category_perf['category_name'],
            orientation='h',
            name='Revenue',
            marker_color=self.palette,
            text=category_perf['revenue_percentage'].apply(lambda x: f'{x:.1f}%'),
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Revenue: %{x:,.0f} CZK<br>Share: %{text}<extra></extra>'
        ))

        fig.update_layout(
            title='Category Performance',
            xaxis_title='Revenue (CZK)',
            yaxis_title='Category',
            template='plotly_white',
            height=400,
            showlegend=False
        )

        return fig

    def plot_payment_methods(self) -> go.Figure:
        """
        Plot orders by payment method.

        Returns:
            Plotly figure object
        """
        payment_stats = self.loader.orders.groupby('payment_method').agg({
            'order_id': 'count',
            'total': 'sum'
        }).reset_index()
        payment_stats.columns = ['payment_method', 'order_count', 'total_revenue']
        payment_stats = payment_stats.sort_values('total_revenue', ascending=False)

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=payment_stats['payment_method'],
            y=payment_stats['total_revenue'],
            marker_color=self.palette[:len(payment_stats)],
            text=payment_stats['order_count'],
            texttemplate='%{text} orders',
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>Revenue: %{y:,.0f} CZK<br>Orders: %{text}<extra></extra>'
        ))

        fig.update_layout(
            title='Revenue by Payment Method',
            xaxis_title='Payment Method',
            yaxis_title='Revenue (CZK)',
            template='plotly_white',
            height=500
        )

        return fig

    # ==========================================
    # PIE CHARTS
    # ==========================================

    def plot_category_distribution(self) -> go.Figure:
        """
        Plot category revenue distribution as pie chart.

        Returns:
            Plotly figure object
        """
        category_perf = self.analytics.get_category_performance()

        fig = go.Figure(data=[go.Pie(
            labels=category_perf['category_name'],
            values=category_perf['revenue'],
            hole=0.4,  # Donut chart
            marker=dict(colors=self.palette),
            textposition='auto',
            textinfo='label+percent',
            hovertemplate='<b>%{label}</b><br>Revenue: %{value:,.0f} CZK<br>Share: %{percent}<extra></extra>'
        )])

        fig.update_layout(
            title='Revenue Distribution by Category',
            template='plotly_white',
            height=500
        )

        return fig

    def plot_order_status_distribution(self) -> go.Figure:
        """
        Plot order status distribution.

        Returns:
            Plotly figure object
        """
        status_counts = self.loader.orders['status'].value_counts()

        colors_map = {
            'Delivered': self.colors['success'],
            'In Progress': self.colors['warning'],
            'Cancelled': self.colors['danger']
        }
        colors = [colors_map.get(status, self.colors['gray']) for status in status_counts.index]

        fig = go.Figure(data=[go.Pie(
            labels=status_counts.index,
            values=status_counts.values,
            marker=dict(colors=colors),
            textinfo='label+value+percent',
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>'
        )])

        fig.update_layout(
            title='Order Status Distribution',
            template='plotly_white',
            height=400
        )

        return fig

    # ==========================================
    # SCATTER PLOTS
    # ==========================================

    def plot_price_vs_rating(self) -> go.Figure:
        """
        Plot product price vs rating scatter plot.

        Returns:
            Plotly figure object
        """
        products = self.loader.products.copy()

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=products['price'],
            y=products['rating'],
            mode='markers',
            marker=dict(
                size=10,
                color=products['rating'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title='Rating'),
                line=dict(width=1, color='white')
            ),
            text=products['product_name'],
            hovertemplate='<b>%{text}</b><br>Price: %{x:,.0f} CZK<br>Rating: %{y:.1f}<extra></extra>'
        ))

        fig.update_layout(
            title='Product Price vs Rating',
            xaxis_title='Price (CZK)',
            yaxis_title='Rating (1-5)',
            template='plotly_white',
            height=500
        )

        return fig

    def plot_customer_age_vs_spending(self) -> go.Figure:
        """
        Plot customer age vs total spending.

        Returns:
            Plotly figure object
        """
        customers = self.loader.customers.copy()

        # Color by VIP status
        colors = customers['vip'].map({True: self.colors['warning'], False: self.colors['primary']})

        fig = go.Figure()

        # Regular customers
        regular = customers[customers['vip'] == False]
        fig.add_trace(go.Scatter(
            x=regular['age'],
            y=regular['total_spent'],
            mode='markers',
            name='Regular',
            marker=dict(size=8, color=self.colors['primary'], opacity=0.6),
            hovertemplate='<b>Age %{x}</b><br>Spent: %{y:,.0f} CZK<extra></extra>'
        ))

        # VIP customers
        vip = customers[customers['vip'] == True]
        fig.add_trace(go.Scatter(
            x=vip['age'],
            y=vip['total_spent'],
            mode='markers',
            name='VIP',
            marker=dict(size=12, color=self.colors['warning'], symbol='star'),
            hovertemplate='<b>VIP - Age %{x}</b><br>Spent: %{y:,.0f} CZK<extra></extra>'
        ))

        fig.update_layout(
            title='Customer Age vs Total Spending',
            xaxis_title='Age',
            yaxis_title='Total Spent (CZK)',
            template='plotly_white',
            height=500
        )

        return fig

    def plot_rfm_scatter(self) -> go.Figure:
        """
        Plot RFM frequency vs monetary scatter plot.

        Returns:
            Plotly figure object
        """
        rfm = self.analytics.calculate_rfm()

        # Create scatter plot colored by segment
        fig = px.scatter(
            rfm,
            x='frequency',
            y='monetary',
            color='segment',
            size='recency',
            hover_data=['first_name', 'last_name'],
            title='RFM Analysis: Frequency vs Monetary Value',
            labels={
                'frequency': 'Purchase Frequency',
                'monetary': 'Total Spent (CZK)',
                'recency': 'Days Since Last Purchase',
                'segment': 'Customer Segment'
            },
            color_discrete_sequence=self.palette
        )

        fig.update_layout(
            template='plotly_white',
            height=600
        )

        return fig

    # ==========================================
    # HEATMAPS
    # ==========================================

    def plot_activity_heatmap(self) -> go.Figure:
        """
        Plot customer activity heatmap (day of week vs hour).

        Returns:
            Plotly figure object
        """
        orders = self.loader.orders.copy()

        # Create pivot table
        activity = orders.groupby(['day_of_week', 'hour']).size().reset_index(name='count')

        # Pivot for heatmap
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        pivot = activity.pivot(index='day_of_week', columns='hour', values='count').fillna(0)
        pivot = pivot.reindex(day_order)

        fig = go.Figure(data=go.Heatmap(
            z=pivot.values,
            x=pivot.columns,
            y=pivot.index,
            colorscale='YlOrRd',
            hovertemplate='<b>%{y}</b> at %{x}:00<br>Orders: %{z}<extra></extra>'
        ))

        fig.update_layout(
            title='Customer Activity Heatmap (Day vs Hour)',
            xaxis_title='Hour of Day',
            yaxis_title='Day of Week',
            template='plotly_white',
            height=400
        )

        return fig

    def plot_monthly_revenue_heatmap(self) -> go.Figure:
        """
        Plot monthly revenue heatmap (year vs month).

        Returns:
            Plotly figure object
        """
        orders = self.loader.orders[self.loader.orders['status'] == 'Delivered'].copy()

        # Group by year and month
        monthly = orders.groupby(['year', 'month'])['total'].sum().reset_index()

        # Pivot
        pivot = monthly.pivot(index='year', columns='month', values='total').fillna(0)

        # Month names
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

        fig = go.Figure(data=go.Heatmap(
            z=pivot.values,
            x=[month_names[int(m)-1] for m in pivot.columns],
            y=pivot.index,
            colorscale='Blues',
            text=pivot.values,
            texttemplate='%{text:.0f}',
            textfont={"size": 10},
            hovertemplate='<b>%{y} - %{x}</b><br>Revenue: %{z:,.0f} CZK<extra></extra>'
        ))

        fig.update_layout(
            title='Monthly Revenue Heatmap',
            xaxis_title='Month',
            yaxis_title='Year',
            template='plotly_white',
            height=300
        )

        return fig

    # ==========================================
    # SEASONALITY CHARTS
    # ==========================================

    def plot_seasonality_comparison(self) -> go.Figure:
        """
        Plot seasonality patterns (month, day, hour).

        Returns:
            Plotly figure with subplots
        """
        seasonality = self.analytics.detect_seasonality()

        # Create subplots
        fig = make_subplots(
            rows=3, cols=1,
            subplot_titles=('Revenue by Month', 'Revenue by Day of Week', 'Revenue by Hour'),
            vertical_spacing=0.12
        )

        # By month
        by_month = seasonality['by_month']
        fig.add_trace(
            go.Bar(
                x=by_month['month_name'],
                y=by_month['total_revenue'],
                marker_color=self.colors['primary'],
                name='Monthly',
                showlegend=False
            ),
            row=1, col=1
        )

        # By day of week
        by_day = seasonality['by_day_of_week']
        fig.add_trace(
            go.Bar(
                x=by_day['day_of_week'],
                y=by_day['total_revenue'],
                marker_color=self.colors['secondary'],
                name='Daily',
                showlegend=False
            ),
            row=2, col=1
        )

        # By hour
        by_hour = seasonality['by_hour']
        fig.add_trace(
            go.Scatter(
                x=by_hour['hour'],
                y=by_hour['total_revenue'],
                mode='lines+markers',
                line=dict(color=self.colors['success'], width=3),
                marker=dict(size=8),
                name='Hourly',
                showlegend=False
            ),
            row=3, col=1
        )

        # Update layout
        fig.update_xaxes(title_text="Month", row=1, col=1)
        fig.update_xaxes(title_text="Day of Week", row=2, col=1)
        fig.update_xaxes(title_text="Hour of Day", row=3, col=1)

        fig.update_yaxes(title_text="Revenue (CZK)", row=1, col=1)
        fig.update_yaxes(title_text="Revenue (CZK)", row=2, col=1)
        fig.update_yaxes(title_text="Revenue (CZK)", row=3, col=1)

        fig.update_layout(
            title_text='Seasonality Patterns',
            template='plotly_white',
            height=900,
            showlegend=False
        )

        return fig

    # ==========================================
    # NETWORK GRAPHS
    # ==========================================

    def plot_category_product_network(self, top_n_products: int = 15) -> go.Figure:
        """
        Plot network graph showing category-product relationships.

        Args:
            top_n_products: Number of top products to include

        Returns:
            Plotly figure object with network graph
        """
        import networkx as nx

        # Get top products
        top_products = self.analytics.get_top_products(n=top_n_products, metric='revenue')

        # Create graph
        G = nx.Graph()

        # Add nodes and edges
        for _, row in top_products.iterrows():
            # Add category node
            G.add_node(row['category_name'], node_type='category', size=30)

            # Add product node
            G.add_node(row['product_name'], node_type='product',
                      revenue=row['revenue'], size=20)

            # Add edge
            G.add_edge(row['category_name'], row['product_name'])

        # Calculate layout
        pos = nx.spring_layout(G, k=0.5, iterations=50, seed=42)

        # Create edge trace
        edge_x = []
        edge_y = []
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=1, color='#888'),
            hoverinfo='none',
            mode='lines',
            showlegend=False
        )

        # Create node traces (separate for categories and products)
        category_x = []
        category_y = []
        category_text = []

        product_x = []
        product_y = []
        product_text = []
        product_revenue = []

        for node in G.nodes():
            x, y = pos[node]
            if G.nodes[node].get('node_type') == 'category':
                category_x.append(x)
                category_y.append(y)
                category_text.append(node)
            else:
                product_x.append(x)
                product_y.append(y)
                product_text.append(node)
                product_revenue.append(G.nodes[node].get('revenue', 0))

        # Category nodes
        category_trace = go.Scatter(
            x=category_x, y=category_y,
            mode='markers+text',
            name='Categories',
            text=category_text,
            textposition="top center",
            marker=dict(
                size=30,
                color=self.colors['primary'],
                line=dict(width=2, color='white')
            ),
            hovertemplate='<b>%{text}</b><br>Category<extra></extra>'
        )

        # Product nodes
        product_trace = go.Scatter(
            x=product_x, y=product_y,
            mode='markers',
            name='Products',
            text=product_text,
            marker=dict(
                size=15,
                color=product_revenue,
                colorscale='Reds',
                showscale=True,
                colorbar=dict(
                    title="Revenue<br>(CZK)",
                    thickness=15,
                    len=0.7
                ),
                line=dict(width=1, color='white')
            ),
            hovertemplate='<b>%{text}</b><br>Revenue: %{marker.color:,.0f} CZK<extra></extra>'
        )

        # Create figure
        fig = go.Figure(data=[edge_trace, category_trace, product_trace])

        fig.update_layout(
            title='Category-Product Network',
            showlegend=True,
            hovermode='closest',
            template='plotly_white',
            height=700,
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )

        return fig

    def plot_product_copurchase_network(self, min_frequency: int = 5,
                                       max_products: int = 20) -> go.Figure:
        """
        Plot network of products frequently bought together.

        Args:
            min_frequency: Minimum times products bought together
            max_products: Maximum products to show

        Returns:
            Plotly figure with network graph
        """
        import networkx as nx

        # Get basket analysis
        basket = self.analytics.get_frequently_bought_together(min_support=min_frequency)

        if len(basket) == 0:
            # Return empty figure with message
            fig = go.Figure()
            fig.add_annotation(
                text="No product pairs found with current parameters",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=16)
            )
            fig.update_layout(title='Product Co-Purchase Network', height=600)
            return fig

        # Limit to top products
        basket = basket.head(max_products)

        # Create graph
        G = nx.Graph()

        for _, row in basket.iterrows():
            G.add_edge(
                row['product_1_name'],
                row['product_2_name'],
                weight=row['frequency']
            )

        # Calculate layout
        pos = nx.spring_layout(G, k=1, iterations=50, seed=42)

        # Create edges with varying width
        edge_traces = []
        for edge in G.edges(data=True):
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            weight = edge[2]['weight']

            edge_trace = go.Scatter(
                x=[x0, x1, None],
                y=[y0, y1, None],
                mode='lines',
                line=dict(width=weight/2, color='rgba(125,125,125,0.3)'),
                hoverinfo='none',
                showlegend=False
            )
            edge_traces.append(edge_trace)

        # Create nodes
        node_x = []
        node_y = []
        node_text = []
        node_connections = []

        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            node_text.append(node)
            node_connections.append(G.degree(node))

        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            text=node_text,
            textposition="top center",
            textfont=dict(size=10),
            marker=dict(
                size=[c * 5 + 10 for c in node_connections],
                color=node_connections,
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(
                    title="Connections",
                    thickness=15,
                    len=0.7
                ),
                line=dict(width=2, color='white')
            ),
            hovertemplate='<b>%{text}</b><br>Connections: %{marker.color}<extra></extra>'
        )

        # Create figure
        fig = go.Figure(data=edge_traces + [node_trace])

        fig.update_layout(
            title='Products Frequently Bought Together',
            showlegend=False,
            hovermode='closest',
            template='plotly_white',
            height=700,
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )

        return fig

    # ==========================================
    # HIERARCHICAL VISUALIZATIONS
    # ==========================================

    def plot_category_treemap(self) -> go.Figure:
        """
        Plot treemap of categories and products.

        Returns:
            Plotly treemap figure
        """
        # Get product sales data
        product_sales = self.loader.get_product_sales_data()

        # Aggregate by product
        product_revenue = product_sales.groupby(['category_name', 'product_name']).agg({
            'total_price': 'sum'
        }).reset_index()
        product_revenue.columns = ['category', 'product', 'revenue']

        # Build hierarchical data: need to include both categories and products
        labels = []
        parents = []
        values = []

        # Add root
        labels.append("All Categories")
        parents.append("")
        values.append(0)  # Will be calculated automatically

        # Add categories
        category_totals = product_revenue.groupby('category')['revenue'].sum()
        for cat in category_totals.index:
            labels.append(cat)
            parents.append("All Categories")
            values.append(0)  # Will be calculated from children

        # Add products
        for _, row in product_revenue.iterrows():
            labels.append(row['product'])
            parents.append(row['category'])
            values.append(row['revenue'])

        # Create treemap
        fig = go.Figure(go.Treemap(
            labels=labels,
            parents=parents,
            values=values,
            textinfo="label+value+percent parent",
            hovertemplate='<b>%{label}</b><br>Revenue: %{value:,.0f} CZK<br>%{percentParent}<extra></extra>',
            marker=dict(
                colorscale='RdYlGn',
                cmid=product_revenue['revenue'].median()
            )
        ))

        fig.update_layout(
            title='Revenue Treemap: Categories → Products',
            template='plotly_white',
            height=600
        )

        return fig

    def plot_category_sunburst(self) -> go.Figure:
        """
        Plot sunburst chart of categories and products.

        Returns:
            Plotly sunburst figure
        """
        # Get product sales data
        product_sales = self.loader.get_product_sales_data()

        # Aggregate by product
        product_revenue = product_sales.groupby(['category_name', 'product_name']).agg({
            'total_price': 'sum'
        }).reset_index()
        product_revenue.columns = ['category', 'product', 'revenue']

        # Build hierarchical data with proper structure for sunburst
        labels = ["All Categories"]
        parents = [""]
        values = [product_revenue['revenue'].sum()]

        # Add categories with their total revenue
        category_totals = product_revenue.groupby('category')['revenue'].sum()
        for cat, total in category_totals.items():
            labels.append(cat)
            parents.append("All Categories")
            values.append(total)

        # Add products
        for _, row in product_revenue.iterrows():
            labels.append(row['product'])
            parents.append(row['category'])
            values.append(row['revenue'])

        # Create sunburst
        fig = go.Figure(go.Sunburst(
            labels=labels,
            parents=parents,
            values=values,
            hovertemplate='<b>%{label}</b><br>Revenue: %{value:,.0f} CZK<extra></extra>',
            marker=dict(
                colorscale='Viridis'
            )
        ))

        fig.update_layout(
            title='Revenue Sunburst: Categories → Products',
            template='plotly_white',
            height=600
        )

        return fig

    def plot_category_icicle(self) -> go.Figure:
        """
        Plot icicle chart of categories and products.

        Returns:
            Plotly icicle figure
        """
        # Get product sales data
        product_sales = self.loader.get_product_sales_data()

        # Aggregate by product
        product_revenue = product_sales.groupby(['category_name', 'product_name']).agg({
            'total_price': 'sum'
        }).reset_index()
        product_revenue.columns = ['category', 'product', 'revenue']

        # Build hierarchical data with proper structure for icicle
        labels = ["All Categories"]
        parents = [""]
        values = [product_revenue['revenue'].sum()]

        # Add categories with their total revenue
        category_totals = product_revenue.groupby('category')['revenue'].sum()
        for cat, total in category_totals.items():
            labels.append(cat)
            parents.append("All Categories")
            values.append(total)

        # Add products
        for _, row in product_revenue.iterrows():
            labels.append(row['product'])
            parents.append(row['category'])
            values.append(row['revenue'])

        # Create icicle
        fig = go.Figure(go.Icicle(
            labels=labels,
            parents=parents,
            values=values,
            hovertemplate='<b>%{label}</b><br>Revenue: %{value:,.0f} CZK<extra></extra>',
            marker=dict(
                colorscale='Blues'
            )
        ))

        fig.update_layout(
            title='Revenue Icicle: Categories → Products',
            template='plotly_white',
            height=500
        )

        return fig

    # ==========================================
    # SANKEY DIAGRAMS
    # ==========================================

    def plot_customer_journey_sankey(self) -> go.Figure:
        """
        Plot Sankey diagram of customer journey.
        Shows flow: Registration Year → VIP Status → Purchase Frequency

        Returns:
            Plotly Sankey diagram
        """
        customers = self.loader.customers.copy()

        # Extract registration year
        customers['reg_year'] = customers['registration_date'].dt.year.astype(str)

        # Define frequency segments
        def freq_segment(count):
            if count >= 70:
                return 'Very High (70+)'
            elif count >= 60:
                return 'High (60-69)'
            elif count >= 50:
                return 'Medium (50-59)'
            else:
                return 'Low (<50)'

        customers['freq_segment'] = customers['order_count'].apply(freq_segment)
        customers['vip_label'] = customers['vip'].map({True: 'VIP', False: 'Regular'})

        # Create flows
        # Flow 1: Registration Year → VIP Status
        flow1 = customers.groupby(['reg_year', 'vip_label']).size().reset_index(name='count')

        # Flow 2: VIP Status → Frequency Segment
        flow2 = customers.groupby(['vip_label', 'freq_segment']).size().reset_index(name='count')

        # Create node lists
        reg_years = sorted(customers['reg_year'].unique())
        vip_statuses = ['Regular', 'VIP']
        freq_segments = ['Low (<50)', 'Medium (50-59)', 'High (60-69)', 'Very High (70+)']

        all_nodes = reg_years + vip_statuses + freq_segments
        node_dict = {node: idx for idx, node in enumerate(all_nodes)}

        # Build sources, targets, values
        sources = []
        targets = []
        values = []

        # Add flow 1
        for _, row in flow1.iterrows():
            sources.append(node_dict[row['reg_year']])
            targets.append(node_dict[row['vip_label']])
            values.append(row['count'])

        # Add flow 2
        for _, row in flow2.iterrows():
            sources.append(node_dict[row['vip_label']])
            targets.append(node_dict[row['freq_segment']])
            values.append(row['count'])

        # Create Sankey with bright colors for dark theme
        # Brighter, more saturated colors that work on dark backgrounds
        sankey_colors = [
            '#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6',
            '#1abc9c', '#e67e22', '#34495e', '#f1c40f', '#16a085',
            '#c0392b', '#27ae60', '#2980b9', '#8e44ad', '#d35400'
        ]
        node_colors = (sankey_colors * ((len(all_nodes) // len(sankey_colors)) + 1))[:len(all_nodes)]

        fig = go.Figure(data=[go.Sankey(
            node=dict(
                pad=15,
                thickness=20,
                line=dict(color="white", width=0.5),
                label=all_nodes,
                color=node_colors
            ),
            link=dict(
                source=sources,
                target=targets,
                value=values,
                color='rgba(200,200,200,0.3)'
            )
        )])

        fig.update_layout(
            title='Customer Journey: Registration → VIP Status → Purchase Frequency',
            template='plotly_white',
            height=600,
            font=dict(size=12)
        )

        return fig

    def plot_category_payment_sankey(self) -> go.Figure:
        """
        Plot Sankey diagram showing Category → Payment Method flow.

        Returns:
            Plotly Sankey diagram
        """
        # Get order data with category info
        order_items = self.loader.order_items.copy()
        orders = self.loader.orders.copy()
        products = self.loader.products.copy()
        categories = self.loader.categories.copy()

        # Merge to get category for each order
        merged = order_items.merge(products[['product_id', 'category_id']], on='product_id')
        merged = merged.merge(categories[['category_id', 'category_name']], on='category_id')
        merged = merged.merge(orders[['order_id', 'payment_method']], on='order_id')

        # Only delivered orders
        delivered_orders = orders[orders['status'] == 'Delivered']['order_id']
        merged = merged[merged['order_id'].isin(delivered_orders)]

        # Aggregate
        flow = merged.groupby(['category_name', 'payment_method']).agg({
            'total_price': 'sum'
        }).reset_index()

        # Create nodes
        categories = sorted(flow['category_name'].unique())
        payment_methods = sorted(flow['payment_method'].unique())

        all_nodes = categories + payment_methods
        node_dict = {node: idx for idx, node in enumerate(all_nodes)}

        # Build sources, targets, values
        sources = [node_dict[row['category_name']] for _, row in flow.iterrows()]
        targets = [node_dict[row['payment_method']] for _, row in flow.iterrows()]
        values = flow['total_price'].tolist()

        # Create Sankey with bright colors for dark theme
        # Brighter, more saturated colors that work on dark backgrounds
        sankey_colors = [
            '#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6',
            '#1abc9c', '#e67e22', '#34495e', '#f1c40f', '#16a085',
            '#c0392b', '#27ae60', '#2980b9', '#8e44ad', '#d35400'
        ]
        node_colors = (sankey_colors * ((len(all_nodes) // len(sankey_colors)) + 1))[:len(all_nodes)]

        fig = go.Figure(data=[go.Sankey(
            node=dict(
                pad=15,
                thickness=20,
                line=dict(color="white", width=0.5),
                label=all_nodes,
                color=node_colors
            ),
            link=dict(
                source=sources,
                target=targets,
                value=values,
                color='rgba(200,200,200,0.3)'
            )
        )])

        fig.update_layout(
            title='Product Category → Payment Method Flow',
            template='plotly_white',
            height=500,
            font=dict(size=11)
        )

        return fig

    # ==========================================
    # CORRELATION MATRIX
    # ==========================================

    def plot_product_correlation_matrix(self) -> go.Figure:
        """
        Plot correlation matrix of product features.

        Returns:
            Plotly heatmap with correlations
        """
        products = self.loader.products.copy()

        # Select numeric columns
        numeric_cols = ['price', 'cost', 'stock', 'rating']
        corr_matrix = products[numeric_cols].corr()

        # Create heatmap
        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=corr_matrix.values,
            texttemplate='%{text:.2f}',
            textfont={"size": 14},
            hovertemplate='%{y} vs %{x}<br>Correlation: %{z:.3f}<extra></extra>'
        ))

        fig.update_layout(
            title='Product Features Correlation Matrix',
            xaxis_title='Feature',
            yaxis_title='Feature',
            template='plotly_white',
            height=500,
            width=550
        )

        return fig

    def plot_customer_metrics_correlation(self) -> go.Figure:
        """
        Plot correlation matrix of customer metrics.

        Returns:
            Plotly heatmap with correlations
        """
        customers = self.loader.customers.copy()

        # Select numeric columns
        numeric_cols = ['age', 'total_spent', 'order_count']
        corr_matrix = customers[numeric_cols].corr()

        # Create labels
        labels = ['Age', 'Total Spent', 'Order Count']

        # Create heatmap
        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=labels,
            y=labels,
            colorscale='RdBu',
            zmid=0,
            text=corr_matrix.values,
            texttemplate='%{text:.2f}',
            textfont={"size": 14},
            hovertemplate='%{y} vs %{x}<br>Correlation: %{z:.3f}<extra></extra>'
        ))

        fig.update_layout(
            title='Customer Metrics Correlation Matrix',
            xaxis_title='Metric',
            yaxis_title='Metric',
            template='plotly_white',
            height=500,
            width=550
        )

        return fig

    # ==========================================
    # RFM SEGMENT ANALYSIS
    # ==========================================

    def plot_rfm_segments_comparison(self) -> go.Figure:
        """
        Plot RFM segments comparison with multiple metrics.

        Returns:
            Plotly figure with subplots
        """
        rfm = self.analytics.calculate_rfm()
        rfm_summary = self.analytics.get_rfm_summary(rfm)

        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Customer Count by Segment', 'Average Recency',
                          'Average Frequency', 'Average Monetary Value'),
            specs=[[{'type': 'bar'}, {'type': 'bar'}],
                   [{'type': 'bar'}, {'type': 'bar'}]]
        )

        # Sort by customer count for better visualization
        rfm_summary = rfm_summary.sort_values('customer_count', ascending=True)

        # Customer count
        fig.add_trace(
            go.Bar(y=rfm_summary['segment'], x=rfm_summary['customer_count'],
                   orientation='h', marker_color=self.colors['primary'],
                   showlegend=False),
            row=1, col=1
        )

        # Average recency (lower is better)
        fig.add_trace(
            go.Bar(y=rfm_summary['segment'], x=rfm_summary['avg_recency'],
                   orientation='h', marker_color=self.colors['danger'],
                   showlegend=False),
            row=1, col=2
        )

        # Average frequency
        fig.add_trace(
            go.Bar(y=rfm_summary['segment'], x=rfm_summary['avg_frequency'],
                   orientation='h', marker_color=self.colors['success'],
                   showlegend=False),
            row=2, col=1
        )

        # Average monetary
        fig.add_trace(
            go.Bar(y=rfm_summary['segment'], x=rfm_summary['avg_monetary'],
                   orientation='h', marker_color=self.colors['warning'],
                   showlegend=False),
            row=2, col=2
        )

        fig.update_xaxes(title_text="Count", row=1, col=1)
        fig.update_xaxes(title_text="Days", row=1, col=2)
        fig.update_xaxes(title_text="Orders", row=2, col=1)
        fig.update_xaxes(title_text="CZK", row=2, col=2)

        fig.update_layout(
            title_text='RFM Segments Analysis',
            template='plotly_white',
            height=700,
            showlegend=False
        )

        return fig


# Convenience function
def create_visualizations(analytics) -> EcommerceVisualizations:
    """
    Create visualizations instance.

    Args:
        analytics: EcommerceAnalytics instance

    Returns:
        EcommerceVisualizations instance
    """
    return EcommerceVisualizations(analytics)
