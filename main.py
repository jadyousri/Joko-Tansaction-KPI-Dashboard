"""
KPI Dashboard - Streamlit App

Usage Instructions:
- Navigate to the App directory: cd App
- Open a terminal and run: streamlit run main.py
- In the sidebar, upload a CSV file containing your operational data.
- Map the required columns (date, user id, order id, order amount) when prompted.
- Adjust the date range filter if needed.
- The dashboard will display KPIs, charts, and an insights summary.

Expected Columns (you can map custom names via the UI):
- Date/Time column (e.g., date, order_date, timestamp)
- User identifier (e.g., user_id, customer_id)
- Order/Transaction identifier (e.g., order_id, transaction_id)
- Order amount (e.g., amount, total, revenue, price)
"""

from __future__ import annotations

import numpy as np
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from typing import Dict, Optional, Tuple
from scipy import stats


# -----------------------------
# UI helpers and configuration
# -----------------------------
st.set_page_config(page_title="KPI Dashboard", layout="wide")

# Custom CSS to ensure buttons and interactive elements use Joko Green
st.markdown("""
    <style>
        /* Force dark theme - override system preferences */
        :root {
            --background-color: #111111 !important;
            --secondary-background-color: #232323 !important;
            --text-color: #FFFFFF !important;
        }
        
        /* Full page dark background - force everywhere */
        html, body {
            background-color: #111111 !important;
            color: #FFFFFF !important;
        }
        
        .main .block-container {
            background-color: #111111 !important;
            color: #FFFFFF !important;
        }
        
        .stApp {
            background-color: #111111 !important;
            color: #FFFFFF !important;
        }
        
        [data-testid="stAppViewContainer"] {
            background-color: #111111 !important;
            color: #FFFFFF !important;
        }
        
        /* Sidebar dark background */
        [data-testid="stSidebar"] {
            background-color: #232323 !important;
            color: #FFFFFF !important;
        }
        
        [data-testid="stSidebar"] > div:first-child {
            background-color: #232323 !important;
        }
        
        /* All text elements white */
        h1, h2, h3, h4, h5, h6, p, span, div, label {
            color: #FFFFFF !important;
        }
        
        /* Input fields dark background */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea,
        .stSelectbox > div > div > div,
        .stMultiSelect > div > div > div {
            background-color: #232323 !important;
            color: #FFFFFF !important;
            border-color: #444444 !important;
        }
        
        /* Date input dark */
        .stDateInput > div > div > input {
            background-color: #232323 !important;
            color: #FFFFFF !important;
            border-color: #444444 !important;
        }
        
        /* File uploader dark */
        .stFileUploader > div {
            background-color: #232323 !important;
            border-color: #444444 !important;
        }
        
        .stFileUploader > div > div {
            background-color: #232323 !important;
            color: #FFFFFF !important;
        }
        
        /* Tabs dark */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #111111 !important;
        }
        
        .stTabs [data-baseweb="tab"] {
            color: #FFFFFF !important;
            background-color: #232323 !important;
        }
        
        .stTabs [aria-selected="true"] {
            background-color: #111111 !important;
            color: #32CD32 !important;
        }
        
        /* Dataframe dark */
        .stDataFrame {
            background-color: #232323 !important;
        }
        
        /* Metric cards dark */
        [data-testid="stMetricContainer"] {
            background-color: #232323 !important;
            border: 1px solid #444444 !important;
        }
        
        [data-testid="stMetricValue"] {
            color: #32CD32 !important;
        }
        
        [data-testid="stMetricLabel"] {
            color: #FFFFFF !important;
        }
        
        /* Text area dark */
        .stTextArea > div > div > textarea {
            background-color: #232323 !important;
            color: #FFFFFF !important;
        }
        
        /* Warning/Info boxes dark */
        .stAlert {
            background-color: #232323 !important;
            border-color: #444444 !important;
        }
        
        /* Caption and markdown text white */
        .stMarkdown, .stCaption {
            color: #FFFFFF !important;
        }
        
        /* Force dark theme on all BaseWeb components (used by Streamlit) */
        [data-baseweb="select"] {
            background-color: #232323 !important;
            color: #FFFFFF !important;
        }
        
        [data-baseweb="popover"] {
            background-color: #232323 !important;
            color: #FFFFFF !important;
        }
        
        [data-baseweb="menu"] {
            background-color: #232323 !important;
            color: #FFFFFF !important;
        }
        
        [data-baseweb="menu"] > div {
            background-color: #232323 !important;
            color: #FFFFFF !important;
        }
        
        /* Dropdown options dark */
        [data-baseweb="option"] {
            background-color: #232323 !important;
            color: #FFFFFF !important;
        }
        
        [data-baseweb="option"]:hover {
            background-color: #333333 !important;
        }
        
        /* Radio buttons dark */
        [data-baseweb="radio"] {
            background-color: transparent !important;
        }
        
        [data-baseweb="radio"] label {
            color: #FFFFFF !important;
        }
        
        /* Checkbox dark */
        [data-baseweb="checkbox"] {
            background-color: transparent !important;
        }
        
        [data-baseweb="checkbox"] label {
            color: #FFFFFF !important;
        }
        
        /* Toggle dark */
        [data-baseweb="switch"] {
            background-color: #444444 !important;
        }
        
        /* Header and title text white */
        header, .stHeader {
            background-color: #111111 !important;
            color: #FFFFFF !important;
        }
        
        /* All divs and containers dark */
        div[class*="st"] {
            color: #FFFFFF !important;
        }
        
        /* Plotly charts container dark */
        .js-plotly-plot {
            background-color: #111111 !important;
        }
        
        /* Primary button color */
        .stButton > button {
            background-color: #32CD32 !important;
            color: white !important;
            border: none !important;
            font-weight: 500 !important;
        }
        .stButton > button:hover {
            background-color: #28B828 !important;
            border-color: #28B828 !important;
        }
        
        /* Toggle/checkbox accent color */
        .stCheckbox input[type="checkbox"]:checked + label {
            color: #32CD32 !important;
        }
        
        /* Toggle switch */
        .stToggle label {
            color: #32CD32 !important;
        }
        
        /* Selectbox and multiselect focus */
        .stSelectbox > div > div {
            border-color: #32CD32 !important;
        }
        .stSelectbox > div > div:focus-within {
            border-color: #32CD32 !important;
            box-shadow: 0 0 0 2px rgba(50, 205, 50, 0.2) !important;
        }
        
        /* Multiselect */
        .stMultiSelect > div > div {
            border-color: #32CD32 !important;
        }
        .stMultiSelect > div > div:focus-within {
            border-color: #32CD32 !important;
            box-shadow: 0 0 0 2px rgba(50, 205, 50, 0.2) !important;
        }
        
        /* Multiselect selected tags/chips - make them green */
        .stMultiSelect [data-baseweb="tag"] {
            background-color: #32CD32 !important;
            color: white !important;
        }
        
        /* BaseWeb tag styling for multiselect */
        div[data-baseweb="tag"] {
            background-color: #32CD32 !important;
            color: white !important;
        }
        
        /* Target selected items in multiselect */
        span[data-baseweb="tag"] {
            background-color: #32CD32 !important;
            color: white !important;
        }
        
        /* More specific targeting for multiselect tags */
        .stMultiSelect div[role="listbox"] [data-baseweb="tag"],
        .stMultiSelect [data-baseweb="popover"] [data-baseweb="tag"] {
            background-color: #32CD32 !important;
            color: white !important;
        }
        
        /* Target all tags in the multiselect container */
        [data-baseweb="select"] [data-baseweb="tag"] {
            background-color: #32CD32 !important;
            color: white !important;
        }
        
        /* Radio button selected */
        .stRadio > div > label[data-baseweb="radio"] > div[aria-checked="true"] {
            background-color: #32CD32 !important;
        }
        
        /* File uploader button */
        .stFileUploader > div > button {
            background-color: #32CD32 !important;
            color: white !important;
        }
        
        /* Date input focus */
        .stDateInput > div > div > input:focus {
            border-color: #32CD32 !important;
            box-shadow: 0 0 0 2px rgba(50, 205, 50, 0.2) !important;
        }
        
        /* Metric cards accent */
        [data-testid="stMetricValue"] {
            color: #32CD32 !important;
        }
    </style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_csv(file) -> pd.DataFrame:
    """Load a CSV file into a DataFrame with low-memory heuristics."""
    df = pd.read_csv(file)
    return df


def multiselect_with_select_all(label: str, options: list, default: Optional[list] = None, key: Optional[str] = None) -> list:
    """Create a multiselect widget with Select All / Deselect All buttons.
    
    Args:
        label: Label for the multiselect
        options: List of options to choose from
        default: Default selected options (if None, all options are selected by default)
        key: Unique key for the widget (required for buttons to work properly)
    
    Returns:
        List of selected options
    """
    if default is None:
        default = options.copy()
    
    # Create a unique key if not provided
    if key is None:
        key = f"multiselect_{label.replace(' ', '_').lower()}"
    
    # Initialize session state if not exists
    if key not in st.session_state:
        st.session_state[key] = default
    
    # Create columns for buttons
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if st.button("✅ Select All", key=f"{key}_select_all", use_container_width=True):
            st.session_state[key] = options.copy()
            st.rerun()
    
    with col2:
        if st.button("❌ Deselect All", key=f"{key}_deselect_all", use_container_width=True):
            st.session_state[key] = []
            st.rerun()
    
    # Create the multiselect using session state (when key is provided, default is ignored)
    selected = st.multiselect(
        label,
        options=options,
        key=key
    )
    
    return selected


def try_parse_datetime(series: pd.Series) -> pd.Series:
    """Attempt to parse a series into datetime; return original if parsing fails widely."""
    parsed = pd.to_datetime(series, errors="coerce", infer_datetime_format=True)
    # If most values became NaT, keep original
    if parsed.notna().mean() < 0.5:
        return series
    return parsed


def normalize_numeric(series: pd.Series) -> pd.Series:
    """Convert numeric-like strings to floats; keep existing numeric as-is."""
    if pd.api.types.is_numeric_dtype(series):
        return series.astype(float)
    # Remove common thousand separators and currency symbols
    cleaned = (
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("$", "", regex=False)
        .str.replace("€", "", regex=False)
        .str.replace("£", "", regex=False)
        .str.strip()
    )
    numeric = pd.to_numeric(cleaned, errors="coerce")
    return numeric


def get_default_column_guesses(columns: pd.Index) -> Dict[str, Optional[str]]:
    """Heuristically guess key columns by common names."""
    lower = {c.lower(): c for c in columns}

    date_candidates = [
        "date",
        "order_date",
        "created_at",
        "timestamp",
        "datetime",
        "time",
    ]
    user_candidates = [
        "user_id",
        "userid",
        "customer_id",
        "client_id",
        "account_id",
    ]
    order_candidates = [
        "order_id",
        "transaction_id",
        "orderid",
        "txn_id",
        "purchase_id",
    ]
    amount_candidates = [
        "amount",
        "total",
        "revenue",
        "order_value",
        "price",
        "value",
    ]

    def pick(cands):
        for cand in cands:
            if cand in lower:
                return lower[cand]
        return None

    guesses = {
        "date": pick(date_candidates),
        "user": pick(user_candidates),
        "order": pick(order_candidates),
        "amount": pick(amount_candidates),
    }
    return guesses


def clean_and_prepare(
    df: pd.DataFrame,
    col_date: str,
    col_user: str,
    col_order: str,
    col_amount: str,
) -> pd.DataFrame:
    """Prepare the dataset: type conversions, NA handling, and canonical columns.

    - Parses date column to datetime
    - Normalizes amount to float
    - Drops rows missing required fields
    - Adds canonical columns: date, user_id, order_id, amount
    - Adds a date-only column for grouping
    """
    df = df.copy()

    # Parse date
    df[col_date] = try_parse_datetime(df[col_date])

    # Normalize amount
    df[col_amount] = normalize_numeric(df[col_amount])

    # Drop rows missing required fields
    required = [col_date, col_user, col_order, col_amount]
    df = df.dropna(subset=required)

    # Coerce dtypes
    df[col_user] = df[col_user].astype(str)
    df[col_order] = df[col_order].astype(str)

    # Canonical columns
    df = df.rename(
        columns={
            col_date: "date_time",
            col_user: "user_id",
            col_order: "order_id",
            col_amount: "amount",
        }
    )
    if not pd.api.types.is_datetime64_any_dtype(df["date_time"]):
        # Final attempt to parse if heuristics didn't work
        df["date_time"] = pd.to_datetime(df["date_time"], errors="coerce")
        df = df.dropna(subset=["date_time"])  # ensure valid dates

    # Add date for daily grouping
    df["date"] = df["date_time"].dt.date

    return df


def filter_by_date_range(df: pd.DataFrame, date_min, date_max) -> pd.DataFrame:
    """Filter rows by inclusive date range using the daily-date column."""
    mask = (df["date"] >= date_min) & (df["date"] <= date_max)
    return df.loc[mask]


def split_periods(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Split the filtered dataframe into two halves (prev, curr) for comparisons."""
    if df.empty:
        return df.copy(), df.copy()
    dates_sorted = np.sort(df["date"].unique())
    mid_idx = len(dates_sorted) // 2
    if mid_idx == 0:  # only one day
        return df.copy(), df.copy()
    cut_off = dates_sorted[mid_idx]
    prev = df[df["date"] < cut_off]
    curr = df[df["date"] >= cut_off]
    # If one side is empty, fallback to same df on both
    if prev.empty or curr.empty:
        return df.copy(), df.copy()
    return prev, curr


def compute_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Compute KPIs from the filtered dataset."""
    if df.empty:
        return {
            "total_revenue": 0.0,
            "aov": 0.0,
            "conversion_rate": 0.0,
            "retention_rate": 0.0,
            "churn_rate": 0.0,
            "num_orders": 0,
            "num_users": 0,
            "total_cashback": 0.0,
        }

    total_revenue = float(df["amount"].sum())
    num_orders = int(df["order_id"].nunique())
    aov = float(total_revenue / num_orders) if num_orders > 0 else 0.0

    # Conversion rate: fraction of users who placed at least one order out of users seen.
    # Since the dataset is orders, this will be 100%. To make it useful, we approximate
    # daily conversion as orders per unique user, averaged. Then cap at 100%.
    daily = (
        df.groupby("date").agg(orders=("order_id", "nunique"), users=("user_id", "nunique")).reset_index()
    )
    daily["conv"] = np.where(daily["users"] > 0, daily["orders"] / daily["users"], np.nan)
    conversion_rate = float(np.nanmean(np.clip(daily["conv"].to_numpy(), 0, 1))) if not daily.empty else 0.0

    # Retention rate: users with more than one transaction within the period
    user_counts = df.groupby("user_id")["order_id"].nunique()
    num_repeat_users = int((user_counts > 1).sum())
    num_users = int(user_counts.size)
    retention_rate = float(num_repeat_users / num_users) if num_users > 0 else 0.0

    # Churn rate: users active in previous half but not in current half
    prev, curr = split_periods(df)
    if prev.empty or curr.empty:
        churn_rate = 0.0
    else:
        users_prev = set(prev["user_id"].unique())
        users_curr = set(curr["user_id"].unique())
        if len(users_prev) == 0:
            churn_rate = 0.0
        else:
            churn_rate = float(len(users_prev - users_curr) / len(users_prev))

    # Total cashback: sum of cashback column if it exists
    total_cashback = 0.0
    cashback_col = None
    # Check for common cashback column names
    cashback_candidates = ["cashback", "cash_back", "cb", "cb_amount", "cashback_amount"]
    for candidate in cashback_candidates:
        if candidate in df.columns:
            cashback_col = candidate
            break
    
    if cashback_col:
        cashback_series = normalize_numeric(df[cashback_col])
        total_cashback = float(cashback_series.sum())

    return {
        "total_revenue": total_revenue,
        "aov": aov,
        "conversion_rate": conversion_rate,
        "retention_rate": retention_rate,
        "churn_rate": churn_rate,
        "num_orders": num_orders,
        "num_users": num_users,
        "total_cashback": total_cashback,
    }


def revenue_over_time_chart(df: pd.DataFrame, show_rolling_avg: bool = False):
    """Create line chart of revenue aggregated by day, optionally with rolling average."""
    if df.empty:
        return None, None
    daily_rev = df.groupby("date")["amount"].sum().reset_index(name="revenue")
    daily_rev = daily_rev.sort_values("date")
    
    fig = px.line(daily_rev, x="date", y="revenue", title="Revenue Over Time", color_discrete_sequence=["#32CD32"])
    
    if show_rolling_avg:
        daily_rev["rolling_avg"] = daily_rev["revenue"].rolling(window=7, min_periods=1).mean()
        fig.add_scatter(
            x=daily_rev["date"],
            y=daily_rev["rolling_avg"],
            mode="lines",
            name="7-day Rolling Average",
            line=dict(dash="dash", color="#32CD32", width=3)
        )
    
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
    return fig, daily_rev


def active_transactions_per_week_chart(df: pd.DataFrame):
    """Create bar chart of active transactions per week."""
    if df.empty:
        return None, None
    
    # Convert date to datetime if needed
    df_copy = df.copy()
    if not pd.api.types.is_datetime64_any_dtype(df_copy["date_time"]):
        df_copy["date_time"] = pd.to_datetime(df_copy["date_time"])
    
    # Extract year and week number
    df_copy["year"] = df_copy["date_time"].dt.isocalendar().year
    df_copy["week"] = df_copy["date_time"].dt.isocalendar().week
    
    # Create a week identifier (year-week)
    df_copy["year_week"] = df_copy["year"].astype(str) + "-W" + df_copy["week"].astype(str).str.zfill(2)
    
    # Get the start date of each week for x-axis
    df_copy["week_start"] = df_copy["date_time"] - pd.to_timedelta(df_copy["date_time"].dt.dayofweek, unit='d')
    df_copy["week_start"] = df_copy["week_start"].dt.date
    
    # Group by week and count transactions
    weekly_transactions = df_copy.groupby(["year_week", "week_start"]).agg(
        active_transactions=("order_id", "nunique")
    ).reset_index()
    weekly_transactions = weekly_transactions.sort_values("week_start")
    
    # Calculate 4-week rolling average (moyenne mobile)
    weekly_transactions["rolling_avg"] = weekly_transactions["active_transactions"].rolling(window=4, min_periods=1).mean()
    
    # Create bar chart with semi-transparent bars
    fig = px.bar(
        weekly_transactions, 
        x="week_start", 
        y="active_transactions", 
        title="Active Transactions per Week",
        labels={"week_start": "Week", "active_transactions": "Active Transactions"},
        opacity=0.6,
        color_discrete_sequence=["#32CD32"]
    )
    
    # Add 4-week rolling average line
    fig.add_scatter(
        x=weekly_transactions["week_start"],
        y=weekly_transactions["rolling_avg"],
        mode="lines",
        name="4-week Rolling Average",
        line=dict(color="white", width=3)
    )
    
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
    return fig, weekly_transactions[["week_start", "year_week", "active_transactions", "rolling_avg"]]


def arpu_over_time_chart(df: pd.DataFrame):
    """Create bar chart of ARPU (Average Revenue Per User) over time grouped by month."""
    if df.empty:
        return None, None
    
    # Convert date to datetime if needed
    df_copy = df.copy()
    if not pd.api.types.is_datetime64_any_dtype(df_copy["date_time"]):
        df_copy["date_time"] = pd.to_datetime(df_copy["date_time"])
    
    # Extract year and month
    df_copy["year"] = df_copy["date_time"].dt.year
    df_copy["month"] = df_copy["date_time"].dt.month
    
    # Create a month identifier (year-month)
    df_copy["year_month"] = df_copy["year"].astype(str) + "-" + df_copy["month"].astype(str).str.zfill(2)
    
    # Get the start date of each month for x-axis
    df_copy["month_start"] = df_copy["date_time"].dt.to_period("M").dt.to_timestamp()
    df_copy["month_start"] = df_copy["month_start"].dt.date
    
    # Calculate monthly revenue and monthly active users
    monthly_rev = df_copy.groupby(["year_month", "month_start"]).agg(
        revenue=("amount", "sum")
    ).reset_index()
    
    monthly_users = df_copy.groupby(["year_month", "month_start"]).agg(
        active_users=("user_id", "nunique")
    ).reset_index()
    
    # Merge and calculate ARPU
    monthly_arpu = monthly_rev.merge(monthly_users, on=["year_month", "month_start"], how="outer")
    monthly_arpu = monthly_arpu.sort_values("month_start")
    monthly_arpu["arpu"] = monthly_arpu.apply(
        lambda row: row["revenue"] / row["active_users"] if row["active_users"] > 0 else 0,
        axis=1
    )
    
    # Create bar chart
    fig = px.bar(
        monthly_arpu, 
        x="month_start", 
        y="arpu", 
        title="ARPU (Average Revenue Per User) Over Time",
        labels={"arpu": "ARPU", "month_start": "Month"},
        color_discrete_sequence=["#32CD32"]
    )
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
    return fig, monthly_arpu[["month_start", "year_month", "arpu", "revenue", "active_users"]]


def correlation_scatter_chart(df: pd.DataFrame):
    """Create scatter plot showing correlation between Active Users and Total Revenue per day."""
    if df.empty:
        return None, None
    
    # Calculate daily revenue and daily active users
    daily_rev = df.groupby("date")["amount"].sum().reset_index(name="revenue")
    daily_users = df.groupby("date")["user_id"].nunique().reset_index(name="active_users")
    
    # Merge data
    daily_corr = daily_rev.merge(daily_users, on="date", how="outer")
    daily_corr = daily_corr.sort_values("date")
    
    # Create scatter plot
    fig = px.scatter(
        daily_corr,
        x="active_users",
        y="revenue",
        title="Correlation: Active Users vs Total Revenue",
        labels={"active_users": "Active Users", "revenue": "Total Revenue"},
        hover_data=["date"],
        color_discrete_sequence=["#32CD32"]
    )
    
    # Add trend line
    if len(daily_corr) > 1:
        x = daily_corr["active_users"].values
        y = daily_corr["revenue"].values
        # Remove NaN values
        mask = ~(np.isnan(x) | np.isnan(y))
        if mask.sum() > 1:
            x_clean = x[mask]
            y_clean = y[mask]
            slope, intercept, r_value, p_value, std_err = stats.linregress(x_clean, y_clean)
            line_x = np.array([x_clean.min(), x_clean.max()])
            line_y = slope * line_x + intercept
            fig.add_scatter(
                x=line_x,
                y=line_y,
                mode="lines",
                name=f"Trend Line (R²={r_value**2:.3f})",
                line=dict(color="white", dash="dash", width=2)
            )
    
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
    return fig, daily_corr


def analyze_correlation(df: pd.DataFrame) -> str:
    """Generate textual analysis of the correlation between Active Users and Revenue."""
    if df.empty:
        return "No data available for analysis."
    
    # Calculate daily revenue and daily active users
    daily_rev = df.groupby("date")["amount"].sum().reset_index(name="revenue")
    daily_users = df.groupby("date")["user_id"].nunique().reset_index(name="active_users")
    
    # Merge data
    daily_corr = daily_rev.merge(daily_users, on="date", how="outer")
    daily_corr = daily_corr.sort_values("date")
    
    # Calculate ARPU per day
    daily_corr["arpu"] = daily_corr.apply(
        lambda row: row["revenue"] / row["active_users"] if row["active_users"] > 0 else 0,
        axis=1
    )
    
    # Calculate correlation coefficient
    x = daily_corr["active_users"].values
    y = daily_corr["revenue"].values
    mask = ~(np.isnan(x) | np.isnan(y))
    if mask.sum() < 2:
        return "Insufficient data for correlation analysis."
    
    x_clean = x[mask]
    y_clean = y[mask]
    correlation, p_value = stats.pearsonr(x_clean, y_clean)
    
    # Find outliers
    # High value, low traffic (top-left quadrant)
    median_users = daily_corr["active_users"].median()
    median_revenue = daily_corr["revenue"].median()
    
    high_value_low_traffic = daily_corr[
        (daily_corr["revenue"] > median_revenue) & 
        (daily_corr["active_users"] < median_users)
    ].sort_values("arpu", ascending=False)
    
    # Low value, high traffic (bottom-right quadrant)
    low_value_high_traffic = daily_corr[
        (daily_corr["revenue"] < median_revenue) & 
        (daily_corr["active_users"] > median_users)
    ].sort_values("arpu", ascending=True)
    
    # Build analysis text
    analysis_parts = []
    
    # Correlation strength
    analysis_parts.append(f"**Correlation Analysis:**")
    if abs(correlation) > 0.7:
        strength = "strong"
    elif abs(correlation) > 0.4:
        strength = "moderate"
    else:
        strength = "weak"
    
    analysis_parts.append(
        f"The correlation coefficient between Active Users and Revenue is {correlation:.3f} ({strength} correlation). "
        f"{'This indicates a strong positive relationship' if correlation > 0.7 else 'This suggests' if correlation > 0.4 else 'This indicates a weak relationship'} "
        f"between user activity and revenue generation."
    )
    
    # High value, low traffic days
    if not high_value_low_traffic.empty:
        best_day = high_value_low_traffic.iloc[0]
        analysis_parts.append(
            f"\n**High Value, Low Traffic Days (Excellent ARPU):** "
            f"On {best_day['date']}, {best_day['active_users']:.0f} users generated {best_day['revenue']:.2f} in revenue "
            f"(ARPU: {best_day['arpu']:.2f}). This represents an opportunity to understand what drove high-value transactions."
        )
    
    # Low value, high traffic days
    if not low_value_high_traffic.empty:
        worst_day = low_value_high_traffic.iloc[0]
        analysis_parts.append(
            f"\n**Low Value, High Traffic Days (Poor ARPU):** "
            f"On {worst_day['date']}, {worst_day['active_users']:.0f} users generated only {worst_day['revenue']:.2f} in revenue "
            f"(ARPU: {worst_day['arpu']:.2f}). This suggests potential issues with conversion or average order value that need investigation."
        )
    
    # Overall ARPU
    avg_arpu = daily_corr["arpu"].mean()
    analysis_parts.append(
        f"\n**Overall Performance:** Average daily ARPU is {avg_arpu:.2f}. "
        f"The best day achieved {daily_corr['arpu'].max():.2f} ARPU, while the worst day was {daily_corr['arpu'].min():.2f} ARPU."
    )
    
    return " ".join(analysis_parts)


def order_value_distribution_chart(df: pd.DataFrame):
    """Create histogram of order values."""
    if df.empty:
        return None, None
    fig = px.histogram(df, x="amount", nbins=40, title="Distribution of Order Values", color_discrete_sequence=["#32CD32"])
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
    return fig, df[["amount"]].copy()


def revenue_by_category_chart(df: pd.DataFrame):
    """Create bar chart of revenue by product category."""
    if df.empty or "product_category" not in df.columns:
        return None, None
    cat_rev = df.groupby("product_category")["amount"].sum().reset_index(name="revenue")
    cat_rev = cat_rev.sort_values("revenue", ascending=False)
    fig = px.bar(cat_rev, x="product_category", y="revenue", title="Revenue by Category", color_discrete_sequence=["#32CD32"])
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0), xaxis_title="Category", yaxis_title="Revenue")
    return fig, cat_rev


def revenue_treemap_chart(df: pd.DataFrame, group_by_col: str):
    """Create treemap visualization of revenue by grouping column with percentages.
    
    Args:
        df: DataFrame with data
        group_by_col: Column name to group by (e.g., "product_category", "partner_name", "region")
    
    Returns:
        fig: Plotly figure, data: DataFrame with data
    """
    if df.empty or group_by_col not in df.columns:
        return None, None
    grouped_rev = df.groupby(group_by_col)["amount"].sum().reset_index(name="revenue")
    grouped_rev = grouped_rev.sort_values("revenue", ascending=False)
    
    # Calculate percentage for each group - ensure this is done correctly
    total_revenue = grouped_rev["revenue"].sum()
    if total_revenue > 0:
        grouped_rev["percentage"] = (grouped_rev["revenue"] / total_revenue * 100).round(2)
    else:
        grouped_rev["percentage"] = 0.0
    
    # Create a dictionary mapping group to percentage for lookup
    group_to_pct = dict(zip(grouped_rev[group_by_col], grouped_rev["percentage"]))
    
    # Create the treemap
    fig = px.treemap(
        grouped_rev,
        path=[group_by_col],
        values="revenue",
        title=f"Revenue by {group_by_col.replace('_', ' ').title()}",
        color="revenue",
        color_continuous_scale=[[0, "#E0F5E0"], [1, "#32CD32"]]
    )
    
    # Get the labels from the figure in the order they appear
    # Extract labels from the trace data - only leaf nodes (actual categories)
    trace_labels = []
    trace_values = []
    if fig.data:
        trace = fig.data[0]
        if hasattr(trace, 'labels') and hasattr(trace, 'parents'):
            # Get only leaf nodes (categories with no children)
            # In treemap, leaf nodes are those where the label appears only once
            # or where parent is empty/None
            # Convert to list to avoid numpy array boolean ambiguity
            labels = list(trace.labels) if trace.labels is not None else []
            parents = list(trace.parents) if trace.parents is not None else []
            values = list(trace.values) if trace.values is not None else []
            
            # Get leaf nodes (categories that are not parents of other nodes)
            all_parents = set(parents) if parents else set()
            
            for i, label in enumerate(labels):
                # Leaf node: label is not in the parents list (or parent is empty)
                if i < len(parents) and (parents[i] == "" or parents[i] is None or label not in all_parents):
                    trace_labels.append(label)
                    if i < len(values):
                        trace_values.append(values[i])
    
    # Create text and customdata arrays matching the treemap order
    # Match by label to ensure correct percentage
    text_list = []
    customdata_list = []
    
    for i, label in enumerate(trace_labels):
        if label in group_to_pct:
            pct = group_to_pct[label]
            text_list.append(f"{label}<br>{pct:.2f}%")
            customdata_list.append(pct)
        else:
            # Fallback: calculate percentage from value if available
            if i < len(trace_values) and total_revenue > 0:
                pct = (trace_values[i] / total_revenue * 100).round(2)
                text_list.append(f"{label}<br>{pct:.2f}%")
                customdata_list.append(pct)
            else:
                text_list.append(label)
                customdata_list.append(0.0)
    
    # If no labels found, use the dataframe order
    if not text_list:
        text_list = grouped_rev.apply(
            lambda row: f"{row[group_by_col]}<br>{row['percentage']:.2f}%", 
            axis=1
        ).tolist()
        customdata_list = grouped_rev["percentage"].tolist()
    
    # Update text to show category name and percentage
    fig.update_traces(
        text=text_list,
        texttemplate="%{text}",
        textposition="middle center",
        hovertemplate="<b>%{label}</b><br>Revenue: %{value:,.2f}<br>Percentage: %{customdata:.2f}%<extra></extra>",
        customdata=customdata_list
    )
    
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
    return fig, grouped_rev


def pareto_analysis_chart(df: pd.DataFrame, dimension: str):
    """Create Pareto chart (bars + cumulative line) for revenue concentration analysis.
    
    Args:
        df: DataFrame with data
        dimension: "By Category" or "By Partner"
    
    Returns:
        fig: Plotly figure, data: DataFrame with data
    """
    if df.empty:
        return None, None
    
    # Determine column based on dimension
    if dimension == "By Category":
        if "product_category" not in df.columns:
            return None, None
        group_col = "product_category"
        label_col = "product_category"
    elif dimension == "By Partner":
        # Check for partner column
        if "partner_name" in df.columns:
            group_col = "partner_name"
            label_col = "partner_name"
        elif "partners" in df.columns:
            group_col = "partners"
            label_col = "partners"
        else:
            return None, None
    else:
        return None, None
    
    # Calculate revenue by dimension
    dim_rev = df.groupby(group_col)["amount"].sum().reset_index(name="revenue")
    dim_rev = dim_rev.sort_values("revenue", ascending=False)
    
    # Limit to top items for readability (e.g., top 20)
    dim_rev = dim_rev.head(20)
    
    # Calculate cumulative percentage
    total_revenue = dim_rev["revenue"].sum()
    dim_rev["cumulative_revenue"] = dim_rev["revenue"].cumsum()
    dim_rev["cumulative_pct"] = (dim_rev["cumulative_revenue"] / total_revenue) * 100
    dim_rev["revenue_pct"] = (dim_rev["revenue"] / total_revenue) * 100
    
    # Create figure with secondary y-axis
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    # Add bar chart
    fig.add_trace(
        go.Bar(
            x=dim_rev[label_col].astype(str),
            y=dim_rev["revenue"],
            name="Revenue",
            marker_color="#32CD32"
        ),
        secondary_y=False,
    )
    
    # Add cumulative line
    fig.add_trace(
        go.Scatter(
            x=dim_rev[label_col].astype(str),
            y=dim_rev["cumulative_pct"],
            mode="lines+markers",
            name="Cumulative Percentage",
            line=dict(color="white", width=3),
            marker=dict(size=8, color="white")
        ),
        secondary_y=True,
    )
    
    # Update layout
    fig.update_xaxes(title_text=dimension, tickangle=-45)
    fig.update_yaxes(title_text="Revenue", secondary_y=False)
    fig.update_yaxes(title_text="Cumulative Percentage (%)", secondary_y=True, range=[0, 100])
    fig.update_layout(
        title=f"Pareto Analysis (80/20) - {dimension}",
        margin=dict(l=0, r=0, t=40, b=100),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    # Add 80% line
    fig.add_hline(y=80, line_dash="dash", line_color="red", secondary_y=True, 
                  annotation_text="80%", annotation_position="right")
    
    return fig, dim_rev


def compute_operations_kpis(df: pd.DataFrame) -> Dict[str, bool]:
    """Compute operations-related KPIs and check data availability.
    
    Returns:
        Dictionary with boolean flags indicating if data is available for various operations metrics
    """
    if df.empty:
        return {
            "payment_method_usage": False,
        }
    
    # Check for payment method column
    payment_method_candidates = ["payment_method", "payment_type", "payment", "payment_mode", "paymentmethod"]
    has_payment_method = any(candidate in df.columns for candidate in payment_method_candidates)
    
    return {
        "payment_method_usage": has_payment_method,
    }


def payment_method_breakdown_chart(df: pd.DataFrame):
    """Create pie chart showing payment method breakdown by transaction count and revenue.
    
    Returns:
        fig: Plotly figure, data: DataFrame with payment method breakdown
    """
    if df.empty:
        return None, None
    
    # Find payment method column
    payment_method_col = None
    payment_method_candidates = ["payment_method", "payment_type", "payment", "payment_mode", "paymentmethod"]
    for candidate in payment_method_candidates:
        if candidate in df.columns:
            payment_method_col = candidate
            break
    
    if payment_method_col is None:
        return None, None
    
    # Group by payment method and calculate metrics
    payment_breakdown = df.groupby(payment_method_col).agg(
        transaction_count=("order_id", "nunique"),
        total_revenue=("amount", "sum")
    ).reset_index()
    
    # Sort by revenue descending
    payment_breakdown = payment_breakdown.sort_values("total_revenue", ascending=False)
    
    # Calculate percentages
    total_revenue = payment_breakdown["total_revenue"].sum()
    total_transactions = payment_breakdown["transaction_count"].sum()
    
    if total_revenue > 0:
        payment_breakdown["revenue_pct"] = (payment_breakdown["total_revenue"] / total_revenue * 100).round(2)
    else:
        payment_breakdown["revenue_pct"] = 0.0
    
    if total_transactions > 0:
        payment_breakdown["transaction_pct"] = (payment_breakdown["transaction_count"] / total_transactions * 100).round(2)
    else:
        payment_breakdown["transaction_pct"] = 0.0
    
    # Create pie chart using revenue as values
    fig = px.pie(
        payment_breakdown,
        values="total_revenue",
        names=payment_method_col,
        title="Payment Method Breakdown (by Revenue)",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    # Update hover template to show both revenue and transaction count
    fig.update_traces(
        hovertemplate="<b>%{label}</b><br>" +
                      "Revenue: %{value:,.2f} (%{percent})<br>" +
                      "Transactions: %{customdata[0]:,}<br>" +
                      "<extra></extra>",
        customdata=payment_breakdown[["transaction_count", "revenue_pct", "transaction_pct"]].values,
        textinfo="label+percent",
        textposition="auto"
    )
    
    # Update layout to match dark theme
    fig.update_layout(
        margin=dict(l=0, r=0, t=40, b=0),
        font=dict(color="white"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    
    return fig, payment_breakdown


def generate_insights(df: pd.DataFrame) -> str:
    """Generate comprehensive insights comparing current vs previous period KPIs."""
    if df.empty:
        return "Upload data and select a date range to see insights."

    prev, curr = split_periods(df)
    k_prev = compute_kpis(prev)
    k_curr = compute_kpis(curr)

    def pct_change(new: float, old: float) -> Optional[float]:
        if old == 0 or np.isnan(old) or np.isinf(old):
            return None
        return (new - old) / old

    # Calculate changes
    rev_chg = pct_change(k_curr["total_revenue"], k_prev["total_revenue"])
    aov_chg = pct_change(k_curr["aov"], k_prev["aov"])
    orders_chg = pct_change(float(k_curr["num_orders"]), float(k_prev["num_orders"]))
    users_prev = prev["user_id"].nunique() if not prev.empty else 0
    users_curr = curr["user_id"].nunique() if not curr.empty else 0
    users_chg = pct_change(float(users_curr), float(users_prev))
    cashback_chg = pct_change(k_curr["total_cashback"], k_prev["total_cashback"]) if k_prev["total_cashback"] > 0 else None

    parts = []
    
    # Revenue insights
    parts.append("Revenue Performance:")
    if rev_chg is None:
        parts.append("Revenue trend analysis unavailable due to insufficient previous data.")
    else:
        direction = "increased" if rev_chg >= 0 else "decreased"
        parts.append(
            f"Total revenue {direction} by {abs(rev_chg)*100:.1f}% in the latest period "
            f"(from {k_prev['total_revenue']:.2f} to {k_curr['total_revenue']:.2f})."
        )
    
    # User growth insights
    parts.append("\nUser Activity:")
    if users_chg is None:
        parts.append("User growth analysis unavailable.")
    else:
        direction = "increased" if (users_chg or 0) >= 0 else "decreased"
        parts.append(
            f"Active users {direction} by {abs(users_chg or 0)*100:.1f}% "
            f"(from {users_prev:,} to {users_curr:,} unique users)."
        )
    
    # Order volume insights
    if orders_chg is None:
        parts.append("Order volume change unavailable.")
    else:
        direction = "increased" if orders_chg >= 0 else "decreased"
        parts.append(
            f"Order volume {direction} by {abs(orders_chg)*100:.1f}% "
            f"(from {k_prev['num_orders']:,} to {k_curr['num_orders']:,} orders)."
        )
    
    # AOV insights
    parts.append("\nAverage Order Value:")
    if aov_chg is None:
        parts.append(f"Current AOV is {k_curr['aov']:.2f}.")
    else:
        direction = "improved" if aov_chg >= 0 else "declined"
        parts.append(
            f"AOV {direction} by {abs(aov_chg)*100:.1f}% "
            f"(from {k_prev['aov']:.2f} to {k_curr['aov']:.2f})."
        )
    
    # Cashback insights (if available)
    if k_curr["total_cashback"] > 0 or k_prev["total_cashback"] > 0:
        parts.append("\nCashback Performance:")
        if cashback_chg is None:
            parts.append(f"Total cashback generated: {k_curr['total_cashback']:.2f}.")
        else:
            direction = "increased" if cashback_chg >= 0 else "decreased"
            parts.append(
                f"Cashback {direction} by {abs(cashback_chg)*100:.1f}% "
                f"(from {k_prev['total_cashback']:.2f} to {k_curr['total_cashback']:.2f})."
            )
    
    # Overall summary
    parts.append("\nSummary:")
    if rev_chg is not None and users_chg is not None:
        if rev_chg > 0 and users_chg > 0:
            parts.append("Strong growth period: both revenue and user base are expanding.")
        elif rev_chg > 0 and users_chg <= 0:
            parts.append("Revenue growth despite user decline suggests improved monetization per user.")
        elif rev_chg <= 0 and users_chg > 0:
            parts.append("User growth without revenue increase may indicate lower conversion or AOV issues.")
        else:
            parts.append("Both revenue and users declined - requires immediate attention.")
    
    return " ".join(parts)


# -----------------------------
# App Layout
# -----------------------------
st.title("KPI Dashboard")

# Add Joko logo right after the title
logo_path = os.path.join(os.path.dirname(__file__), "Logo.png")
if os.path.exists(logo_path):
    st.image(logo_path, width=200)

st.caption("Upload transactional data to compute KPIs and visualize performance.")

with st.sidebar:
    st.header("Controls")
    uploaded = st.file_uploader("Upload CSV", type=["csv"]) 

    df_raw: Optional[pd.DataFrame] = None
    if uploaded is not None:
        try:
            df_raw = load_csv(uploaded)
        except Exception as e:
            st.error(f"Failed to read CSV: {e}")

main_container = st.container()

if df_raw is None:
    st.info("Please upload a CSV file from the sidebar to begin.")
    st.stop()

# Column mapping UI
st.subheader("Column Mapping")
guesses = get_default_column_guesses(df_raw.columns)
cols = st.columns(4)
with cols[0]:
    col_date = st.selectbox("Date column", options=df_raw.columns.tolist(), index=(df_raw.columns.tolist().index(guesses["date"]) if guesses["date"] in df_raw.columns else 0))
with cols[1]:
    col_user = st.selectbox("User ID column", options=df_raw.columns.tolist(), index=(df_raw.columns.tolist().index(guesses["user"]) if guesses["user"] in df_raw.columns else 0))
with cols[2]:
    col_order = st.selectbox("Order ID column", options=df_raw.columns.tolist(), index=(df_raw.columns.tolist().index(guesses["order"]) if guesses["order"] in df_raw.columns else 0))
with cols[3]:
    col_amount = st.selectbox("Order Amount column", options=df_raw.columns.tolist(), index=(df_raw.columns.tolist().index(guesses["amount"]) if guesses["amount"] in df_raw.columns else 0))

# Button to launch analysis
if st.button("🚀 Launch Analysis", type="primary", use_container_width=True):
    st.session_state["analysis_launched"] = True
    st.session_state["col_date"] = col_date
    st.session_state["col_user"] = col_user
    st.session_state["col_order"] = col_order
    st.session_state["col_amount"] = col_amount

# Check if analysis has been launched
if st.session_state.get("analysis_launched", False):
    # Use columns stored in session_state
    col_date = st.session_state.get("col_date", col_date)
    col_user = st.session_state.get("col_user", col_user)
    col_order = st.session_state.get("col_order", col_order)
    col_amount = st.session_state.get("col_amount", col_amount)
    
    # Prepare data
    try:
        df = clean_and_prepare(df_raw, col_date, col_user, col_order, col_amount)
    except Exception as e:
        st.error(f"Error preparing data: {e}")
        st.stop()

    if df.empty:
        st.warning("No valid rows after cleaning. Check your column mapping and data quality.")
        st.stop()

    # Sidebar date range selector
    with st.sidebar:
        date_min = df["date"].min()
        date_max = df["date"].max()
        dr = st.date_input(
            "Date range",
            value=(date_min, date_max),
            min_value=date_min,
            max_value=date_max,
        )
        if isinstance(dr, tuple) and len(dr) == 2:
            sel_min, sel_max = dr
        else:
            sel_min, sel_max = date_min, date_max

    # Filter by selected range
    df_filtered = filter_by_date_range(df, sel_min, sel_max)

    # Advanced filters in the sidebar (applied sequentially)
    with st.sidebar:
        st.markdown("---")
        st.markdown("### Advanced Filters")
        
        # Filter by sector (if available) - applied first
        if "sector" in df_filtered.columns:
            sectors_available = sorted(df_filtered["sector"].dropna().unique().tolist())
            if sectors_available:
                sectors_selectionnes = multiselect_with_select_all(
                    "Filter by sector",
                    options=sectors_available,
                    default=sectors_available,
                    key="filter_sector"
                )
                if sectors_selectionnes:
                    df_filtered = df_filtered[df_filtered["sector"].isin(sectors_selectionnes)]
                else:
                    st.warning("⚠️ No sector selected. No data will be displayed.")
                    df_filtered = df_filtered.iloc[0:0]  # Empty DataFrame
        
        # Choose filter type: Partner OR Category (mutually exclusive)
        partner_col = None
        has_partner = False
        has_category = False
        
        # Check if columns exist
        if "partner_name" in df_filtered.columns:
            partner_col = "partner_name"
            has_partner = True
        elif "partners" in df_filtered.columns:
            partner_col = "partners"
            has_partner = True
        
        if "product_category" in df_filtered.columns and not df_filtered.empty:
            has_category = True
        
        # Show selector only if both options are available
        filter_type = None
        if has_partner and has_category:
            filter_type = st.radio(
                "Choose filter type",
                options=["Partner", "Category"],
                index=0,
                horizontal=True
            )
        elif has_partner:
            filter_type = "Partner"
        elif has_category:
            filter_type = "Category"
        
        # Apply selected filter
        if filter_type == "Partner" and partner_col and not df_filtered.empty:
            partners_available = sorted(df_filtered[partner_col].dropna().unique().tolist())
            if partners_available:
                partners_selectionnes = multiselect_with_select_all(
                    "Filter by partner name",
                    options=partners_available,
                    default=partners_available,
                    key="filter_partner"
                )
                if partners_selectionnes:
                    df_filtered = df_filtered[df_filtered[partner_col].isin(partners_selectionnes)]
                else:
                    st.warning("⚠️ No partner selected. No data will be displayed.")
                    df_filtered = df_filtered.iloc[0:0]  # Empty DataFrame
        
        elif filter_type == "Category" and not df_filtered.empty:
            categories_available = sorted(df_filtered["product_category"].dropna().unique().tolist())
            if categories_available:
                categories_selectionnees = multiselect_with_select_all(
                    "Filter by product category",
                    options=categories_available,
                    default=categories_available,
                    key="filter_category"
                )
                if categories_selectionnees:
                    df_filtered = df_filtered[df_filtered["product_category"].isin(categories_selectionnees)]
                else:
                    st.warning("⚠️ No category selected. No data will be displayed.")
                    df_filtered = df_filtered.iloc[0:0]  # Empty DataFrame

    if df_filtered.empty:
        st.warning("No data in the selected date range and filters.")
        st.stop()

    # KPIs
    st.subheader("Key Metrics")
    kpis = compute_kpis(df_filtered)
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Total Revenue", f"{kpis['total_revenue']:.2f}")
    with m2:
        st.metric("Average Order Value", f"{kpis['aov']:.2f}")
    with m3:
        st.metric("Unique Clients", f"{kpis['num_users']:,}")
    with m4:
        st.metric("Total Cashback Generated", f"{kpis['total_cashback']:.2f}")

    # Charts
    st.subheader("Visualizations")
    
    # Revenue Over Time with toggle for rolling average
    st.markdown("#### Revenue Over Time")
    show_rolling_avg = st.toggle("Show 7-day rolling average", value=False)
    fig_rev, daily_rev_data = revenue_over_time_chart(df_filtered, show_rolling_avg=show_rolling_avg)
    if fig_rev is not None:
        tab_rev_graph, tab_rev_data = st.tabs(["📈 Chart", "🗃️ Data"])
        with tab_rev_graph:
            st.plotly_chart(fig_rev, use_container_width=True)
        with tab_rev_data:
            st.dataframe(daily_rev_data, use_container_width=True)
    
    # Active Transactions per Week
    st.markdown("#### Active Transactions per Week")
    fig_transactions, weekly_transactions_data = active_transactions_per_week_chart(df_filtered)
    if fig_transactions is not None:
        tab_transactions_graph, tab_transactions_data = st.tabs(["📈 Chart", "🗃️ Data"])
        with tab_transactions_graph:
            st.plotly_chart(fig_transactions, use_container_width=True)
        with tab_transactions_data:
            st.dataframe(weekly_transactions_data, use_container_width=True)
    
    # ARPU Chart
    st.markdown("#### ARPU (Average Revenue Per User) Over Time")
    fig_arpu, arpu_data = arpu_over_time_chart(df_filtered)
    if fig_arpu is not None:
        tab_arpu_graph, tab_arpu_data = st.tabs(["📈 Chart", "🗃️ Data"])
        with tab_arpu_graph:
            st.plotly_chart(fig_arpu, use_container_width=True)
        with tab_arpu_data:
            st.dataframe(arpu_data, use_container_width=True)
    
    # Correlation Scatter Plot
    st.markdown("#### Correlation: Active Users vs Total Revenue")
    fig_corr, corr_data = correlation_scatter_chart(df_filtered)
    if fig_corr is not None:
        tab_corr_graph, tab_corr_data = st.tabs(["📈 Chart", "🗃️ Data"])
        with tab_corr_graph:
            st.plotly_chart(fig_corr, use_container_width=True)
        with tab_corr_data:
            st.dataframe(corr_data, use_container_width=True)
        
        # Textual Analysis
        st.markdown("#### Correlation Analysis")
        analysis_text = analyze_correlation(df_filtered)
        st.markdown(analysis_text)
    
    # Order Value Distribution
    st.markdown("#### Distribution of Order Values")
    fig_dist, dist_data = order_value_distribution_chart(df_filtered)
    if fig_dist is not None:
        tab_dist_graph, tab_dist_data = st.tabs(["📈 Chart", "🗃️ Data"])
        with tab_dist_graph:
            st.plotly_chart(fig_dist, use_container_width=True)
        with tab_dist_data:
            st.dataframe(dist_data, use_container_width=True)
    
    # Revenue Treemap with tabs for different groupings
    st.markdown("#### Revenue Treemap")
    treemap_tabs = []
    treemap_options = []
    
    # Check available grouping options
    if "product_category" in df_filtered.columns:
        treemap_tabs.append("Par Catégorie")
        treemap_options.append("product_category")
    
    # Check for partner or region
    partner_col = None
    if "partner_name" in df_filtered.columns:
        partner_col = "partner_name"
    elif "partners" in df_filtered.columns:
        partner_col = "partners"
    elif "region" in df_filtered.columns:
        partner_col = "region"
    
    if partner_col:
        treemap_tabs.append("Par Partenaire" if "partner" in partner_col.lower() else "Par Région")
        treemap_options.append(partner_col)
    
    if treemap_tabs:
        treemap_tab_widgets = st.tabs(treemap_tabs)
        for idx, tab_name in enumerate(treemap_tabs):
            with treemap_tab_widgets[idx]:
                group_col = treemap_options[idx]
                fig_treemap, treemap_data = revenue_treemap_chart(df_filtered, group_col)
                if fig_treemap is not None:
                    tab_treemap_graph, tab_treemap_data = st.tabs(["📈 Chart", "🗃️ Data"])
                    with tab_treemap_graph:
                        st.plotly_chart(fig_treemap, use_container_width=True)
                    with tab_treemap_data:
                        st.dataframe(treemap_data, use_container_width=True)
                else:
                    st.info(f"Data for grouping by {group_col} is not available.")
    
    # Pareto Analysis Section
    st.markdown("#### Pareto Analysis (80/20)")
    pareto_dimensions = []
    if "product_category" in df_filtered.columns:
        pareto_dimensions.append("By Category")
    partner_col = None
    if "partner_name" in df_filtered.columns:
        partner_col = "partner_name"
        pareto_dimensions.append("By Partner")
    elif "partners" in df_filtered.columns:
        partner_col = "partners"
        pareto_dimensions.append("By Partner")
    
    if pareto_dimensions:
        pareto_tabs = st.tabs(pareto_dimensions)
        for idx, dimension in enumerate(pareto_dimensions):
            with pareto_tabs[idx]:
                fig_pareto, pareto_data = pareto_analysis_chart(df_filtered, dimension)
                if fig_pareto is not None:
                    tab_pareto_graph, tab_pareto_data = st.tabs(["📈 Chart", "🗃️ Data"])
                    with tab_pareto_graph:
                        st.plotly_chart(fig_pareto, use_container_width=True)
                    with tab_pareto_data:
                        st.dataframe(pareto_data, use_container_width=True)
                else:
                    st.info(f"Required data for Pareto analysis '{dimension}' is not available.")
    
    # Operations Visualizations
    ops_kpis = compute_operations_kpis(df_filtered)
    has_ops_data = any([
        ops_kpis["payment_method_usage"],
    ])
    
    if has_ops_data:
        st.subheader("Operations Visualizations")
        
        # Payment Method Breakdown
        fig_payment, payment_data = payment_method_breakdown_chart(df_filtered)
        if fig_payment is not None:
            st.markdown("#### Payment Method Breakdown")
            tab_payment_graph, tab_payment_data = st.tabs(["📈 Chart", "🗃️ Data"])
            with tab_payment_graph:
                st.plotly_chart(fig_payment, use_container_width=True)
            with tab_payment_data:
                st.dataframe(payment_data, use_container_width=True)

    # Insights
    st.subheader("Summary Insights")
    insights_text = generate_insights(df_filtered)
    st.text_area("Auto-generated insights", insights_text, height=120)

    # Footer note
    st.caption("All calculations are performed in-memory from the uploaded CSV. No data is stored.")


