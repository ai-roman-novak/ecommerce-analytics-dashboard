"""
Analytics Module
Business analytics and metrics for e-commerce data.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple


class EcommerceAnalytics:
    """
    Analytics engine for e-commerce data.

    Provides various analytical functions for business insights.
    """

    def __init__(self, data_loader):
        """
        Initialize analytics with data loader.

        Args:
            data_loader: Instance of EcommerceDataLoader with loaded data
        """
        self.loader = data_loader
        self.categories = data_loader.categories
        self.products = data_loader.products
        self.customers = data_loader.customers
        self.orders = data_loader.orders
        self.order_items = data_loader.order_items

    # ==========================================
    # BASIC METRICS
    # ==========================================

    def get_basic_metrics(self) -> Dict[str, float]:
        """
        Calculate basic business metrics.

        Returns:
            Dictionary with key metrics:
            - total_revenue
            - total_orders
            - total_customers
            - avg_order_value
            - avg_customer_value
        """
        metrics = {
            'total_revenue': self.orders['total'].sum(),
            'total_orders': len(self.orders),
            'total_customers': len(self.customers),
            'avg_order_value': self.orders['total'].mean(),
            'avg_customer_value': self.customers['total_spent'].mean(),
            'total_products': len(self.products),
            'total_categories': len(self.categories[self.categories['parent_id'] == '']),
            'vip_customers': self.customers['vip'].sum(),
            'delivered_orders': len(self.orders[self.orders['status'] == 'Delivered']),
            'cancelled_orders': len(self.orders[self.orders['status'] == 'Cancelled'])
        }

        # Add percentage calculations
        metrics['delivery_rate'] = (metrics['delivered_orders'] / metrics['total_orders']) * 100
        metrics['cancellation_rate'] = (metrics['cancelled_orders'] / metrics['total_orders']) * 100
        metrics['vip_rate'] = (metrics['vip_customers'] / metrics['total_customers']) * 100

        return metrics

    def get_revenue_by_period(self, period: str = 'M') -> pd.DataFrame:
        """
        Get revenue aggregated by time period.

        Args:
            period: Pandas frequency string ('D'=daily, 'W'=weekly, 'M'=monthly, 'Y'=yearly)

        Returns:
            DataFrame with period and revenue
        """
        df = self.orders.copy()
        df = df[df['status'] == 'Delivered']  # Only delivered orders

        revenue_by_period = df.groupby(df['order_date'].dt.to_period(period)).agg({
            'total': 'sum',
            'order_id': 'count'
        }).reset_index()

        revenue_by_period.columns = ['period', 'revenue', 'order_count']
        revenue_by_period['period'] = revenue_by_period['period'].astype(str)

        return revenue_by_period

    # ==========================================
    # RFM ANALYSIS
    # ==========================================

    def calculate_rfm(self, reference_date: datetime = None) -> pd.DataFrame:
        """
        Calculate RFM (Recency, Frequency, Monetary) scores for customers.

        Args:
            reference_date: Date to calculate recency from (default: max order date)

        Returns:
            DataFrame with customer_id and RFM scores
        """
        if reference_date is None:
            reference_date = self.orders['order_date'].max()

        # Only delivered orders
        delivered_orders = self.orders[self.orders['status'] == 'Delivered'].copy()

        # Calculate RFM metrics
        rfm = delivered_orders.groupby('customer_id').agg({
            'order_date': lambda x: (reference_date - x.max()).days,  # Recency
            'order_id': 'count',  # Frequency
            'total': 'sum'  # Monetary
        }).reset_index()

        rfm.columns = ['customer_id', 'recency', 'frequency', 'monetary']

        # Calculate RFM scores (1-5, where 5 is best)
        rfm['R_score'] = pd.qcut(rfm['recency'], q=5, labels=[5, 4, 3, 2, 1], duplicates='drop')
        rfm['F_score'] = pd.qcut(rfm['frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')
        rfm['M_score'] = pd.qcut(rfm['monetary'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')

        # Convert to numeric
        rfm['R_score'] = rfm['R_score'].astype(int)
        rfm['F_score'] = rfm['F_score'].astype(int)
        rfm['M_score'] = rfm['M_score'].astype(int)

        # Calculate RFM score (combined)
        rfm['RFM_score'] = rfm['R_score'] + rfm['F_score'] + rfm['M_score']

        # Assign segments
        rfm['segment'] = rfm.apply(self._assign_rfm_segment, axis=1)

        # Merge with customer info
        rfm = rfm.merge(
            self.customers[['customer_id', 'first_name', 'last_name', 'city', 'vip']],
            on='customer_id',
            how='left'
        )

        return rfm

    def _assign_rfm_segment(self, row) -> str:
        """
        Assign customer segment based on RFM scores.

        Args:
            row: DataFrame row with R_score, F_score, M_score

        Returns:
            Segment name
        """
        r, f, m = row['R_score'], row['F_score'], row['M_score']

        # Champions: Bought recently, buy often, spend the most
        if r >= 4 and f >= 4 and m >= 4:
            return 'Champions'

        # Loyal: Spend good money, buy often
        elif f >= 4 and m >= 4:
            return 'Loyal Customers'

        # Potential Loyalist: Recent customers, spent good amount
        elif r >= 4 and m >= 3:
            return 'Potential Loyalist'

        # New Customers: Recent shoppers, but low frequency/monetary
        elif r >= 4 and f <= 2:
            return 'New Customers'

        # Promising: Recent shoppers, spent decent amount
        elif r >= 3 and m >= 3:
            return 'Promising'

        # Need Attention: Above average recency, frequency, monetary
        elif r >= 3 and f >= 3 and m >= 3:
            return 'Need Attention'

        # About to Sleep: Below average recency, frequency, monetary
        elif r <= 2 and f <= 2 and m <= 2:
            return 'About to Sleep'

        # At Risk: Spent big money, purchased often, but long time ago
        elif f >= 3 and m >= 3 and r <= 2:
            return 'At Risk'

        # Can't Lose Them: Made big purchases, haven't returned for long time
        elif f >= 4 and m >= 4 and r <= 1:
            return "Can't Lose Them"

        # Hibernating: Last purchase long ago, low spenders
        elif r <= 2 and f <= 2:
            return 'Hibernating'

        # Lost: Lowest recency, frequency, monetary
        elif r <= 1:
            return 'Lost'

        else:
            return 'Others'

    def get_rfm_summary(self, rfm_df: pd.DataFrame = None) -> pd.DataFrame:
        """
        Get summary statistics by RFM segment.

        Args:
            rfm_df: RFM DataFrame (if None, will calculate)

        Returns:
            DataFrame with segment statistics
        """
        if rfm_df is None:
            rfm_df = self.calculate_rfm()

        summary = rfm_df.groupby('segment').agg({
            'customer_id': 'count',
            'recency': 'mean',
            'frequency': 'mean',
            'monetary': 'mean',
            'RFM_score': 'mean'
        }).reset_index()

        summary.columns = ['segment', 'customer_count', 'avg_recency', 'avg_frequency',
                          'avg_monetary', 'avg_rfm_score']

        # Calculate percentage
        summary['percentage'] = (summary['customer_count'] / summary['customer_count'].sum()) * 100

        # Sort by RFM score
        summary = summary.sort_values('avg_rfm_score', ascending=False)

        return summary

    # ==========================================
    # SEASONALITY & TRENDS
    # ==========================================

    def detect_seasonality(self) -> Dict[str, pd.DataFrame]:
        """
        Detect seasonal patterns in sales data.

        Returns:
            Dictionary with different seasonality views:
            - by_month: Average revenue by month
            - by_day_of_week: Average revenue by day of week
            - by_hour: Average revenue by hour
            - monthly_comparison: Year-over-year monthly comparison
        """
        delivered = self.orders[self.orders['status'] == 'Delivered'].copy()

        # By month
        by_month = delivered.groupby(delivered['order_date'].dt.month).agg({
            'total': ['mean', 'sum', 'count']
        }).reset_index()
        by_month.columns = ['month', 'avg_revenue', 'total_revenue', 'order_count']
        by_month['month_name'] = pd.to_datetime(by_month['month'], format='%m').dt.month_name()

        # By day of week
        by_day = delivered.groupby(delivered['order_date'].dt.day_name()).agg({
            'total': ['mean', 'sum', 'count']
        }).reset_index()
        by_day.columns = ['day_of_week', 'avg_revenue', 'total_revenue', 'order_count']

        # Order days correctly
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        by_day['day_of_week'] = pd.Categorical(by_day['day_of_week'], categories=day_order, ordered=True)
        by_day = by_day.sort_values('day_of_week')

        # By hour
        by_hour = delivered.groupby('hour').agg({
            'total': ['mean', 'sum', 'count']
        }).reset_index()
        by_hour.columns = ['hour', 'avg_revenue', 'total_revenue', 'order_count']

        # Monthly comparison (year over year)
        delivered['year_month'] = delivered['order_date'].dt.to_period('M')
        monthly_comparison = delivered.groupby(['year', 'month']).agg({
            'total': 'sum',
            'order_id': 'count'
        }).reset_index()
        monthly_comparison.columns = ['year', 'month', 'revenue', 'order_count']

        return {
            'by_month': by_month,
            'by_day_of_week': by_day,
            'by_hour': by_hour,
            'monthly_comparison': monthly_comparison
        }

    # ==========================================
    # PRODUCT ANALYTICS
    # ==========================================

    def get_top_products(self, n: int = 10, metric: str = 'revenue') -> pd.DataFrame:
        """
        Get top N products by specified metric.

        Args:
            n: Number of top products to return
            metric: 'revenue' or 'quantity'

        Returns:
            DataFrame with top products
        """
        # Get product sales data
        product_sales = self.order_items.groupby('product_id').agg({
            'total_price': 'sum',
            'quantity': 'sum'
        }).reset_index()

        product_sales.columns = ['product_id', 'revenue', 'quantity_sold']

        # Merge with product info
        top_products = product_sales.merge(
            self.products[['product_id', 'product_name', 'category_id', 'price', 'rating', 'supplier']],
            on='product_id',
            how='left'
        )

        # Add category name
        top_products = top_products.merge(
            self.categories[['category_id', 'category_name']],
            on='category_id',
            how='left'
        )

        # Sort by metric
        if metric == 'revenue':
            top_products = top_products.sort_values('revenue', ascending=False)
        else:
            top_products = top_products.sort_values('quantity_sold', ascending=False)

        return top_products.head(n)

    def get_category_performance(self) -> pd.DataFrame:
        """
        Get performance metrics by category.

        Returns:
            DataFrame with category performance
        """
        # Get product sales with category
        product_sales = self.loader.get_product_sales_data()

        # Aggregate by category
        category_perf = product_sales.groupby(['category_id', 'category_name']).agg({
            'total_price': 'sum',
            'quantity': 'sum',
            'product_id': 'nunique'
        }).reset_index()

        category_perf.columns = ['category_id', 'category_name', 'revenue',
                                 'quantity_sold', 'product_count']

        # Calculate average revenue per product
        category_perf['avg_revenue_per_product'] = (
            category_perf['revenue'] / category_perf['product_count']
        )

        # Calculate percentage of total revenue
        category_perf['revenue_percentage'] = (
            category_perf['revenue'] / category_perf['revenue'].sum()
        ) * 100

        # Sort by revenue
        category_perf = category_perf.sort_values('revenue', ascending=False)

        return category_perf

    def get_low_stock_products(self, threshold: int = 20) -> pd.DataFrame:
        """
        Get products with stock below threshold.

        Args:
            threshold: Stock level threshold

        Returns:
            DataFrame with low stock products
        """
        low_stock = self.products[self.products['stock'] < threshold].copy()

        # Add category name
        low_stock = low_stock.merge(
            self.categories[['category_id', 'category_name']],
            on='category_id',
            how='left'
        )

        # Sort by stock level
        low_stock = low_stock.sort_values('stock')

        return low_stock[['product_id', 'product_name', 'category_name',
                         'stock', 'price', 'supplier']]

    # ==========================================
    # CUSTOMER ANALYTICS
    # ==========================================

    def get_customer_segments_by_spending(self) -> pd.DataFrame:
        """
        Segment customers by spending level.

        Returns:
            DataFrame with customer segments
        """
        customers = self.customers.copy()

        # Define spending thresholds (quartiles)
        q25 = customers['total_spent'].quantile(0.25)
        q50 = customers['total_spent'].quantile(0.50)
        q75 = customers['total_spent'].quantile(0.75)

        # Assign segments
        def assign_spending_segment(spent):
            if spent >= q75:
                return 'High Spender'
            elif spent >= q50:
                return 'Medium Spender'
            elif spent >= q25:
                return 'Low Spender'
            else:
                return 'Very Low Spender'

        customers['spending_segment'] = customers['total_spent'].apply(assign_spending_segment)

        # Get segment summary
        segment_summary = customers.groupby('spending_segment').agg({
            'customer_id': 'count',
            'total_spent': ['mean', 'sum'],
            'order_count': 'mean'
        }).reset_index()

        segment_summary.columns = ['segment', 'customer_count', 'avg_spent',
                                   'total_revenue', 'avg_orders']

        # Calculate percentage
        segment_summary['percentage'] = (
            segment_summary['customer_count'] / segment_summary['customer_count'].sum()
        ) * 100

        # Order segments
        segment_order = ['High Spender', 'Medium Spender', 'Low Spender', 'Very Low Spender']
        segment_summary['segment'] = pd.Categorical(
            segment_summary['segment'],
            categories=segment_order,
            ordered=True
        )
        segment_summary = segment_summary.sort_values('segment')

        return segment_summary

    def get_customer_lifetime_value(self) -> pd.DataFrame:
        """
        Calculate Customer Lifetime Value (CLV) metrics.

        Returns:
            DataFrame with CLV calculations
        """
        customers = self.customers.copy()

        # Calculate days since registration
        max_date = self.orders['order_date'].max()
        customers['days_since_registration'] = (
            max_date - customers['registration_date']
        ).dt.days

        # Calculate average order value and frequency
        customers['avg_order_value'] = customers['total_spent'] / customers['order_count']
        customers['orders_per_year'] = (
            customers['order_count'] / customers['days_since_registration']
        ) * 365

        # Calculate CLV (simplified: avg_order_value * orders_per_year * 3 years)
        customers['estimated_clv'] = (
            customers['avg_order_value'] * customers['orders_per_year'] * 3
        )

        # Sort by CLV
        clv_df = customers[['customer_id', 'first_name', 'last_name', 'city',
                           'total_spent', 'order_count', 'avg_order_value',
                           'orders_per_year', 'estimated_clv', 'vip']].copy()

        clv_df = clv_df.sort_values('estimated_clv', ascending=False)

        return clv_df

    # ==========================================
    # BASKET ANALYSIS (BASIC)
    # ==========================================

    def get_frequently_bought_together(self, min_support: int = 5) -> pd.DataFrame:
        """
        Find products frequently bought together (basic version).

        Args:
            min_support: Minimum number of times products must appear together

        Returns:
            DataFrame with product pairs and their frequency
        """
        # Get orders with multiple items
        order_product_counts = self.order_items.groupby('order_id')['product_id'].count()
        multi_item_orders = order_product_counts[order_product_counts > 1].index

        # Filter to multi-item orders (order_items already has product_name from CSV)
        multi_items = self.order_items[self.order_items['order_id'].isin(multi_item_orders)]

        # Create product pairs
        pairs = []
        for order_id in multi_items['order_id'].unique():
            order_data = multi_items[multi_items['order_id'] == order_id]
            products = order_data['product_id'].tolist()
            product_names = order_data['product_name'].tolist()

            # Create all pairs
            for i in range(len(products)):
                for j in range(i + 1, len(products)):
                    pairs.append({
                        'product_1_id': products[i],
                        'product_1_name': product_names[i],
                        'product_2_id': products[j],
                        'product_2_name': product_names[j]
                    })

        # Count pairs
        pairs_df = pd.DataFrame(pairs)
        pair_counts = pairs_df.groupby(['product_1_id', 'product_1_name',
                                        'product_2_id', 'product_2_name']).size().reset_index()
        pair_counts.columns = ['product_1_id', 'product_1_name',
                              'product_2_id', 'product_2_name', 'frequency']

        # Filter by minimum support
        pair_counts = pair_counts[pair_counts['frequency'] >= min_support]

        # Sort by frequency
        pair_counts = pair_counts.sort_values('frequency', ascending=False)

        return pair_counts


# Convenience function
def create_analytics(data_loader) -> EcommerceAnalytics:
    """
    Create analytics instance.

    Args:
        data_loader: EcommerceDataLoader instance with loaded data

    Returns:
        EcommerceAnalytics instance
    """
    return EcommerceAnalytics(data_loader)
