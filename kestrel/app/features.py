"""Feature building. Only information available at dispatch is used.
Dropped on purpose (leakage / not available at dispatch): last_service_event_type,
pickup_scheduled_at, source. See memo + README."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
CATS = ["family","sales_channel","payment_mode","state","city"]
NUM = ["discount_pct","qty","net_value","price_ratio","promised_delivery_days","no_address","is_gift",
       "customer_prior_orders","customer_prior_returns","prior_return_rate","shield","tenure_days",
       "hour","dow","list_price_inr","warranty_months","product_age_days","unit_value"]

def load_refs():
    return pd.read_csv(D/"customers.csv"), pd.read_csv(D/"products.csv")

def fix_value(df, prod):
    """Oct-2025 gateway stored values x100. Detect by ratio to list price, fix rather than trust."""
    m = df.merge(prod[["sku","list_price_inr"]], on="sku", how="left")
    expected = m.list_price_inr * df.qty.values * (1 - df.discount_pct.values/100)
    ratio = (df.order_value_inr.values / expected.values)
    return np.where(ratio > 50, df.order_value_inr.values/100, df.order_value_inr.values)

def build(df, cust, prod):
    df = df.copy()
    df["order_placed_at"] = pd.to_datetime(df["order_placed_at"])
    df["net_value"] = fix_value(df, prod)
    df = df.merge(cust, on="customer_id", how="left").merge(prod, on="sku", how="left")
    df["shield"] = (df.shield_member == "Y").astype(int)
    df["is_gift"] = (df.is_gift == "Y").astype(int)
    df["no_address"] = (df.delivery_pincode.astype(str).str.zfill(6) == "000000").astype(int)
    df["prior_return_rate"] = df.customer_prior_returns / df.customer_prior_orders.replace(0, np.nan)
    df["tenure_days"] = (df.order_placed_at - pd.to_datetime(df.signup_date)).dt.days
    df["hour"] = df.order_placed_at.dt.hour; df["dow"] = df.order_placed_at.dt.dayofweek
    df["product_age_days"] = (df.order_placed_at - pd.to_datetime(df.launch_date)).dt.days
    df["price_ratio"] = df.net_value / (df.list_price_inr * df.qty)
    df["unit_value"] = df.net_value / df.qty
    for c in CATS: df[c] = df[c].fillna("NA").astype("category")
    return df
