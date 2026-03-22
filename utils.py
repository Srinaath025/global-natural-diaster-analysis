import pandas as pd
import streamlit as st
import plotly.express as px


DISASTER_COLORS = {
    "Earthquake": "#d62728",
    "Flood": "#1f77b4",
    "Storm": "#7b2cbf",
    "Wildfire": "#ff7f0e",
    "Drought": "#8c564b",
    "Landslide": "#6c757d",
    "Volcanic activity": "#e63946",
    "Extreme temperature": "#17becf",
    "Epidemic": "#2ca02c",
    "Mass movement (wet)": "#bcbd22",
    "Mass movement (dry)": "#8c6d31",
    "Insect infestation": "#2e8b57",
    "Fog": "#94a3b8",
    "Unknown": "#64748b",
}


@st.cache_data
def load_data():
    df = pd.read_csv("data/disasters.csv")

    expected_cols = [
        "year", "month", "country", "continent", "disaster_type", "disaster_subtype",
        "deaths", "affected_population", "damage", "latitude", "longitude"
    ]

    for col in expected_cols:
        if col not in df.columns:
            if col in ["deaths", "affected_population", "damage"]:
                df[col] = 0
            elif col in ["latitude", "longitude"]:
                df[col] = pd.NA
            elif col == "month":
                df[col] = 0
            else:
                df[col] = "Unknown"

    df["year"] = pd.to_numeric(df["year"], errors="coerce").fillna(0).astype(int)
    df["month"] = pd.to_numeric(df["month"], errors="coerce").fillna(0).astype(int)
    df["deaths"] = pd.to_numeric(df["deaths"], errors="coerce").fillna(0)
    df["affected_population"] = pd.to_numeric(df["affected_population"], errors="coerce").fillna(0)
    df["damage"] = pd.to_numeric(df["damage"], errors="coerce").fillna(0)
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

    for col in ["country", "continent", "disaster_type", "disaster_subtype"]:
        df[col] = df[col].astype(str).replace({"nan": "Unknown", "": "Unknown"}).fillna("Unknown")

    return df


def apply_custom_css():
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(180deg, #f8fbff 0%, #eef4fb 100%);
    }

    .main-title {
        font-size: 2.1rem;
        font-weight: 800;
        color: #102a43;
        margin-bottom: 0.15rem;
    }

    .subtitle {
        color: #486581;
        font-size: 0.98rem;
        margin-bottom: 1rem;
    }

    .section-title {
        font-size: 1.12rem;
        font-weight: 700;
        color: #102a43;
        margin: 0.2rem 0 0.8rem 0;
    }

    .panel {
        background: rgba(255,255,255,0.95);
        border: 1px solid rgba(148,163,184,0.18);
        border-radius: 18px;
        padding: 14px 14px 6px 14px;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.05);
        margin-bottom: 1rem;
    }

    .filter-box {
        background: #ffffff;
        border: 1px solid #dbe7f3;
        border-radius: 14px;
        padding: 12px 16px;
        margin-bottom: 14px;
        color: #102a43;
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.04);
        font-size: 14px;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid rgba(148,163,184,0.18);
        padding: 14px 16px;
        border-radius: 16px;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.05);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #102a43 0%, #243b53 100%);
        padding-top: 12px;
    }

    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] label {
        color: white !important;
    }

    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div,
    [data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] > div,
    [data-testid="stSidebar"] .stSlider {
        color: #102a43 !important;
    }
                /* sidebar navigation text */
[data-testid="stSidebarNav"] span {
    color: #cbd5e1 !important;
    font-weight: 500;
}

/* hover effect */
[data-testid="stSidebarNav"] span:hover {
    color: #f1f5f9 !important;
}

/* active page */
[data-testid="stSidebarNav"] li div {
    color: #f8fafc !important;
}
        
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#102a43,#243b53);
}

/* All sidebar text */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: white !important;
}

/* Filter headings */
[data-testid="stSidebar"] .stMarkdown {
    color: white !important;
}

/* Slider numbers */
[data-testid="stSidebar"] .stSlider {
    color: white !important;
}

/* Dropdown label text */
[data-testid="stSidebar"] .stSelectbox label {
    color: white !important;
}

/* Multiselect label */
[data-testid="stSidebar"] .stMultiSelect label {
    color: white !important;
}

/* Navigation links */
[data-testid="stSidebarNav"] span {
    color: #e2e8f0 !important;
}

