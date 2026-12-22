# =====================================================================
# MALAYSIA PUBLIC TRANSPORT RIDERSHIP DASHBOARD — VERSION 3.1
# Enhanced Analytics & High-Contrast Edition
#
# Technologies: Python, Streamlit, Pandas, NumPy, Plotly
#
# RUN:
#   py -m pip install -r requirements.txt
#   streamlit run app.py
#
# Keep ridership_headline.csv in this folder, or upload it in the sidebar.
#
# IMPORTANT DATA LIMITATION:
# This dataset contains daily observations, not hourly timestamps.
# The dashboard therefore analyses dates, weekdays, weeks and months.
# =====================================================================


# ---------------------------------------------------------------------
# PART 1 — IMPORT LIBRARIES
# ---------------------------------------------------------------------
from pathlib import Path
import io

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ---------------------------------------------------------------------
# PART 2 — PAGE CONFIGURATION
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="Malaysia Public Transport | Ridership Analytics",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------------------
# PART 3 — HIGH-CONTRAST DESIGN SYSTEM
# ---------------------------------------------------------------------
# All text and chart elements use explicit colours. This avoids the
# common problem of light text being placed on a white/light background.

COLOURS = {
    "page": "#F3F6FA",
    "card": "#FFFFFF",
    "navy": "#142B4A",
    "heading": "#183653",
    "text": "#26384D",
    "muted": "#52657A",
    "subtle": "#718096",
    "border": "#D7E1EC",
    "grid": "#E5EBF2",
    "blue": "#1769AA",
    "teal": "#087E8B",
    "green": "#238636",
    "orange": "#C65D16",
    "red": "#B42318",
    "purple": "#6941C6",
}

# A manually selected palette with distinct, reasonably colour-blind-aware
# hues. Every service keeps the same colour in every visualization.
SERVICE_PALETTE = [
    "#1769AA", "#D1495B", "#168C72", "#8A4FFF",
    "#D97706", "#007C91", "#A23B72", "#5B7C2D",
    "#44546A", "#C2410C", "#2878B5", "#7A5195",
    "#2A9D8F", "#9C6644",
]

