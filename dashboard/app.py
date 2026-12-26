
from pathlib import Path
import json
import math
import sqlite3

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION AND PROJECT CONSTANTS
# ============================================================

st.set_page_config(
    page_title="ZIPPTOLYTICS | Night Owl Intelligence",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "processed" / "zippto_deploy.db"
QUALITY_PATH = PROJECT_ROOT / "data" / "processed" / "data_quality_report.json"

LAUNCH_DATE = pd.Timestamp("2026-09-28")
END_DATE_EXCLUSIVE = pd.Timestamp("2026-11-23")

NIGHT_START_HOUR = 0
NIGHT_END_HOUR = 4

GROSS_MARGIN = 0.22
PACKAGING_COST = 7.0
NIGHT_STORE_COST = 2300.0
NIGHTS_IN_ANALYSIS = 56

CITY_ORDER = ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]


# ============================================================
# 2. PAGE STYLING
# ============================================================

st.markdown(
    """
    <style>
    .main {
        background-color: #0e1117;
    }

    [data-testid="stMetric"] {
        background-color: #171b24;
        border: 1px solid #303642;
        padding: 16px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #aeb8c8;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff;
    }

    h1, h2, h3 {
        color: #f3f5f8;
    }

    .subtitle {
        color: #aeb8c8;
        font-size: 15px;
    }

    .small-note {
        color: #aeb8c8;
        font-size: 12px;
    }

    div[data-testid="stTabs"] button {
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. GENERAL HELPER FUNCTIONS
# ============================================================

def money(value, decimals=2):
    """Format a number as Indian rupees, with the minus sign first."""
    if pd.isna(value):
        return "N/A"

    value = float(value)

    if value < 0:
        return f"-₹{abs(value):,.{decimals}f}"

    return f"₹{value:,.{decimals}f}"


def percentage(value, decimals=2):
    """Format a decimal ratio as a percentage."""
    if pd.isna(value):
        return "N/A"

    return f"{value * 100:.{decimals}f}%"


def safe_divide(numerator, denominator):
    """Avoid division-by-zero errors."""
    if denominator is None or pd.isna(denominator) or denominator == 0:
        return np.nan

    return numerator / denominator


def first_existing_column(dataframe, candidates):
    """Return the first matching column from a list of possible names."""
    for column in candidates:
        if column in dataframe.columns:
            return column

    return None


def require_columns(dataframe, required, table_name):
    """Raise a readable error when required columns are missing."""
    missing = [
        column for column in required
        if column not in dataframe.columns
    ]

    if missing:
        raise ValueError(
            f"Table '{table_name}' is missing required columns: "
            f"{', '.join(missing)}. "
            f"Available columns: {', '.join(dataframe.columns)}"
        )


def normalize_city(series):
    """Standardize known city aliases."""
    values = series.astype(str).str.strip().str.lower()

    mapping = {
        "bengaluru": "Bengaluru",
        "bangalore": "Bengaluru",
        "blr": "Bengaluru",
        "mumbai": "Mumbai",
        "bombay": "Mumbai",
        "gurugram": "Gurugram",
        "gurgaon": "Gurugram",
        "hyderabad": "Hyderabad",
        "hyd": "Hyderabad",
    }

    return values.map(mapping).fillna(
        series.astype(str).str.strip()
    )


def to_bool(series):
    """Safely convert common SQLite boolean representations."""
    if pd.api.types.is_bool_dtype(series):
        return series.fillna(False)

    return (
        series.astype(str)
        .str.strip()
        .str.lower()
        .isin(["1", "true", "yes", "y"])
    )


def normal_two_sided_p_value(z_score):
    """Two-sided p-value using the standard normal distribution."""
    if pd.isna(z_score):
        return np.nan

    return math.erfc(abs(float(z_score)) / math.sqrt(2))


# ============================================================
# 4. DATABASE LOADING
# ============================================================

@st.cache_data(show_spinner="Loading and validating project data...")
def load_data():
    """Load required tables and compact raw-data audit metrics."""

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at: {DB_PATH}\n"
            "Make sure data/processed/zippto_deploy.db exists."
        )

    with sqlite3.connect(DB_PATH) as connection:

        table_names = pd.read_sql_query(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """,
            connection,
        )["name"].tolist()

        required_tables = [
            "clean_orders",
            "clean_refunds",
            "stores",
            "experiment_assignment",
            "cost_rider_by_hour",
            "raw_audit_summary",
        ]

        missing_tables = [
            table for table in required_tables
            if table not in table_names
        ]

        if missing_tables:
            raise ValueError(
                "The SQLite database is missing these required tables: "
                + ", ".join(missing_tables)
            )

        orders = pd.read_sql_query(
            "SELECT * FROM clean_orders",
            connection,
        )

        refunds = pd.read_sql_query(
            "SELECT * FROM clean_refunds",
            connection,
        )

        stores = pd.read_sql_query(
            "SELECT * FROM stores",
            connection,
        )

        assignment = pd.read_sql_query(
            "SELECT * FROM experiment_assignment",
            connection,
        )

        rider_costs = pd.read_sql_query(
            "SELECT * FROM cost_rider_by_hour",
            connection,
        )

        # Read compact audit metrics instead of loading 340K raw rows.
        raw_audit = pd.read_sql_query(
            "SELECT * FROM raw_audit_summary",
            connection,
        )

        if raw_audit.empty:
            raise ValueError(
                "The raw_audit_summary table contains no audit record."
            )

        raw_audit = raw_audit.iloc[0]

        raw_count = int(raw_audit["raw_count"])
        exact_duplicate_rows = int(
            raw_audit["exact_duplicate_rows"]
        )
        duplicate_order_rows = int(
            raw_audit["duplicate_order_rows"]
        )
        utc_timestamp_rows = int(
            raw_audit["utc_timestamp_rows"]
        )

        clean_orders_count = int(
            pd.read_sql_query(
                "SELECT COUNT(*) AS n FROM clean_orders",
                connection,
            ).iloc[0, 0]
        )

    # --------------------------------------------------------
    # Validate required columns
    # --------------------------------------------------------

    require_columns(
        orders,
        [
            "order_id",
            "customer_id",
            "city",
            "created_ist",
            "gmv",
            "discount",
            "delivery_fee",
            "promised_minutes",
            "delivered_minutes",
            "refund_gmv",
        ],
        "clean_orders",
    )

    require_columns(
        stores,
        ["store_id", "city"],
        "stores",
    )

    require_columns(
        assignment,
        ["customer_id"],
        "experiment_assignment",
    )

    require_columns(
        rider_costs,
        ["hour", "rider_cost_per_order"],
        "cost_rider_by_hour",
    )

    require_columns(
        refunds,
        ["parent_order_id", "refunded_gmv"],
        "clean_refunds",
    )

    # --------------------------------------------------------
    # Standardize and prepare orders
    # --------------------------------------------------------

    orders["created_ist"] = pd.to_datetime(
        orders["created_ist"],
        errors="coerce",
    )

    orders["city"] = normalize_city(orders["city"])

    numeric_columns = [
        "gmv",
        "discount",
        "delivery_fee",
        "promised_minutes",
        "delivered_minutes",
        "refund_gmv",
    ]

    for column in numeric_columns:
        orders[column] = pd.to_numeric(
            orders[column],
            errors="coerce",
        ).fillna(0)

    if "hour_ist" in orders.columns:
        orders["hour_ist"] = pd.to_numeric(
            orders["hour_ist"],
            errors="coerce",
        )
    else:
        orders["hour_ist"] = orders["created_ist"].dt.hour

    if "is_night" in orders.columns:
        orders["is_night"] = to_bool(orders["is_night"])
    else:
        orders["is_night"] = orders["hour_ist"].between(
            NIGHT_START_HOUR,
            NIGHT_END_HOUR - 1,
        )

    orders["on_time"] = (
        orders["delivered_minutes"]
        <= orders["promised_minutes"]
    )

    # --------------------------------------------------------
    # Prepare stores
    # --------------------------------------------------------

    stores["city"] = normalize_city(stores["city"])

    night_enabled_column = first_existing_column(
        stores,
        [
            "night_enabled",
            "is_night_enabled",
            "night_ops_enabled",
            "night_operations_enabled",
        ],
    )

    if night_enabled_column is None:
        raise ValueError(
            "Could not find a night-enabled store column in 'stores'. "
            "Expected one of: night_enabled, is_night_enabled, "
            "night_ops_enabled, night_operations_enabled."
        )

    stores["night_enabled"] = to_bool(
        stores[night_enabled_column]
    )

    # --------------------------------------------------------
    # Prepare rider costs
    # --------------------------------------------------------

    rider_costs["hour"] = pd.to_numeric(
        rider_costs["hour"],
        errors="coerce",
    )

    rider_costs["rider_cost_per_order"] = pd.to_numeric(
        rider_costs["rider_cost_per_order"],
        errors="coerce",
    )

    orders = orders.merge(
        rider_costs[["hour", "rider_cost_per_order"]],
        left_on="hour_ist",
        right_on="hour",
        how="left",
    )

    if orders["rider_cost_per_order"].isna().any():
        missing_hours = sorted(
            orders.loc[
                orders["rider_cost_per_order"].isna(),
                "hour_ist",
            ].dropna().unique().tolist()
        )

        raise ValueError(
            "Rider costs are missing for these order hours: "
            + str(missing_hours)
        )

    # --------------------------------------------------------
    # Analysis period
    # --------------------------------------------------------

    orders = orders[
        (orders["created_ist"] >= LAUNCH_DATE)
        & (orders["created_ist"] < END_DATE_EXCLUSIVE)
    ].copy()

    if orders.empty:
        raise ValueError(
            "No orders were found in the post-launch analysis period."
        )

    # --------------------------------------------------------
    # Load data quality report
    # --------------------------------------------------------

    quality_report = {}

    if QUALITY_PATH.exists():
        with open(QUALITY_PATH, "r", encoding="utf-8") as file:
            quality_report = json.load(file)

    # --------------------------------------------------------
    # Experiment assignment column
    # --------------------------------------------------------

    group_column = first_existing_column(
        assignment,
        [
            "experiment_group",
            "group",
            "assignment_group",
            "variant",
        ],
    )

    if group_column is None:
        raise ValueError(
            "Could not find the experiment group column in "
            "'experiment_assignment'."
        )

    assignment = assignment[
        ["customer_id", group_column]
    ].copy()

    assignment = assignment.rename(
        columns={group_column: "experiment_group"}
    )

    assignment["experiment_group"] = (
        assignment["experiment_group"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    return {
        "orders": orders,
        "refunds": refunds,
        "stores": stores,
        "assignment": assignment,
        "quality_report": quality_report,
        "raw_count": raw_count,
        "exact_duplicate_rows": exact_duplicate_rows,
        "duplicate_order_rows": duplicate_order_rows,
        "utc_timestamp_rows": utc_timestamp_rows,
        "clean_orders_count": clean_orders_count,
    }


# ============================================================
# 5. PROFITABILITY CALCULATIONS
# ============================================================

def calculate_profitability(orders, stores):
    """
    Contribution formula:

    22% * (GMV - discount - refund GMV)
    + delivery fee
    - rider cost
    - packaging cost

    Night store fixed cost:
    Night-enabled stores * ₹2,300 * 56 nights.
    """

    data = orders.copy()

    data["variable_contribution"] = (
        GROSS_MARGIN
        * (
            data["gmv"]
            - data["discount"]
            - data["refund_gmv"]
        )
        + data["delivery_fee"]
        - data["rider_cost_per_order"]
        - PACKAGING_COST
    )

    store_counts = (
        stores.groupby("city")
        .agg(
            total_stores=("store_id", "nunique"),
            night_enabled_stores=("night_enabled", "sum"),
        )
        .reset_index()
    )

    store_counts["night_fixed_cost"] = (
        store_counts["night_enabled_stores"]
        * NIGHT_STORE_COST
        * NIGHTS_IN_ANALYSIS
    )

    summary_rows = []

    for period_name, is_night in [
        ("Night", True),
        ("Day", False),
    ]:
        subset = data[data["is_night"] == is_night]

        order_count = len(subset)
        variable_total = subset["variable_contribution"].sum()

        fixed_cost = (
            store_counts["night_fixed_cost"].sum()
            if is_night
            else 0.0
        )

        contribution_total = variable_total - fixed_cost

        summary_rows.append(
            {
                "period": period_name,
                "orders": order_count,
                "variable_contribution": variable_total,
                "fixed_cost": fixed_cost,
                "total_contribution": contribution_total,
                "contribution_per_order": safe_divide(
                    contribution_total,
                    order_count,
                ),
            }
        )

    overall = pd.DataFrame(summary_rows)

    night_orders = data[data["is_night"]].copy()

    city_variable = (
        night_orders.groupby("city")
        .agg(
            night_orders=("order_id", "count"),
            variable_contribution=(
                "variable_contribution",
                "sum",
            ),
        )
        .reset_index()
    )

    city_profitability = store_counts.merge(
        city_variable,
        on="city",
        how="left",
    )

    city_profitability["night_orders"] = (
        city_profitability["night_orders"].fillna(0)
    )

    city_profitability["variable_contribution"] = (
        city_profitability["variable_contribution"].fillna(0)
    )

    city_profitability["total_contribution"] = (
        city_profitability["variable_contribution"]
        - city_profitability["night_fixed_cost"]
    )

    city_profitability["contribution_per_order"] = (
        city_profitability.apply(
            lambda row: safe_divide(
                row["total_contribution"],
                row["night_orders"],
            ),
            axis=1,
        )
    )

    return overall, city_profitability, data


# ============================================================
# 6. EXPERIMENT ANALYSIS
# ============================================================

def calculate_experiment(orders, assignment):
    """
    Calculate night orders per assigned user.

    Users with zero night orders are retained in the analysis.
    The confidence interval and p-value use an approximate
    independent-user, large-sample normal model.
    """

    night_orders = (
        orders[orders["is_night"]]
        .groupby("customer_id")
        .size()
        .rename("night_orders")
        .reset_index()
    )

    user_data = assignment.merge(
        night_orders,
        on="customer_id",
        how="left",
    )

    user_data["night_orders"] = (
        user_data["night_orders"].fillna(0)
    )

    user_data = user_data[
        user_data["experiment_group"].isin(
            ["control", "free_delivery"]
        )
    ].copy()

    control = user_data[
        user_data["experiment_group"] == "control"
    ]["night_orders"].astype(float)

    treatment = user_data[
        user_data["experiment_group"] == "free_delivery"
    ]["night_orders"].astype(float)

    if len(control) < 2 or len(treatment) < 2:
        raise ValueError(
            "Not enough assigned users in one or both experiment groups."
        )

    control_mean = control.mean()
    treatment_mean = treatment.mean()

    lift = safe_divide(
        treatment_mean - control_mean,
        control_mean,
    )

    control_variance = control.var(ddof=1)
    treatment_variance = treatment.var(ddof=1)

    difference_se = math.sqrt(
        control_variance / len(control)
        + treatment_variance / len(treatment)
    )

    difference = treatment_mean - control_mean
    z_score = safe_divide(difference, difference_se)
    p_value = normal_two_sided_p_value(z_score)

    if control_mean > 0:
        lift_variance = (
            treatment_variance
            / (len(treatment) * control_mean ** 2)
        ) + (
            treatment_mean ** 2
            * control_variance
            / (len(control) * control_mean ** 4)
        )

        lift_se = math.sqrt(max(lift_variance, 0))

        ci_lower = lift - 1.96 * lift_se
        ci_upper = lift + 1.96 * lift_se
    else:
        ci_lower = np.nan
        ci_upper = np.nan

    results = pd.DataFrame(
        [
            {
                "experiment_group": "control",
                "assigned_users": len(control),
                "total_night_orders": int(control.sum()),
                "night_orders_per_assigned_user": control_mean,
            },
            {
                "experiment_group": "free_delivery",
                "assigned_users": len(treatment),
                "total_night_orders": int(treatment.sum()),
                "night_orders_per_assigned_user": treatment_mean,
            },
        ]
    )

    return {
        "table": results,
        "control_mean": control_mean,
        "treatment_mean": treatment_mean,
        "lift": lift,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper,
        "p_value": p_value,
        "user_data": user_data,
    }


# ============================================================
# 7. LOAD AND VALIDATE DATA
# ============================================================

try:
    dataset = load_data()

    orders = dataset["orders"]
    refunds = dataset["refunds"]
    stores = dataset["stores"]
    assignment = dataset["assignment"]

    overall_profitability, city_profitability, orders = (
        calculate_profitability(orders, stores)
    )

    experiment = calculate_experiment(
        orders,
        assignment,
    )

except Exception as error:
    st.error("The dashboard could not load the project data.")
    st.exception(error)
    st.stop()


# ============================================================
# 8. SIDEBAR FILTERS
# ============================================================

st.sidebar.title("🌙 ZIPPTOLYTICS")
st.sidebar.caption("Night Owl Intelligence Platform")
st.sidebar.divider()

available_cities = [
    city for city in CITY_ORDER
    if city in orders["city"].unique()
]

selected_city = st.sidebar.selectbox(
    "Select City",
    ["All Cities"] + available_cities,
)

st.sidebar.divider()

st.sidebar.markdown("### Analysis Scope")
st.sidebar.write("**Analysis period:**")
st.sidebar.write("28 Sep – 22 Nov 2026")

st.sidebar.write("**Night definition:**")
st.sidebar.write("00:00–04:00 IST")

st.sidebar.write("**Cities included:**")
for city in available_cities:
    st.sidebar.write(f"• {city}")

st.sidebar.divider()

st.sidebar.caption(
    "The experiment analysis uses all assigned users and "
    "is independent of the city filter."
)


# Apply city filter to city-dependent operating metrics.
if selected_city == "All Cities":
    filtered_orders = orders.copy()
    filtered_stores = stores.copy()
else:
    filtered_orders = orders[
        orders["city"] == selected_city
    ].copy()

    filtered_stores = stores[
        stores["city"] == selected_city
    ].copy()


# Recalculate profitability for the selected city scope.
filtered_profitability, filtered_city_profitability, filtered_orders = (
    calculate_profitability(
        filtered_orders,
        filtered_stores,
    )
)


# ============================================================
# 9. TOP-LEVEL HEADER AND KPI CARDS
# ============================================================

st.title("🌙 ZIPPTOLYTICS")
st.subheader("Night Owl Intelligence Platform")

st.markdown(
    """
    <p class="subtitle">
    A data-driven investigation of quick-commerce night operations,
    profitability and customer growth.
    </p>
    """,
    unsafe_allow_html=True,
)

st.caption(
    "Analysis period: 28 September – 22 November 2026 "
    "| All timestamps standardized to IST"
)

total_delivered = len(filtered_orders)

net_gmv = (
    filtered_orders["gmv"].sum()
    - filtered_orders["refund_gmv"].sum()
)

night_orders_count = int(
    filtered_orders["is_night"].sum()
)

night_order_share = safe_divide(
    night_orders_count,
    total_delivered,
)

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric(
    "Delivered Orders",
    f"{total_delivered:,}",
)

kpi2.metric(
    "Net GMV",
    money(net_gmv, 0),
)

kpi3.metric(
    "Night Orders",
    f"{night_orders_count:,}",
)

kpi4.metric(
    "Night Order Share",
    percentage(night_order_share),
)

st.divider()


# ============================================================
# 10. DASHBOARD TABS
# ============================================================

tab_overview, tab_city, tab_growth, tab_quality = st.tabs(
    [
        "📊 Executive Overview",
        "🏙️ City Intelligence",
        "👥 Customer & Growth",
        "🔍 Data Quality",
    ]
)


# ============================================================
# TAB 1: EXECUTIVE OVERVIEW
# ============================================================

with tab_overview:

    st.header("Executive Overview")

    night_summary = filtered_profitability[
        filtered_profitability["period"] == "Night"
    ].iloc[0]

    day_summary = filtered_profitability[
        filtered_profitability["period"] == "Day"
    ].iloc[0]

    night_aov = safe_divide(
        filtered_orders.loc[
            filtered_orders["is_night"],
            "gmv",
        ].sum(),
        night_summary["orders"],
    )

    day_aov = safe_divide(
        filtered_orders.loc[
            ~filtered_orders["is_night"],
            "gmv",
        ].sum(),
        day_summary["orders"],
    )

    night_on_time = safe_divide(
        filtered_orders.loc[
            filtered_orders["is_night"],
            "on_time",
        ].sum(),
        night_summary["orders"],
    )

    day_on_time = safe_divide(
        filtered_orders.loc[
            ~filtered_orders["is_night"],
            "on_time",
        ].sum(),
        day_summary["orders"],
    )

    st.markdown(
        f"""
        Night operations generate **{money(night_summary["contribution_per_order"])}**
        contribution per order, compared with
        **{money(day_summary["contribution_per_order"])}**
        during the day.

        Night orders account for **{percentage(night_order_share)}**
        of post-launch orders.
        """
    )

    a, b, c = st.columns(3)

    a.metric(
        "Night Contribution / Order",
        money(night_summary["contribution_per_order"]),
    )

    b.metric(
        "Day Contribution / Order",
        money(day_summary["contribution_per_order"]),
    )

    c.metric(
        "Night AOV",
        money(night_aov),
        delta=(
            f"{(night_aov / day_aov - 1) * 100:.2f}% vs day"
            if day_aov
            else None
        ),
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Contribution Margin per Order")

        contribution_chart = pd.DataFrame(
            {
                "Period": ["Night", "Day"],
                "Contribution per Order": [
                    night_summary["contribution_per_order"],
                    day_summary["contribution_per_order"],
                ],
            }
        )

        fig = px.bar(
            contribution_chart,
            x="Period",
            y="Contribution per Order",
            color="Period",
            text_auto=".2f",
            title="Night vs Day Contribution",
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color="white",
        )

        fig.update_layout(
            showlegend=False,
            yaxis_title="₹ per order",
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Night vs Day Order Mix")

        mix_chart = pd.DataFrame(
            {
                "Period": ["Night", "Day"],
                "Orders": [
                    night_summary["orders"],
                    day_summary["orders"],
                ],
            }
        )

        fig = px.pie(
            mix_chart,
            names="Period",
            values="Orders",
            hole=0.55,
            title="Delivered Order Distribution",
        )

        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)

    with left:
        st.subheader("Average Order Value")

        aov_chart = pd.DataFrame(
            {
                "Period": ["Night", "Day"],
                "AOV": [night_aov, day_aov],
            }
        )

        fig = px.bar(
            aov_chart,
            x="Period",
            y="AOV",
            color="Period",
            text_auto=".2f",
            title="Average GMV per Order",
        )

        fig.update_layout(
            showlegend=False,
            yaxis_title="₹",
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Delivery Performance")

        delivery_chart = pd.DataFrame(
            {
                "Period": ["Night", "Day"],
                "On-time Delivery": [
                    night_on_time * 100,
                    day_on_time * 100,
                ],
            }
        )

        fig = px.bar(
            delivery_chart,
            x="Period",
            y="On-time Delivery",
            color="Period",
            text_auto=".2f",
            title="On-time Delivery Rate",
        )

        fig.update_layout(
            showlegend=False,
            yaxis_title="On-time delivery (%)",
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Profitability Breakdown")

    profitability_display = filtered_profitability[
        [
            "period",
            "orders",
            "variable_contribution",
            "fixed_cost",
            "total_contribution",
            "contribution_per_order",
        ]
    ].copy()

    profitability_display.columns = [
        "Period",
        "Orders",
        "Variable Contribution (₹)",
        "Fixed Cost (₹)",
        "Total Contribution (₹)",
        "Contribution per Order (₹)",
    ]

    st.dataframe(
        profitability_display,
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# TAB 2: CITY INTELLIGENCE
# ============================================================

with tab_city:

    st.header("City Intelligence")

    city_data = city_profitability.copy()

    if selected_city != "All Cities":
        city_data = city_data[
            city_data["city"] == selected_city
        ]

    city_data = city_data.sort_values(
        "contribution_per_order",
        ascending=True,
    )

    if not city_data.empty:

        worst_city = city_data.iloc[0]
        best_city = city_data.iloc[-1]

        st.markdown(
            f"""
            **Lowest night contribution:** {worst_city["city"]}
            ({money(worst_city["contribution_per_order"])} per order).

            **Closest to break-even:** {best_city["city"]}
            ({money(best_city["contribution_per_order"])} per order).
            """
        )

        left, right = st.columns(2)

        with left:
            st.subheader("Night Contribution by City")

            fig = px.bar(
                city_data,
                x="city",
                y="contribution_per_order",
                color="city",
                text_auto=".2f",
                title="Night Contribution per Order",
            )

            fig.add_hline(
                y=0,
                line_dash="dash",
                line_color="white",
            )

            fig.update_layout(
                showlegend=False,
                xaxis_title="City",
                yaxis_title="₹ per night order",
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

        with right:
            st.subheader("Net GMV by City")

            city_gmv = (
                filtered_orders.groupby("city")
                .agg(
                    gross_gmv=("gmv", "sum"),
                    refunds=("refund_gmv", "sum"),
                )
                .reset_index()
            )

            city_gmv["net_gmv"] = (
                city_gmv["gross_gmv"]
                - city_gmv["refunds"]
            )

            city_gmv = city_gmv.sort_values(
                "net_gmv",
                ascending=False,
            )

            fig = px.bar(
                city_gmv,
                x="city",
                y="net_gmv",
                color="city",
                text_auto=".2s",
                title="Net GMV by City",
            )

            fig.update_layout(
                showlegend=False,
                xaxis_title="City",
                yaxis_title="Net GMV (₹)",
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

        st.subheader("City-Level Performance Table")

        city_display = city_data[
            [
                "city",
                "total_stores",
                "night_enabled_stores",
                "night_orders",
                "night_fixed_cost",
                "variable_contribution",
                "total_contribution",
                "contribution_per_order",
            ]
        ].copy()

        city_display.columns = [
            "City",
            "Total Stores",
            "Night-enabled Stores",
            "Night Orders",
            "Night Fixed Cost (₹)",
            "Variable Contribution (₹)",
            "Total Contribution (₹)",
            "Contribution per Order (₹)",
        ]

        st.dataframe(
            city_display,
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info("No city data is available for the selected filter.")


# ============================================================
# TAB 3: CUSTOMER AND GROWTH
# ============================================================

with tab_growth:

    st.header("Customer & Growth Intelligence")

    # The experiment uses the complete assigned population.
    # It is intentionally not filtered by the selected city.

    growth_orders = orders.copy()

    night_customer_counts = (
        growth_orders[growth_orders["is_night"]]
        .groupby("customer_id")
        .size()
    )

    customers_with_night_orders = int(
        (night_customer_counts >= 1).sum()
    )

    repeat_customers = int(
        (night_customer_counts >= 2).sum()
    )

    repeat_rate = safe_divide(
        repeat_customers,
        customers_with_night_orders,
    )

    night_data = growth_orders[
        growth_orders["is_night"]
    ]

    day_data = growth_orders[
        ~growth_orders["is_night"]
    ]

    night_refund_rate = safe_divide(
        night_data["refund_gmv"].sum(),
        night_data["gmv"].sum(),
    )

    day_refund_rate = safe_divide(
        day_data["refund_gmv"].sum(),
        day_data["gmv"].sum(),
    )

    a, b, c = st.columns(3)

    a.metric(
        "Night Repeat Rate",
        percentage(repeat_rate),
    )

    b.metric(
        "Night Refund Rate",
        percentage(night_refund_rate),
    )

    c.metric(
        "Day Refund Rate",
        percentage(day_refund_rate),
    )

    st.caption(
        f"{repeat_customers:,} repeat customers out of "
        f"{customers_with_night_orders:,} customers with at least "
        "one night order."
    )

    st.divider()

    st.subheader("Free-Delivery Experiment")

    st.markdown(
        """
        The experiment compares night orders per assigned user
        between the free-delivery group and the control group.

        All assigned users are included, including users with
        zero night orders.
        """
    )

    experiment_table = experiment["table"].copy()

    experiment_display = experiment_table.copy()

    experiment_display[
        "night_orders_per_assigned_user"
    ] = experiment_display[
        "night_orders_per_assigned_user"
    ].round(4)

    experiment_display.columns = [
        "Experiment Group",
        "Assigned Users",
        "Night Orders",
        "Night Orders per Assigned User",
    ]

    st.dataframe(
        experiment_display,
        use_container_width=True,
        hide_index=True,
    )

    lift = experiment["lift"]
    ci_lower = experiment["ci_lower"]
    ci_upper = experiment["ci_upper"]
    p_value = experiment["p_value"]

    e1, e2, e3 = st.columns(3)

    e1.metric(
        "Free-Delivery Lift",
        percentage(lift),
    )

    if not pd.isna(ci_lower) and not pd.isna(ci_upper):
        e2.metric(
            "Approx. 95% Confidence Interval",
            f"{percentage(ci_lower)} to {percentage(ci_upper)}",
        )
    else:
        e2.metric(
            "Approx. 95% Confidence Interval",
            "N/A",
        )

    if pd.isna(p_value):
        p_value_display = "N/A"
    elif p_value < 0.0001:
        p_value_display = "<0.0001"
    else:
        p_value_display = f"{p_value:.4f}"

    e3.metric(
        "Approx. p-value",
        p_value_display,
    )

    if not pd.isna(p_value) and p_value < 0.05:
        st.success(
            "The estimated difference is statistically significant "
            "at the 5% level under the approximate independent-user model."
        )
    else:
        st.info(
            "The estimated difference is not statistically significant "
            "at the 5% level under the approximate independent-user model."
        )

    st.caption(
        "Statistical note: the confidence interval uses a large-sample "
        "delta-method approximation for the ratio of user-level mean "
        "night-order counts. The p-value uses an approximate two-sided "
        "normal test for the difference in user-level means. These are "
        "not a substitute for a design-aware experiment analysis."
    )

    st.divider()

    st.subheader("Customer Retention Interpretation")

    st.markdown(
        f"""
        - **Night repeat rate:** {percentage(repeat_rate)}.
        - **Night refund rate:** {percentage(night_refund_rate)}.
        - **Day refund rate:** {percentage(day_refund_rate)}.
        - **Estimated free-delivery lift:** {percentage(lift)}.
        """
    )


# ============================================================
# TAB 4: DATA QUALITY
# ============================================================

with tab_quality:

    st.header("Data Quality & Cleaning Audit")

    report = dataset["quality_report"]

    raw_rows = dataset["raw_count"]
    exact_duplicates = dataset["exact_duplicate_rows"]
    duplicate_order_rows = dataset["duplicate_order_rows"]
    utc_rows = dataset["utc_timestamp_rows"]

    clean_delivered = dataset["clean_orders_count"]

    test_rows = int(
        report.get("test_rows", 0)
    )

    delivered_duplicates_removed = int(
        report.get("delivered_duplicate_rows_removed", 0)
    )

    refund_duplicates_removed = int(
        report.get("refund_duplicate_rows_removed", 0)
    )

    cleaned_refunds = int(
        report.get("cleaned_refund_transactions", len(refunds))
    )

    # Five audit KPIs so exact duplicates are immediately visible.
    q1, q2, q3, q4, q5 = st.columns(5)

    q1.metric(
        "Raw Order Rows",
        f"{raw_rows:,}",
    )

    q2.metric(
        "Exact Duplicate Raw Rows",
        f"{exact_duplicates:,}",
    )

    q3.metric(
        "Duplicate Order-ID Rows",
        f"{duplicate_order_rows:,}",
    )

    q4.metric(
        "UTC Timestamp Rows",
        f"{utc_rows:,}",
    )

    q5.metric(
        "Clean Delivered Orders (Full 16 Weeks)",
        f"{clean_delivered:,}",
    )

    st.divider()

    st.subheader("Cleaning Pipeline")

    cleaning_steps = pd.DataFrame(
        [
            {
                "Cleaning Step": "Raw order rows",
                "Rows": raw_rows,
                "Description": "Original order records loaded from the source dataset",
            },
            {
                "Cleaning Step": "Test rows removed",
                "Rows": test_rows,
                "Description": "Test orders excluded from analysis",
            },
            {
                "Cleaning Step": "Delivered duplicate rows removed",
                "Rows": delivered_duplicates_removed,
                "Description": "Repeated delivered order IDs removed from the cleaned order table",
            },
            {
                "Cleaning Step": "Clean delivered orders (Full 16 Weeks)",
                "Rows": clean_delivered,
                "Description": "Final delivered orders retained across the full 16-week dataset",
            },
            {
                "Cleaning Step": "Refund duplicate rows removed",
                "Rows": refund_duplicates_removed,
                "Description": "Repeated refund transaction IDs removed",
            },
            {
                "Cleaning Step": "Clean refund transactions",
                "Rows": cleaned_refunds,
                "Description": "Unique refund transactions retained",
            },
        ]
    )

    st.dataframe(
        cleaning_steps,
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    st.subheader("Duplicate and Timestamp Audit")

    audit_table = pd.DataFrame(
        [
            {
                "Data Quality Metric": "Exact duplicate raw rows",
                "Count": exact_duplicates,
                "Interpretation": (
                    "Extra rows in groups of fully identical raw records."
                ),
            },
            {
                "Data Quality Metric": "Repeated order-ID extra rows",
                "Count": duplicate_order_rows,
                "Interpretation": (
                    "Extra rows for order IDs appearing more than once "
                    "across the raw dataset."
                ),
            },
            {
                "Data Quality Metric": "UTC-stamped raw timestamps",
                "Count": utc_rows,
                "Interpretation": (
                    "Raw created_at values ending in Z, converted to IST "
                    "during cleaning."
                ),
            },
        ]
    )

    st.dataframe(
        audit_table,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "These are different audit measures. Exact duplicate rows are not "
        "the same as repeated order IDs. The raw repeated-ID count is also "
        "not the same as the delivered duplicate rows removed after "
        "test and status filtering."
    )

    st.divider()

    st.subheader("Data Quality Validation")

    validation_items = [
        ("Clean delivered order count", clean_delivered == 316981),
        ("Raw order row count", raw_rows == 340249),
        ("Exact duplicate raw rows", exact_duplicates == 1133),
        ("Repeated order-ID extra rows", duplicate_order_rows == 3702),
        ("UTC timestamp rows", utc_rows == 102224),
        ("Clean refund transactions", cleaned_refunds == 10005),
    ]

    for label, passed in validation_items:
        if passed:
            st.success(f"PASS — {label}")
        else:
            st.warning(
                f"CHECK — {label}. Actual value should be reviewed "
                "against the source data and cleaning report."
            )

    st.info(
        "The dashboard reads cleaned SQLite tables for business metrics "
        "and the compact raw_audit_summary table for raw-data audit metrics. "
        "The original raw records are preserved in the local source database."
    )


# ============================================================
# 11. METHODOLOGY AND FOOTNOTES
# ============================================================

st.divider()

with st.expander("Methodology, Definitions & Assumptions"):

    st.markdown(
        """
        **Analysis period**

        28 September 2026 through 22 November 2026, inclusive.

        **Night definition**

        Orders created from 00:00:00 through 03:59:59 IST.

        **Net GMV**

        Gross merchandise value less linked refunded GMV.

        **Average order value**

        GMV divided by delivered orders. This dashboard uses order GMV
        for AOV, not net GMV.

        **On-time delivery**

        Delivered minutes less than or equal to promised minutes.

        **Contribution formula used**

        22% × (GMV − discount − refunded GMV)
        + delivery fee − rider cost − ₹7 packaging cost.

        **Refund treatment assumption**

        The cost-sheet definition specifies a 22% margin on
        (GMV − discount) plus delivery fee. This dashboard additionally
        deducts refunded GMV before applying the 22% margin. This is an
        analytical assumption and should be confirmed with the business
        owner before financial reporting.

        **Night store fixed cost**

        ₹2,300 per night-enabled store per night, for 56 nights.
        The full fixed cost is included, including store-nights with
        zero orders. It is allocated across the relevant night orders
        when calculating contribution per order.

        **Experiment analysis**

        Night orders per assigned user are calculated using the complete
        assigned population, including users with zero night orders.
        The confidence interval and p-value are approximate statistical
        estimates and should be interpreted in light of the experiment
        design.

        **Raw-data audit**

        The deployment database stores the verified raw-data audit
        aggregates in raw_audit_summary. The complete raw_orders table
        is retained in the original local source database.

        **Cleaning-period scope**

        The clean delivered order count represents the full 16-week
        dataset. The operating and profitability analysis uses the
        post-launch period from 28 September through 22 November 2026.
        """
    )

st.caption(
    "ZIPPTOLYTICS | Night Owl Intelligence Platform | "
    "CFO Analytics | Data Analyst Track"
)