/* Hover navigation */
[data-testid="stSidebarNav"] span:hover {
    color: white !important;
}


    </style>
    """, unsafe_allow_html=True)


def render_header(title, subtitle):
    st.markdown(f'<div class="main-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subtitle">{subtitle}</div>', unsafe_allow_html=True)


def sidebar_filters(df, key_prefix="main"):
    st.sidebar.markdown("## Filters")

    min_year = int(df["year"].min())
    max_year = int(df["year"].max())

    year_range = st.sidebar.slider(
        "Year Range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year),
        key=f"{key_prefix}_year"
    )

    continents = ["All"] + sorted(df["continent"].dropna().unique().tolist())
    continent = st.sidebar.selectbox(
        "Continent",
        options=continents,
        key=f"{key_prefix}_continent"
    )

    disaster_types = ["All"] + sorted(df["disaster_type"].dropna().unique().tolist())
    disaster_type = st.sidebar.selectbox(
        "Disaster Type",
        options=disaster_types,
        key=f"{key_prefix}_type"
    )

    country_base = df.copy()
    if continent != "All":
        country_base = country_base[country_base["continent"] == continent]
    if disaster_type != "All":
        country_base = country_base[country_base["disaster_type"] == disaster_type]

    countries = ["All"] + sorted(country_base["country"].dropna().unique().tolist())
    country = st.sidebar.selectbox(
        "Country",
        options=countries,
        key=f"{key_prefix}_country"
    )

    return {
        "year_range": year_range,
        "continent": continent,
        "disaster_type": disaster_type,
        "country": country,
    }


def filter_data(df, filters):
    out = df[(df["year"] >= filters["year_range"][0]) & (df["year"] <= filters["year_range"][1])]

    if filters["continent"] != "All":
        out = out[out["continent"] == filters["continent"]]

    if filters["disaster_type"] != "All":
        out = out[out["disaster_type"] == filters["disaster_type"]]

    if filters["country"] != "All":
        out = out[out["country"] == filters["country"]]

    return out


def show_active_filters(filters, record_count=None):
    text = (
        f"<b>Active Filters</b><br>"
        f"Year Range: {filters['year_range'][0]} - {filters['year_range'][1]} | "
        f"Continent: {filters['continent']} | "
        f"Disaster Type: {filters['disaster_type']} | "
        f"Country: {filters['country']}"
    )
    if record_count is not None:
        text += f"<br>Records in current view: <b>{record_count:,}</b>"

    st.markdown(f'<div class="filter-box">{text}</div>', unsafe_allow_html=True)


def format_number(value):
    try:
        value = float(value)
    except Exception:
        return str(value)

    if abs(value) >= 1_000_000_000:
        return f"{value/1_000_000_000:.2f}B"
    if abs(value) >= 1_000_000:
        return f"{value/1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"{value/1_000:.2f}K"
    return f"{value:,.0f}"


def show_kpis(df):
    total_disasters = len(df)
    countries = df["country"].nunique()
    fatalities = df["deaths"].sum()
    damage = df["damage"].sum()
    avg_per_year = round(total_disasters / max(df["year"].nunique(), 1), 2) if not df.empty else 0
    most_common_type = df["disaster_type"].mode().iloc[0] if not df.empty else "N/A"

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Total Disasters", format_number(total_disasters))
    c2.metric("Countries Affected", format_number(countries))
    c3.metric("Fatalities", format_number(fatalities))
    c4.metric("Economic Damage", f"${format_number(damage)}")
    c5.metric("Most Frequent Type", most_common_type)
    c6.metric("Average / Year", avg_per_year)


def get_color_map(df):
    types = df["disaster_type"].dropna().unique().tolist()
    fallback = ["#2563eb", "#7c3aed", "#dc2626", "#059669", "#ea580c", "#0f766e", "#9333ea"]
    color_map = {}
    j = 0
    for t in types:
        if t in DISASTER_COLORS:
            color_map[t] = DISASTER_COLORS[t]
        else:
            color_map[t] = fallback[j % len(fallback)]
            j += 1
    return color_map


def chart_template(fig):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="white",
        margin=dict(l=20, r=20, t=45, b=20),
        legend_title_text="",
        font=dict(family="Arial", size=12),
    )
    return fig


def empty_warning(df):
    if df.empty:
        st.warning("No data available for the selected filters.")
        return True
    return False


def month_order():
    return {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
        7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
    }