st.markdown(
    f"""
    <style>
    html, body, [class*="css"] {{
        font-family: "Segoe UI", Arial, sans-serif;
        color: {COLOURS["text"]} !important;
    }}

    .stApp {{
        background: {COLOURS["page"]};
    }}

    .block-container {{
        max-width: 1800px;
        padding-top: 1.45rem;
        padding-bottom: 3rem;
        padding-left: 2.2rem;
        padding-right: 2.2rem;
    }}

    h1, h2, h3, h4 {{
        color: {COLOURS["navy"]} !important;
        font-weight: 750 !important;
    }}

    h1 {{ font-size: 2.25rem !important; }}
    h2 {{ font-size: 1.65rem !important; }}
    h3 {{ font-size: 1.22rem !important; }}

    p, li, label, .stMarkdown, .stCaption {{
        color: {COLOURS["text"]} !important;
    }}

    [data-testid="stMetric"] {{
        background: {COLOURS["card"]};
        border: 1px solid {COLOURS["border"]};
        border-radius: 14px;
        padding: 17px 19px;
        box-shadow: 0 3px 12px rgba(20,43,74,.055);
    }}

    [data-testid="stMetricLabel"] {{
        color: {COLOURS["muted"]} !important;
        font-size: .95rem !important;
        font-weight: 650 !important;
    }}

    [data-testid="stMetricValue"] {{
        color: {COLOURS["navy"]} !important;
        font-size: 1.8rem !important;
        font-weight: 780 !important;
    }}

    [data-testid="stMetricDelta"] {{
        font-weight: 650 !important;
    }}

    [data-testid="stSidebar"] {{
        background: #EAF0F7;
    }}

    [data-testid="stSidebar"] * {{
        color: {COLOURS["text"]} !important;
    }}

    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] textarea {{
        color: {COLOURS["navy"]} !important;
        background: #FFFFFF !important;
    }}

    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background: {COLOURS["card"]};
        border: 1px solid {COLOURS["border"]};
        border-radius: 16px;
        padding: 1.05rem 1.15rem;
        box-shadow: 0 3px 14px rgba(20,43,74,.045);
    }}

    div[data-testid="stExpander"] {{
        background: #FFFFFF;
        border: 1px solid {COLOURS["border"]};
        border-radius: 11px;
    }}

    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p {{
        color: {COLOURS["navy"]} !important;
        font-weight: 700 !important;
    }}

    .section-kicker {{
        color: {COLOURS["blue"]} !important;
        font-size: .78rem;
        font-weight: 800;
        letter-spacing: .10em;
        text-transform: uppercase;
    }}

    .question {{
        color: {COLOURS["muted"]} !important;
        font-size: 1.02rem;
        line-height: 1.55;
        margin-top: -.3rem;
        margin-bottom: .9rem;
    }}

    .note {{
        color: {COLOURS["muted"]} !important;
        background: #F1F6FB;
        border-left: 4px solid {COLOURS["blue"]};
        padding: .75rem .9rem;
        border-radius: 7px;
        font-size: .91rem;
    }}

    .small-muted {{
        color: {COLOURS["muted"]} !important;
        font-size: .9rem;
    }}

    [data-testid="stDataFrame"] {{
        border: 1px solid {COLOURS["border"]};
        border-radius: 10px;
    }}

    div.stDownloadButton > button {{
        color: #FFFFFF !important;
        background: {COLOURS["blue"]} !important;
        border: 1px solid {COLOURS["blue"]} !important;
        border-radius: 9px;
        font-weight: 700;
    }}

    div.stDownloadButton > button:hover {{
        color: #FFFFFF !important;
        background: {COLOURS["navy"]} !important;
        border-color: {COLOURS["navy"]} !important;
    }}

    .stButton button {{
        font-weight: 650;
    }}

    /* -------------------------------------------------------------
       V3.1 FIX: Streamlit uploader and alert contrast
       ------------------------------------------------------------- */

    /* File uploader dropzone: force a light surface and dark text. */
    [data-testid="stFileUploaderDropzone"] {{
        background: #FFFFFF !important;
        border: 1.5px dashed #8298AE !important;
        border-radius: 12px !important;
    }}

    [data-testid="stFileUploaderDropzone"] *,
    [data-testid="stFileUploaderDropzone"] p,
    [data-testid="stFileUploaderDropzone"] span,
    [data-testid="stFileUploaderDropzone"] small {{
        color: #26384D !important;
        opacity: 1 !important;
    }}

    [data-testid="stFileUploaderDropzone"] button {{
        background: #EAF2FA !important;
        color: #142B4A !important;
        border: 1px solid #8298AE !important;
        font-weight: 700 !important;
    }}

    [data-testid="stFileUploaderDropzone"] button:hover {{
        background: #DCEAF7 !important;
        color: #142B4A !important;
        border-color: #1769AA !important;
    }}

    /* Uploaded-file row and remove control. */
    [data-testid="stFileUploader"] {{
        background: transparent !important;
    }}

    [data-testid="stFileUploader"] section,
    [data-testid="stFileUploader"] small,
    [data-testid="stFileUploader"] span {{
        color: #26384D !important;
    }}

    /* Streamlit alert components: prevent dark background + dark text. */
    [data-testid="stAlert"] {{
        background: #EAF2FA !important;
        border: 1px solid #B9CDE0 !important;
        border-left: 5px solid #1769AA !important;
        border-radius: 10px !important;
    }}

    [data-testid="stAlert"] *,
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span {{
        color: #183653 !important;
        opacity: 1 !important;
    }}

    /* Sidebar success message uses a pale green background. */
    [data-testid="stSidebar"] [data-testid="stAlert"] {{
        background: #E8F5EC !important;
        border: 1px solid #A9D4B5 !important;
        border-left: 5px solid #238636 !important;
    }}

    [data-testid="stSidebar"] [data-testid="stAlert"] * {{
        color: #174B2A !important;
    }}

    /* -------------------------------------------------------------
       V3.1 FIX: KPI and visualization-summary metric readability
       ------------------------------------------------------------- */

    [data-testid="stMetric"] {{
        min-width: 0 !important;
        overflow: visible !important;
        background: #FFFFFF !important;
    }}

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] *,
    [data-testid="stMetricLabel"] p {{
        color: #40566D !important;
        opacity: 1 !important;
        font-size: .91rem !important;
        line-height: 1.35 !important;
        font-weight: 700 !important;
        white-space: normal !important;
    }}

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] *,
    [data-testid="stMetricValue"] div {{
        color: #142B4A !important;
        opacity: 1 !important;
        font-size: clamp(1.05rem, 1.45vw, 1.65rem) !important;
        line-height: 1.25 !important;
        font-weight: 800 !important;
        white-space: normal !important;
        overflow-wrap: anywhere !important;
        word-break: normal !important;
    }}

    [data-testid="stMetricDelta"],
    [data-testid="stMetricDelta"] *,
    [data-testid="stMetricDelta"] svg {{
        color: #1769AA !important;
        fill: #1769AA !important;
        opacity: 1 !important;
        font-size: .84rem !important;
        line-height: 1.3 !important;
        font-weight: 700 !important;
        white-space: normal !important;
    }}

    /* Streamlit sometimes puts summary metrics in narrow columns. */
    [data-testid="stHorizontalBlock"] [data-testid="stMetric"] {{
        height: 100%;
        min-height: 112px;
    }}

    /* Captions were too pale in some themes. */
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] * {{
        color: #52657A !important;
        opacity: 1 !important;
    }}

    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------
# PART 4 — DATASET FIELD DEFINITIONS
# ---------------------------------------------------------------------
DATE_COLUMN = "date"

SERVICE_LABELS = {
    "bus_rkl": "Bus RKL",
    "bus_rkn": "Bus RKN",
    "bus_rpn": "Bus RPN",
    "rail_lrt_ampang": "LRT Ampang",
    "rail_mrt_kajang": "MRT Kajang",
    "rail_lrt_kj": "LRT Kelana Jaya",
    "rail_monorail": "Monorail",
    "rail_mrt_pjy": "MRT Putrajaya",
    "rail_lrt_shah_alam": "LRT Shah Alam",
    "rail_ets": "ETS",
    "rail_intercity": "Intercity",
    "rail_komuter_utara": "KTM Komuter Utara",
    "rail_tebrau": "Tebrau",
    "rail_komuter": "KTM Komuter",
}

WEEKDAY_ORDER = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
]

MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]


# ---------------------------------------------------------------------
# PART 5 — DATA LOADING AND CLEANING
# ---------------------------------------------------------------------
@st.cache_data(show_spinner="Loading and preparing the dataset...")
def load_and_clean_data(file_bytes: bytes) -> pd.DataFrame:
    """
    Cleaning operations:
    1. Read the uploaded CSV.
    2. Parse the date column.
    3. Convert service fields to numeric.
    4. Convert invalid text and negative counts to missing values.
    5. Remove invalid dates and duplicate dates.
    6. Create calendar fields for analysis.

    Missing ridership is not replaced with zero. A missing observation
    does not necessarily mean that no passengers used the service.
    """
    data = pd.read_csv(io.BytesIO(file_bytes))

    if DATE_COLUMN not in data.columns:
        raise ValueError(f"Required column '{DATE_COLUMN}' is missing.")

    data[DATE_COLUMN] = pd.to_datetime(
        data[DATE_COLUMN], errors="coerce"
    )
    data = data.dropna(subset=[DATE_COLUMN]).copy()

    service_columns = [
        field for field in SERVICE_LABELS if field in data.columns
    ]

    if not service_columns:
        raise ValueError("No recognized transport service columns found.")

    for field in service_columns:
        data[field] = pd.to_numeric(data[field], errors="coerce")
        data.loc[data[field] < 0, field] = np.nan

    data = data.sort_values(DATE_COLUMN)
    data = data.drop_duplicates(
        subset=[DATE_COLUMN], keep="last"
    ).reset_index(drop=True)

    data["Year"] = data[DATE_COLUMN].dt.year
    data["Month Number"] = data[DATE_COLUMN].dt.month
    data["Month"] = data[DATE_COLUMN].dt.month_name()
    data["Weekday"] = data[DATE_COLUMN].dt.day_name()
    data["Is Weekend"] = data[DATE_COLUMN].dt.dayofweek >= 5
    data["Day"] = data[DATE_COLUMN].dt.day

    return data


# ---------------------------------------------------------------------
# PART 6 — DATA SOURCE AND SIDEBAR
# ---------------------------------------------------------------------
st.sidebar.title("🚆 Dashboard Controls")
st.sidebar.markdown("### Dataset")

uploaded = st.sidebar.file_uploader(
    "Upload transportation CSV",
    type=["csv"],
    help="Upload the supplied ridership_headline CSV file.",
)

if uploaded is not None:
    file_bytes = uploaded.getvalue()
    source_name = uploaded.name
else:
    possible_files = [
        Path(__file__).parent / "ridership_headline.csv",
        Path(__file__).parent / "ridership_headline (1).csv",
    ]
    local_file = next(
        (item for item in possible_files if item.exists()), None
    )

    if local_file is None:
        st.title("Malaysia Public Transport Ridership Dashboard")
        st.warning(
            "Upload the CSV in the sidebar or place "
            "ridership_headline.csv beside app.py."
        )
        st.stop()

    file_bytes = local_file.read_bytes()
    source_name = local_file.name

try:
    df = load_and_clean_data(file_bytes)
except Exception as error:
    st.error(f"Unable to prepare the dataset: {error}")
    st.stop()

service_columns = [
    field for field in SERVICE_LABELS if field in df.columns
]

if df.empty or not service_columns:
    st.error("The dataset does not contain usable records.")
    st.stop()

DATA_START = df[DATE_COLUMN].min().date()
DATA_END = df[DATE_COLUMN].max().date()

SERVICE_COLOURS = {
    field: SERVICE_PALETTE[i % len(SERVICE_PALETTE)]
    for i, field in enumerate(service_columns)
}

st.sidebar.success("Dataset loaded")
st.sidebar.caption(f"File: {source_name}")
st.sidebar.caption(f"{len(df):,} dated records")
st.sidebar.caption(f"{len(service_columns)} transport services")

st.sidebar.markdown("---")
st.sidebar.markdown("### Navigation guide")
st.sidebar.markdown(
    """
    - Each visualization has its own filter panel.
    - Hover over chart elements for exact values.
    - Click legend entries to show or hide services.
    - Use the chart toolbar to zoom or export PNG.
    - Download each visualization's processed data.
    """
)
st.sidebar.markdown("---")
st.sidebar.caption(
    "The source contains daily data only. Hour-of-day analysis "
    "is not available."
)


# ---------------------------------------------------------------------
# PART 7 — REUSABLE FILTER AND CHART FUNCTIONS
# ---------------------------------------------------------------------
def friendly(field: str) -> str:
    """Return a readable transport service name."""
    return SERVICE_LABELS.get(
        field, field.replace("_", " ").title()
    )


def date_filter(prefix: str, label: str):
    """Create an independent date-range filter for each visualization."""
    chosen = st.date_input(
        label,
        value=(DATA_START, DATA_END),
        min_value=DATA_START,
        max_value=DATA_END,
        key=f"{prefix}_date_range",
    )

    if isinstance(chosen, (tuple, list)):
        if len(chosen) == 2:
            start, end = chosen
        elif len(chosen) == 1:
            start = end = chosen[0]
        else:
            start, end = DATA_START, DATA_END
    else:
        start = end = chosen

    if start > end:
        start, end = end, start

    return start, end


def apply_date_filter(data: pd.DataFrame, start, end):
    """Filter the dataset using inclusive calendar dates."""
    mask = (
        (data[DATE_COLUMN].dt.date >= start)
        & (data[DATE_COLUMN].dt.date <= end)
    )
    return data.loc[mask].copy()


def service_filter(prefix: str, default=None, label="Select services"):
    """Create an independent service selector for each chart."""
    if default is None:
        default = service_columns

    return st.multiselect(
        label,
        options=service_columns,
        default=default,
        format_func=friendly,
        key=f"{prefix}_service_select",
    )


def style_figure(fig, height=590, show_legend=True):
    """Apply consistent dark text, white background and readable axes."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        autosize=True,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Segoe UI, Arial, sans-serif",
            size=14,
            color=COLOURS["text"],
        ),
        title_font=dict(
            family="Segoe UI, Arial, sans-serif",
            size=21,
            color=COLOURS["navy"],
        ),
        legend=dict(
            title=dict(font=dict(size=13, color=COLOURS["navy"])),
            font=dict(size=12, color=COLOURS["text"]),
            bgcolor="rgba(255,255,255,0.96)",
            bordercolor=COLOURS["border"],
            borderwidth=1,
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            itemclick="toggle",
            itemdoubleclick="toggleothers",
        ),
        hoverlabel=dict(
            bgcolor="#142B4A",
            bordercolor="#142B4A",
            font=dict(
                family="Segoe UI, Arial, sans-serif",
                size=14,
                color="#FFFFFF",
            ),
            align="left",
        ),
        margin=dict(l=75, r=45, t=95, b=75),
    )

    fig.update_xaxes(
        title_font=dict(size=15, color=COLOURS["navy"]),
        tickfont=dict(size=13, color=COLOURS["text"]),
        showgrid=True,
        gridcolor=COLOURS["grid"],
        zeroline=False,
        automargin=True,
        color=COLOURS["text"],
    )
    fig.update_yaxes(
        title_font=dict(size=15, color=COLOURS["navy"]),
        tickfont=dict(size=13, color=COLOURS["text"]),
        showgrid=True,
        gridcolor=COLOURS["grid"],
        zeroline=False,
        automargin=True,
        color=COLOURS["text"],
    )

    if not show_legend:
        fig.update_layout(showlegend=False)

    return fig


