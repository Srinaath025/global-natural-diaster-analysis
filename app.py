import streamlit as st
import plotly.express as px
from utils import (
    load_data,
    apply_custom_css,
    render_header,
    sidebar_filters,
    filter_data,
    show_active_filters,
    show_kpis,
    chart_template,
    empty_warning,
    get_color_map,
)

st.set_page_config(
    page_title="Global Natural Disaster Pattern Analysis",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_css()

df = load_data()
filters = sidebar_filters(df, "home")
filtered = filter_data(df, filters)

render_header(
    "Global Natural Disaster Pattern Analysis",
    "Interactive multi-page disaster analytics dashboard using EM-DAT records from 1970 to 2021."
)

show_active_filters(filters, len(filtered))
show_kpis(filtered)

st.markdown('<div class="section-title">Executive Overview</div>', unsafe_allow_html=True)

if not empty_warning(filtered):
    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        trend = filtered.groupby("year").size().reset_index(name="count")
        fig = px.area(
            trend,
            x="year",
            y="count",
            title="Disaster Frequency Over Time"
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        type_count = filtered["disaster_type"].value_counts().reset_index()
        type_count.columns = ["disaster_type", "count"]
        fig = px.pie(
            type_count,
            names="disaster_type",
            values="count",
            hole=0.55,
            title="Disaster Type Distribution",
            color="disaster_type",
            color_discrete_map=get_color_map(filtered)
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    col3, col4 = st.columns(2)

    with col3:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        country_df = (
            filtered.groupby("country", as_index=False)
            .agg(disaster_count=("country", "size"), fatalities=("deaths", "sum"))
            .sort_values("disaster_count", ascending=False)
            .head(10)
        )
        fig = px.bar(
            country_df,
            x="disaster_count",
            y="country",
            orientation="h",
            title="Top 10 Affected Countries",
            color="disaster_count",
            color_continuous_scale="Blues"
        )
        fig = chart_template(fig)
        fig.update_layout(yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col4:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        continent_df = (
            filtered.groupby("continent", as_index=False)
            .size()
            .rename(columns={"size": "count"})
            .sort_values("count", ascending=False)
        )
        fig = px.treemap(
            continent_df,
            path=["continent"],
            values="count",
            title="Continent-wise Disaster Share",
            color="count",
            color_continuous_scale="Tealgrn"
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)