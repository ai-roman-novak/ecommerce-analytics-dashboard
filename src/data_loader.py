"""
Data Loader Module
Loads and prepares CSV data for e-commerce analytics.
"""

import pandas as pd
import os
from typing import Dict, Tuple
from datetime import datetime


class EcommerceDataLoader:
    """
    Loads and manages e-commerce data from CSV files.

    Attributes:
        data_dir (str): Path to directory containing CSV files
        categories (pd.DataFrame): Product categories data
        products (pd.DataFrame): Products catalog
        customers (pd.DataFrame): Customer database
        orders (pd.DataFrame): Order history
        order_items (pd.DataFrame): Order line items
    """

    def __init__(self, data_dir: str = "data"):
        """
        Initialize data loader.

        Args:
            data_dir (str): Path to directory with CSV files
        """
        self.data_dir = data_dir
        self.categories = None
        self.products = None
        self.customers = None
        self.orders = None
        self.order_items = None

    def load_all(self) -> Dict[str, pd.DataFrame]:
        """
        Load all CSV files and return as dictionary.

        Returns:
            Dict with all dataframes: {
                'categories': DataFrame,
                'products': DataFrame,
                'customers': DataFrame,
                'orders': DataFrame,
                'order_items': DataFrame
            }
        """
        print("📂 Loading data from CSV files...")

        # Load each CSV file
        self.categories = self._load_categories()
        self.products = self._load_products()
        self.customers = self._load_customers()
        self.orders = self._load_orders()
        self.order_items = self._load_order_items()

        print("✅ All data loaded successfully!\n")

        # Print summary
        self._print_summary()

        return {
            'categories': self.categories,
            'products': self.products,
            'customers': self.customers,
            'orders': self.orders,
            'order_items': self.order_items
        }

    def _load_categories(self) -> pd.DataFrame:
        """Load categories CSV."""
        filepath = os.path.join(self.data_dir, "categories_EN.csv")
        df = pd.read_csv(filepath)

        # Fill NaN in parent_id with empty string
        df['parent_id'] = df['parent_id'].fillna('')

        print(f"✓ Categories: {len(df)} records")
        return df

    def _load_products(self) -> pd.DataFrame:
        """Load products CSV."""
        filepath = os.path.join(self.data_dir, "products_EN.csv")
        df = pd.read_csv(filepath)

        # Ensure numeric columns are correct type
        df['price'] = df['price'].astype(float)
        df['cost'] = df['cost'].astype(float)
        df['stock'] = df['stock'].astype(int)
        df['rating'] = df['rating'].astype(float)

        print(f"✓ Products: {len(df)} records")
        return df

    def _load_customers(self) -> pd.DataFrame:
        """Load customers CSV."""
        filepath = os.path.join(self.data_dir, "customers_EN.csv")
        df = pd.read_csv(filepath)

        # Convert dates
        df['registration_date'] = pd.to_datetime(df['registration_date'])

        # Ensure numeric columns
        df['age'] = df['age'].astype(int)
        df['total_spent'] = df['total_spent'].astype(float)
        df['order_count'] = df['order_count'].astype(int)
        df['vip'] = df['vip'].astype(bool)

        print(f"✓ Customers: {len(df)} records")
        return df

    def _load_orders(self) -> pd.DataFrame:
        """Load orders CSV."""
        filepath = os.path.join(self.data_dir, "orders_EN.csv")
        df = pd.read_csv(filepath)

        # Convert dates and times
        df['order_date'] = pd.to_datetime(df['order_date'])
        df['order_time'] = pd.to_datetime(df['order_time'], format='%H:%M').dt.time

        # Ensure numeric columns
        df['subtotal'] = df['subtotal'].astype(float)
        df['discount'] = df['discount'].astype(float)
        df['total'] = df['total'].astype(float)

        # Add helper columns
        df['year'] = df['order_date'].dt.year
        df['month'] = df['order_date'].dt.month
        df['day_of_week'] = df['order_date'].dt.day_name()
        df['hour'] = pd.to_datetime(df['order_time'].astype(str)).dt.hour

        print(f"✓ Orders: {len(df)} records")
        return df

    def _load_order_items(self) -> pd.DataFrame:
        """Load order items CSV."""
        filepath = os.path.join(self.data_dir, "order_items_EN.csv")
        df = pd.read_csv(filepath)

        # Ensure numeric columns
        df['quantity'] = df['quantity'].astype(int)
        df['unit_price'] = df['unit_price'].astype(float)
        df['total_price'] = df['total_price'].astype(float)

        print(f"✓ Order items: {len(df)} records")
        return df

    def _print_summary(self):
        """Print data summary."""
        print("\n" + "="*60)
        print("📊 DATA SUMMARY")
        print("="*60)

        if self.orders is not None:
            date_range = f"{self.orders['order_date'].min().date()} to {self.orders['order_date'].max().date()}"
            total_revenue = self.orders['total'].sum()
            avg_order = self.orders['total'].mean()

            print(f"\n🗓️  Period: {date_range}")
            print(f"💰 Total Revenue: {total_revenue:,.0f} CZK")
            print(f"💵 Average Order: {avg_order:,.0f} CZK")
            print(f"📦 Total Orders: {len(self.orders):,}")
            print(f"👥 Total Customers: {len(self.customers):,}")
            print(f"🛍️  Total Products: {len(self.products):,}")
            print(f"📂 Categories: {len(self.categories):,}")

        print("\n" + "="*60 + "\n")

    def get_merged_order_data(self) -> pd.DataFrame:
        """
        Get merged data combining orders with customer and product info.

        Returns:
            DataFrame with orders merged with customers
        """
        # Merge orders with customers
        merged = self.orders.merge(
            self.customers[['customer_id', 'first_name', 'last_name', 'city', 'vip']],
            on='customer_id',
            how='left'
        )

        return merged

    def get_product_sales_data(self) -> pd.DataFrame:
        """
        Get product sales data with category information.

        Returns:
            DataFrame with product sales aggregated
        """
        # Merge order_items with products
        merged = self.order_items.merge(
            self.products[['product_id', 'category_id', 'price', 'rating', 'supplier']],
            on='product_id',
            how='left'
        )

        # Add category names
        merged = merged.merge(
            self.categories[['category_id', 'category_name']],
            on='category_id',
            how='left'
        )

        return merged


# Convenience function for quick loading
def load_data(data_dir: str = "data") -> Dict[str, pd.DataFrame]:
    """
    Quick function to load all data.

    Args:
        data_dir (str): Path to data directory

    Returns:
        Dictionary with all dataframes

    Example:
        >>> data = load_data()
        >>> orders = data['orders']
        >>> customers = data['customers']
    """
    loader = EcommerceDataLoader(data_dir)
    return loader.load_all()