def download_data_button(data, filename, key):
    """Download the records used to create a visualization."""
    content = data.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇ Download chart data (CSV)",
        data=content,
        file_name=filename,
        mime="text/csv",
        key=key,
    )


def chart_export_config(filename):
    """Configure Plotly toolbar export options."""
    return {
        "displaylogo": False,
        "scrollZoom": True,
        "toImageButtonOptions": {
            "format": "png",
            "filename": filename,
            "scale": 2,
        },
    }


def add_chart_summary(title, text):
    """Display a concise interpretation below an individual chart."""
    st.markdown(f"**{title}**")
    st.markdown(
        f'<div class="note">{text}</div>',
        unsafe_allow_html=True,
    )


def make_service_summary(data, services):
    """Return total, mean, median, coverage and maximum for each service."""
    rows = []
    for field in services:
        series = data[field].dropna()
        if series.empty:
            continue

        max_index = data[field].idxmax()
        max_date = data.loc[max_index, DATE_COLUMN]

        rows.append({
            "Service": friendly(field),
            "Total ridership": series.sum(),
            "Average per recorded day": series.mean(),
            "Median per recorded day": series.median(),
            "Available records": int(series.count()),
            "Missing records": int(data[field].isna().sum()),
            "Highest daily ridership": series.max(),
            "Date of highest ridership": max_date.strftime("%d %b %Y"),
        })

    return pd.DataFrame(rows)


