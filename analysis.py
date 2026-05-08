import pandas as pd
import numpy as np
from database import get_expenses


# Load data from database into DataFrame
def load_expenses():
    data = get_expenses()
    columns = ['id', 'date', 'category', 'amount', 'description']
    df = pd.DataFrame(data, columns=columns)

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])

    return df


# ================= BASIC ANALYSIS =================

def total_expense(df):
    return df["amount"].sum()


def category_expense(df):
    return df.groupby('category')['amount'].sum()


def daily_expense(df):
    return df.groupby("date")["amount"].sum()


def monthly_expense(df):
    df["month"] = df["date"].dt.to_period("M")
    return df.groupby('month')["amount"].sum()


# ================= ADVANCED ANALYTICS =================

def highest_spending_category(df):
    if df.empty:
        return None
    return df.groupby("category")["amount"].sum().idxmax()


def avg_daily_expense(df):
    if df.empty:
        return 0
    return df.groupby("date")["amount"].sum().mean()


def top_5_expensive_days(df):
    if df.empty:
        return pd.DataFrame()
    return df.groupby("date")["amount"].sum().sort_values(ascending=False).head(5)


def monthly_growth(df):
    if df.empty:
        return pd.Series()

    monthly = df.groupby(df["date"].dt.to_period("M"))["amount"].sum()
    return monthly.pct_change()


def category_percentage(df):
    if df.empty:
        return pd.Series()

    total = df["amount"].sum()
    category = df.groupby("category")["amount"].sum()
    return (category / total) * 100