def pct_change(first, last):
    """Calculate percentage change while guarding against zero baselines."""
    if pd.isna(first) or pd.isna(last) or first == 0:
        return np.nan
    return ((last - first) / abs(first)) * 100


# ---------------------------------------------------------------------
# PART 8 — DASHBOARD HEADER AND DATASET OVERVIEW
# ---------------------------------------------------------------------
st.title("Malaysia Public Transport Ridership Dashboard")
st.markdown(
    """
    Explore ridership trends, compare public transportation services,
    identify weekday usage patterns and examine how service contributions
    change over time.
    """
)

st.markdown(
    f"""
    <div class="small-muted">
    <b>Source file:</b> {source_name}
    &nbsp; | &nbsp; <b>Data coverage:</b> {DATA_START:%d %b %Y}
    – {DATA_END:%d %b %Y}
    &nbsp; | &nbsp; <b>Services:</b> {len(service_columns)}
    &nbsp; | &nbsp; <b>Daily records:</b> {len(df):,}
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div style="
        background:#EAF2FA;
        color:#183653;
        border:1px solid #B9CDE0;
        border-left:5px solid #1769AA;
        border-radius:10px;
        padding:13px 17px;
        font-size:0.94rem;
        line-height:1.55;
        font-weight:600;
        margin:0.6rem 0 1rem 0;
    ">
        <span style="color:#142B4A;font-weight:800;">Interpretation note:</span>
        This dataset contains daily observations. It does not contain hourly
        timestamps, so this dashboard cannot identify morning, afternoon or
        evening peak hours.
    </div>
    """,
    unsafe_allow_html=True,
)

# Each row's total is the sum of available service values. If a service
# is missing on a date, that date's total may be incomplete.
df["Available Services Daily Total"] = df[service_columns].sum(
    axis=1, min_count=1
)
daily_overall = df["Available Services Daily Total"].dropna()

overall_total = daily_overall.sum()
overall_average = daily_overall.mean()
overall_peak = daily_overall.max()
overall_peak_date = df.loc[
    df["Available Services Daily Total"].idxmax(), DATE_COLUMN
].strftime("%d %b %Y")

st.markdown("### Dataset overview")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Recorded ridership total", f"{overall_total:,.0f}")
m2.metric("Average daily recorded total", f"{overall_average:,.0f}")
m3.metric("Highest daily recorded total", f"{overall_peak:,.0f}")
m4.metric("Date of highest total", overall_peak_date)

st.caption(
    "Overview figures use the full dataset. Daily totals include available "
    "service values only; incomplete service coverage can affect comparisons."
)


# ---------------------------------------------------------------------
# PART 9 — VISUALIZATION 1: MULTI-SERIES LINE CHART
# ---------------------------------------------------------------------
st.markdown("---")
st.markdown(
    '<div class="section-kicker">Visualization 01</div>',
    unsafe_allow_html=True,
)
st.header("Daily Ridership Trends — Line Chart")
st.markdown(
    '<div class="question"><b>Research question:</b> How does daily '
    'ridership change over time for each public transportation service, '
    'and which services show the strongest increases or decreases?</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    with st.expander("⚙ Line chart filters and analysis settings", expanded=True):
        c1, c2, c3 = st.columns([1.2, 1.1, 2.2])

        with c1:
            line_start, line_end = date_filter(
                "line", "Select line chart date range"
            )
            line_grouping = st.selectbox(
                "Time grouping",
                ["Daily", "Weekly average", "Monthly average"],
                key="line_grouping",
            )

        with c2:
            line_smoothing = st.selectbox(
                "Trend line",
                ["No moving average", "7-day moving average", "30-day moving average"],
                key="line_smoothing",
            )
            line_markers = st.checkbox(
                "Show observation markers",
                value=False,
                key="line_markers",
            )

        with c3:
            line_services = service_filter(
                "line",
                label="Select transport services to compare",
            )

    line_data = apply_date_filter(df, line_start, line_end)

    if not line_services:
        st.warning("Select at least one service to display the line chart.")
    elif line_data.empty:
        st.warning("No observations exist within this date range.")
    else:
        line_base = line_data.set_index(DATE_COLUMN)[line_services]

        if line_grouping == "Weekly average":
            line_values = line_base.resample("W").mean()
        elif line_grouping == "Monthly average":
            line_values = line_base.resample("MS").mean()
        else:
            line_values = line_base.copy()

        if line_smoothing == "7-day moving average":
            line_values = line_values.rolling(
                window=7, min_periods=1
            ).mean()
        elif line_smoothing == "30-day moving average":
            line_values = line_values.rolling(
                window=30, min_periods=1
            ).mean()

        line_long = (
            line_values.rename(columns=friendly)
            .reset_index()
            .melt(
                id_vars=[DATE_COLUMN],
                var_name="Transport service",
                value_name="Ridership",
            )
            .dropna(subset=["Ridership"])
        )

        if line_long.empty:
            st.warning("No numeric observations are available for this selection.")
        else:
            line_colour_map = {
                friendly(field): SERVICE_COLOURS[field]
                for field in line_services
            }

            fig_line = px.line(
                line_long,
                x=DATE_COLUMN,
                y="Ridership",
                color="Transport service",
                color_discrete_map=line_colour_map,
                markers=line_markers,
                labels={
                    DATE_COLUMN: "Date",
                    "Ridership": "Recorded ridership",
                },
            )

            fig_line.update_traces(
                line=dict(width=2.8),
                marker=dict(size=6),
                connectgaps=False,
                hovertemplate=(
                    "<b>%{fullData.name}</b><br>"
                    "Date: %{x|%d %b %Y}<br>"
                    "Ridership: %{y:,.0f}<extra></extra>"
                ),
            )
            fig_line.update_xaxes(rangeslider_visible=True)
            fig_line.update_yaxes(rangemode="tozero")
            style_figure(fig_line, height=650)

            st.plotly_chart(
                fig_line,
                use_container_width=True,
                config=chart_export_config("v3_line_chart"),
            )

            # Detailed service statistics for the selected period.
            line_stats = make_service_summary(line_data, line_services)

            if not line_stats.empty:
                best_mean = line_stats.loc[
                    line_stats["Average per recorded day"].idxmax()
                ]
                highest_peak = line_stats.loc[
                    line_stats["Highest daily ridership"].idxmax()
                ]

                s1, s2, s3 = st.columns(3)
                s1.metric(
                    "Highest average service",
                    best_mean["Service"],
                    f"{best_mean['Average per recorded day']:,.0f} per recorded day",
                )
                s2.metric(
                    "Largest single-day observation",
                    highest_peak["Service"],
                    f"{highest_peak['Highest daily ridership']:,.0f}",
                )
                s3.metric(
                    "Services selected",
                    f"{len(line_stats)}",
                    f"{line_long[DATE_COLUMN].nunique():,} plotted dates",
                )

                # Compare the first and last available grouped values.
                trend_rows = []
                for service in line_services:
                    valid = line_values[service].dropna()
                    if valid.empty:
                        continue
                    first_val = valid.iloc[0]
                    last_val = valid.iloc[-1]
                    trend_rows.append({
                        "Service": friendly(service),
                        "First plotted value": first_val,
                        "Last plotted value": last_val,
                        "Change (%)": pct_change(first_val, last_val),
                    })

                trend_table = pd.DataFrame(trend_rows)
                if not trend_table.empty:
                    st.markdown("**Trend comparison**")
                    st.dataframe(
                        trend_table.style.format({
                            "First plotted value": "{:,.0f}",
                            "Last plotted value": "{:,.0f}",
                            "Change (%)": "{:+.1f}%",
                        }),
                        use_container_width=True,
                        hide_index=True,
                    )

                add_chart_summary(
                    "How to interpret this chart",
                    "Each coloured line represents one selected transport "
                    "service. A rising line indicates an increase in recorded "
                    "ridership, while a falling line indicates a decrease. "
                    "The moving-average option smooths short-term fluctuations. "
                    "Percentage changes compare the first and last available "
                    "plotted values in the selected period.",
                )

                download_data_button(
                    line_long,
                    "v3_line_chart_data.csv",
                    "download_line_v3",
                )


# ---------------------------------------------------------------------
# PART 10 — VISUALIZATION 2: RANKED BAR CHART
# ---------------------------------------------------------------------
st.markdown("---")
st.markdown(
    '<div class="section-kicker">Visualization 02</div>',
    unsafe_allow_html=True,
)
st.header("Transport Service Comparison — Bar Chart")
st.markdown(
    '<div class="question"><b>Research question:</b> Which transport '
    'services record the highest and lowest ridership during the selected '
    'period, and how do their daily averages compare?</div>',    unsafe_allow_html=True,
)

with st.container(border=True):
    with st.expander("⚙ Bar chart filters and analysis settings", expanded=True):
        b1, b2, b3 = st.columns([1.2, 1.4, 2.1])

        with b1:
            bar_start, bar_end = date_filter(
                "bar", "Select bar chart date range"
            )
            bar_measure = st.selectbox(
                "Comparison measure",
                ["Total ridership", "Average per recorded day", "Median per recorded day"],
                key="bar_measure",
            )

        with b2:
            bar_order = st.selectbox(
                "Ranking order",
                ["Highest to lowest", "Lowest to highest"],
                key="bar_order",
            )
            bar_limit = st.selectbox(
                "Number of services",
                ["All services", "Top 5", "Top 10"],
                key="bar_limit",
            )

        with b3:
            bar_services = service_filter(
                "bar",
                label="Select services to compare",
            )

    bar_data = apply_date_filter(df, bar_start, bar_end)

    if not bar_services:
        st.warning("Select at least one service for the bar chart.")
    elif bar_data.empty:
        st.warning("No observations exist within this date range.")
    else:
        bar_summary = make_service_summary(bar_data, bar_services)

        if not bar_summary.empty:
            if bar_measure == "Total ridership":
                value_field = "Total ridership"
            elif bar_measure == "Average per recorded day":
                value_field = "Average per recorded day"
            else:
                value_field = "Median per recorded day"

            bar_summary = bar_summary.sort_values(
                value_field,
                ascending=(bar_order == "Lowest to highest"),
            )

            if bar_limit == "Top 5":
                bar_summary = bar_summary.head(5)
            elif bar_limit == "Top 10":
                bar_summary = bar_summary.head(10)

            fig_bar = px.bar(
                bar_summary,
                x=value_field,
                y="Service",
                orientation="h",
                color="Service",
                color_discrete_map={
                    friendly(field): SERVICE_COLOURS[field]
                    for field in bar_services
                },
                text=value_field,
                custom_data=[
                    "Available records",
                    "Missing records",
                    "Average per recorded day",
                    "Total ridership",
                ],
                labels={
                    value_field: bar_measure,
                    "Service": "Transport service",
                },
            )

            fig_bar.update_traces(
                texttemplate="%{x:,.0f}",
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    f"{bar_measure}: " + "%{x:,.0f}<br>"
                    "Available records: %{customdata[0]:,}<br>"
                    "Missing records: %{customdata[1]:,}<br>"
                    "Average per recorded day: %{customdata[2]:,.0f}<br>"
                    "Total ridership: %{customdata[3]:,.0f}"
                    "<extra></extra>"
                ),
            )
            fig_bar.update_layout(
                showlegend=False,
                xaxis_title=bar_measure,
                yaxis_title="Transport service",
            )
            fig_bar.update_xaxes(rangemode="tozero")
            style_figure(
                fig_bar,
                height=max(500, 48 * len(bar_summary) + 160),
                show_legend=False,
            )

            st.plotly_chart(
                fig_bar,
                use_container_width=True,
                config=chart_export_config("v3_bar_chart"),
            )

            highest = bar_summary.loc[bar_summary[value_field].idxmax()]
            lowest = bar_summary.loc[bar_summary[value_field].idxmin()]

            q1, q2, q3 = st.columns(3)
            q1.metric(
                "Highest-ranked service",
                highest["Service"],
                f"{highest[value_field]:,.0f}",
            )
            q2.metric(
                "Lowest-ranked service",
                lowest["Service"],
                f"{lowest[value_field]:,.0f}",
            )
            q3.metric(
                "Services compared",
                len(bar_summary),
                f"{bar_summary['Available records'].sum():,} available records combined",
            )

            st.markdown("**Detailed service ranking**")
            st.dataframe(
                bar_summary.style.format({
                    "Total ridership": "{:,.0f}",
                    "Average per recorded day": "{:,.1f}",
                    "Median per recorded day": "{:,.1f}",
                    "Highest daily ridership": "{:,.0f}",
                }),
                use_container_width=True,
                hide_index=True,
            )

            add_chart_summary(
                "How to interpret this chart",
                "Longer bars indicate higher values for the selected measure. "
                "Total ridership measures accumulated recorded usage, while "
                "average and median per recorded day help compare services "
                "when their numbers of available observations differ. "
                "Always consider the available-records column before drawing "
                "conclusions from total values.",
            )

            download_data_button(
                bar_summary,
                "v3_bar_chart_service_ranking.csv",
                "download_bar_v3",
            )
        else:
            st.warning("No numeric service records are available.")


# ---------------------------------------------------------------------
# PART 11 — VISUALIZATION 3: WEEKDAY HEATMAP
# ---------------------------------------------------------------------
st.markdown("---")
st.markdown(
    '<div class="section-kicker">Visualization 03</div>',
    unsafe_allow_html=True,
)
st.header("Weekday Ridership Patterns — Heatmap")
st.markdown(
    '<div class="question"><b>Research question:</b> Which weekdays '
    'experience higher or lower average daily ridership for each '
    'transportation service?</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    with st.expander("⚙ Heatmap filters and analysis settings", expanded=True):
        h1, h2, h3 = st.columns([1.2, 1.2, 2.2])

        with h1:
            heat_start, heat_end = date_filter(
                "heatmap", "Select heatmap date range"
            )
            heat_stat = st.selectbox(
                "Cell calculation",
                ["Average", "Median"],
                key="heat_stat",
            )

        with h2:
            heat_scale = st.selectbox(
                "Colour scale",
                ["YlGnBu", "Blues", "Cividis", "Viridis"],
                key="heat_scale",
            )
            heat_show_values = st.checkbox(
                "Show values inside cells",
                value=False,
                key="heat_values",
                help="Turn on cell labels for smaller selections.",
            )

        with h3:
            heat_services = service_filter(
                "heatmap",
                label="Select services for weekday comparison",
            )

    heat_data = apply_date_filter(df, heat_start, heat_end)

    if not heat_services:
        st.warning("Select at least one service for the heatmap.")
    elif heat_data.empty:
        st.warning("No observations exist within this date range.")
    else:
        heat_long = heat_data.melt(
            id_vars=[DATE_COLUMN],
            value_vars=heat_services,
            var_name="Service field",
            value_name="Ridership",
        ).dropna(subset=["Ridership"])

        heat_long["Transport service"] = heat_long["Service field"].map(friendly)
        heat_long["Weekday"] = heat_long[DATE_COLUMN].dt.day_name()

        aggregate_function = "mean" if heat_stat == "Average" else "median"

        heat_summary = (
            heat_long.groupby(
                ["Transport service", "Weekday"],
                observed=False,
            )["Ridership"]
            .agg(aggregate_function)
            .reset_index()
        )

        heat_pivot = heat_summary.pivot(
            index="Transport service",
            columns="Weekday",
            values="Ridership",
        )
        heat_pivot = heat_pivot.reindex(
            columns=[day for day in WEEKDAY_ORDER if day in heat_pivot.columns]
        )
        heat_pivot = heat_pivot.reindex(
            index=[friendly(field) for field in heat_services]
        )

        fig_heat = go.Figure(
            data=go.Heatmap(
                z=heat_pivot.values,
                x=heat_pivot.columns.tolist(),
                y=heat_pivot.index.tolist(),
                colorscale=heat_scale,
                colorbar=dict(
                    title=dict(
                        text=f"{heat_stat} daily<br>ridership",
                        font=dict(size=13, color=COLOURS["navy"]),
                    ),
                    tickfont=dict(size=12, color=COLOURS["text"]),
                    outlinecolor=COLOURS["border"],
                    outlinewidth=1,
                ),
                xgap=3,
                ygap=3,
                hoverongaps=False,
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Weekday: %{x}<br>"
                    f"{heat_stat} ridership: " + "%{z:,.0f}"
                    "<extra></extra>"
                ),
                text=(
                    np.vectorize(
                        lambda value: "" if pd.isna(value) else f"{value:,.0f}"
                    )(heat_pivot.values)
                    if heat_show_values else None
                ),
                texttemplate="%{text}" if heat_show_values else None,
                textfont=dict(size=10, color="#142B4A"),
            )
        )

        fig_heat.update_layout(
            xaxis_title="Day of week",
            yaxis_title="Transport service",
        )
        style_figure(
            fig_heat,
            height=max(550, 42 * len(heat_pivot) + 190),
            show_legend=False,
        )

        st.plotly_chart(
            fig_heat,
            use_container_width=True,
            config=chart_export_config("v3_weekday_heatmap"),
        )

        # Find busiest and quietest weekdays for each service.
        weekday_findings = []
        for service_name, row in heat_pivot.iterrows():
            valid = row.dropna()
            if valid.empty:
                continue
            weekday_findings.append({
                "Transport service": service_name,
                "Highest average weekday": valid.idxmax(),
                "Highest weekday value": valid.max(),
                "Lowest average weekday": valid.idxmin(),
                "Lowest weekday value": valid.min(),
                "Difference": valid.max() - valid.min(),
            })

        findings_df = pd.DataFrame(weekday_findings)

        # Overall weekday average across the selected services.
        weekday_overall = heat_long.groupby("Weekday")["Ridership"].mean()
        weekday_overall = weekday_overall.reindex(WEEKDAY_ORDER).dropna()

        if not weekday_overall.empty:
            busiest_day = weekday_overall.idxmax()
            quietest_day = weekday_overall.idxmin()

            w1, w2, w3 = st.columns(3)
            w1.metric(
                "Highest overall weekday",
                busiest_day,
                f"{weekday_overall.max():,.0f} average",
            )
            w2.metric(
                "Lowest overall weekday",
                quietest_day,
                f"{weekday_overall.min():,.0f} average",
            )
            w3.metric(
                "Services analysed",
                len(findings_df),
                "Weekday comparison",
            )

        st.markdown("**Weekday pattern by service**")
        st.dataframe(
            findings_df.style.format({
                "Highest weekday value": "{:,.0f}",
                "Lowest weekday value": "{:,.0f}",
                "Difference": "{:,.0f}",
            }),
            use_container_width=True,
            hide_index=True,
        )

        add_chart_summary(
            "How to interpret this heatmap",
            "Each row represents a transport service and each column represents "
            "a weekday. The colour intensity represents the selected average "
            "or median ridership measure. Hover over any cell to inspect its "
            "exact value. The busiest and quietest weekday summaries are based "
            "on the selected services and date range.",
        )

        download_data_button(
            heat_summary,
            "v3_heatmap_weekday_summary.csv",
            "download_heatmap_v3",
        )


# ---------------------------------------------------------------------
# PART 12 — VISUALIZATION 4: STACKED AREA CHART
# ---------------------------------------------------------------------
st.markdown("---")
st.markdown(
    '<div class="section-kicker">Visualization 04</div>',
    unsafe_allow_html=True,
)
st.header("Ridership Composition — Stacked Area Chart")
st.markdown(
    '<div class="question"><b>Research question:</b> How does each '
    'transportation service contribute to selected-service ridership, '
    'and how does its contribution change over time?</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    with st.expander("⚙ Stacked area filters and analysis settings", expanded=True):
        a1, a2, a3 = st.columns([1.2, 1.25, 2.1])

        with a1:
            area_start, area_end = date_filter(
                "area", "Select stacked area date range"
            )
            area_grouping = st.selectbox(
                "Time grouping",
                ["Monthly average", "Weekly average", "Daily"],
                key="area_grouping",
            )

        with a2:
            area_mode = st.radio(
                "Area calculation",
                ["Stacked ridership", "100% contribution"],
                key="area_mode",
                help="100% contribution compares each service's share of the available selected-service total.",
            )
            area_top = st.checkbox(
                "Start with top 8 services",
                value=True,
                key="area_top",
            )

        with a3:
            # The default top-eight selection keeps the chart readable.
            totals_for_default = df[service_columns].sum(min_count=1)
            top_default = (
                totals_for_default.nlargest(min(8, len(service_columns)))
                .index.tolist()
            )
            area_services = service_filter(
                "area",
                default=top_default if area_top else service_columns,
                label="Select services contributing to the area chart",
            )

    area_data = apply_date_filter(df, area_start, area_end)

    if not area_services:
        st.warning("Select at least one service for the stacked area chart.")
    elif area_data.empty:
        st.warning("No observations exist within this date range.")
    else:
        area_base = area_data.set_index(DATE_COLUMN)[area_services]

        if area_grouping == "Weekly average":
            area_values = area_base.resample("W").mean()
        elif area_grouping == "Monthly average":
            area_values = area_base.resample("MS").mean()
        else:
            area_values = area_base.copy()

        if area_mode == "100% contribution":
            row_total = area_values.sum(axis=1, min_count=1)
            area_values = area_values.div(row_total.replace(0, np.nan), axis=0) * 100
            y_axis_title = "Share of selected-service ridership (%)"
            hover_number = ".1f"
        else:
            y_axis_title = "Average daily ridership"
            hover_number = ",.0f"

        area_long = (
            area_values.rename(columns=friendly)
            .reset_index()
            .melt(
                id_vars=[DATE_COLUMN],
                var_name="Transport service",
                value_name="Ridership",
            )
            .dropna(subset=["Ridership"])
        )

        fig_area = px.area(
            area_long,
            x=DATE_COLUMN,
            y="Ridership",
            color="Transport service",
            color_discrete_map={
                friendly(field): SERVICE_COLOURS[field]
                for field in area_services
            },
            labels={
                DATE_COLUMN: "Date",
                "Ridership": y_axis_title,
            },
        )

        fig_area.update_traces(
            line=dict(width=1.25),
            hovertemplate=(
                "<b>%{fullData.name}</b><br>"
                "Date: %{x|%d %b %Y}<br>"
                "Value: %{y:" + hover_number + "}"
                "<extra></extra>"
            ),
        )
        fig_area.update_layout(yaxis_title=y_axis_title)
        fig_area.update_xaxes(rangeslider_visible=True)
        style_figure(fig_area, height=650)

        st.plotly_chart(
            fig_area,
            use_container_width=True,
            config=chart_export_config("v3_stacked_area_chart"),
        )

        # Contribution summary for the selected period.
        area_totals = area_data[area_services].sum(min_count=1)
        contribution_total = area_totals.sum(min_count=1)

        contribution_rows = []
        for field in area_services:
            value = area_totals.get(field, np.nan)
            share = (
                value / contribution_total * 100
                if pd.notna(value) and pd.notna(contribution_total)
                and contribution_total != 0
                else np.nan
            )
            contribution_rows.append({
                "Transport service": friendly(field),
                "Recorded ridership": value,
                "Share of selected-service total (%)": share,
                "Available records": int(area_data[field].notna().sum()),
            })

        contribution_df = pd.DataFrame(contribution_rows).dropna(
            subset=["Recorded ridership"]
        ).sort_values("Recorded ridership", ascending=False)

        if not contribution_df.empty:
            leading = contribution_df.iloc[0]
            total_share = contribution_df["Share of selected-service total (%)"].sum()

            z1, z2, z3 = st.columns(3)
            z1.metric(
                "Largest selected contribution",
                leading["Transport service"],
                f"{leading['Share of selected-service total (%)']:.1f}% of selected total",
            )
            z2.metric(
                "Services included",
                len(contribution_df),
                "In the current area chart",
            )
            z3.metric(
                "Combined share",
                f"{total_share:.1f}%",
                "Of selected-service total",
            )

            st.markdown("**Service contribution summary**")
            st.dataframe(
                contribution_df.style.format({
                    "Recorded ridership": "{:,.0f}",
                    "Share of selected-service total (%)": "{:.1f}%",
                }),
                use_container_width=True,
                hide_index=True,
            )

        add_chart_summary(
            "How to interpret this chart",
            "The stacked areas show how selected services contribute to the "
            "combined recorded ridership over time. The stacked-ridership mode "
            "compares volume, while 100% contribution compares each service's "
            "relative share on each date or period. The share is calculated "
            "only from the services selected for this chart.",
        )

        download_data_button(
            area_long,
            "v3_stacked_area_chart_data.csv",
            "download_area_v3",
        )


# ---------------------------------------------------------------------
# PART 13 — OVERALL FINDINGS
# ---------------------------------------------------------------------
st.markdown("---")
st.markdown(
    '<div class="section-kicker">Dashboard interpretation</div>',
    unsafe_allow_html=True,
)
st.header("Overall Findings and Key Observations")

st.markdown(
    """
    The four visualizations work together to explain different aspects of
    public transportation usage. The line chart focuses on changes over
    time, the bar chart compares services, the heatmap examines weekday
    patterns, and the stacked area chart describes the composition of
    selected-service ridership.
    """
)

full_summary = make_service_summary(df, service_columns)

if not full_summary.empty:
    overall_top = full_summary.loc[
        full_summary["Total ridership"].idxmax()
    ]
    overall_low = full_summary.loc[
        full_summary["Total ridership"].idxmin()
    ]

    f1, f2, f3 = st.columns(3)
    f1.metric(
        "Highest total service",
        overall_top["Service"],
        f"{overall_top['Total ridership']:,.0f}",
    )
    f2.metric(
        "Lowest total service",
        overall_low["Service"],
        f"{overall_low['Total ridership']:,.0f}",
    )
    f3.metric(
        "Services in dataset",
        len(full_summary),
        "Across full available coverage",
    )

    st.markdown("**Full dataset service overview**")
    st.dataframe(
        full_summary[[
            "Service",
            "Total ridership",
            "Average per recorded day",
            "Available records",
            "Missing records",
        ]].style.format({
            "Total ridership": "{:,.0f}",
            "Average per recorded day": "{:,.1f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

st.caption(
    "These findings are descriptive. They do not explain the causes of "
    "ridership changes. Different service coverage periods and missing "
    "observations must be considered when comparing totals."
)


# ---------------------------------------------------------------------
# PART 14 — DATA QUALITY, COVERAGE AND METHODOLOGY
# ---------------------------------------------------------------------
st.markdown("---")
st.header("Data Quality and Methodology")

with st.expander("Read data cleaning procedures"):
    st.markdown(
        """
        1. The CSV file is loaded using Pandas.
        2. The date column is converted into a datetime format.
        3. Invalid date records are removed.
        4. Ridership fields are converted into numeric values.
        5. Invalid text and negative ridership values are treated as missing.
        6. Duplicate dates are removed, keeping the last occurrence.
        7. Year, month, weekday and weekend fields are derived for analysis.
        8. Missing ridership values are retained as missing rather than
           automatically replaced with zero.
        """
    )

with st.expander("View service data coverage"):
    coverage = pd.DataFrame({
        "Transport service": [friendly(field) for field in service_columns],
        "Available records": [
            int(df[field].notna().sum()) for field in service_columns
        ],
        "Missing records": [
            int(df[field].isna().sum()) for field in service_columns
        ],
        "Coverage (%)": [
            df[field].notna().mean() * 100 for field in service_columns
        ],
    }).sort_values("Coverage (%)", ascending=False)

    st.dataframe(
        coverage.style.format({"Coverage (%)": "{:.1f}%"}),
        use_container_width=True,
        hide_index=True,
    )

with st.expander("Definitions and limitations"):
    st.markdown(
        """
        **Total ridership:** Sum of available recorded values for a service.

        **Average per recorded day:** Mean of the non-missing daily values
        for that service.

        **Median per recorded day:** Middle value of the non-missing daily
        observations.

        **Percentage contribution:** A selected service's value divided by
        the sum of available values for all services selected in the area
        chart, multiplied by 100.

        **Data limitations:**
        - The dataset has daily observations and no hourly time field.
        - Different services have different coverage periods.
        - Missing values can make combined daily totals incomplete.
        - Total ridership can be affected by how many observations exist.
        - Recorded ridership does not necessarily represent unique people.
        - The dashboard describes patterns but cannot establish the causes
          of changes without additional contextual data.
        """
    )


# ---------------------------------------------------------------------
# PART 15 — FOOTER
# ---------------------------------------------------------------------
st.markdown("---")
st.markdown(
    """
    <div style="
        color:#52657A;
        font-size:.88rem;
        text-align:center;
        padding:.6rem;
    ">
    Malaysia Public Transport Ridership Dashboard · Version 3.1
    <br>
    Developed with Python, Streamlit, Pandas, NumPy and Plotly
    </div>
    """,
    unsafe_allow_html=True,
)