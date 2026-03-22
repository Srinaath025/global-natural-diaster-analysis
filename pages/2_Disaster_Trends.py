import streamlit as st
import plotly.express as px
from utils import (
    load_data,
    apply_custom_css,
    render_header,
    sidebar_filters,
    filter_data,
    show_active_filters,
    empty_warning,
    chart_template,
    get_color_map,
)

st.set_page_config(page_title="Disaster Trends", layout="wide")
apply_custom_css()

df = load_data()
filters = sidebar_filters(df, "trend")
filtered = filter_data(df, filters)

render_header(
    "Disaster Trends Over Time",
    "Temporal patterns of natural disasters across years and disaster categories."
)

show_active_filters(filters, len(filtered))

if not empty_warning(filtered):
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    trend_df = filtered.groupby(["year", "disaster_type"]).size().reset_index(name="count")
    fig = px.line(
        trend_df,
        x="year",
        y="count",
        color="disaster_type",
        markers=True,
        title="Year-wise Disaster Trend by Type",
        color_discrete_map=get_color_map(filtered)
    )
    fig = chart_template(fig)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        yearly_total = filtered.groupby("year").size().reset_index(name="count")
        fig = px.bar(
            yearly_total,
            x="year",
            y="count",
            title="Total Disaster Events by Year",
            color="count",
            color_continuous_scale="Viridis"
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        decade_df = filtered.copy()
        decade_df["decade"] = (decade_df["year"] // 10) * 10
        decade = decade_df.groupby("decade").size().reset_index(name="count")
        fig = px.funnel_area(
            decade,
            names="decade",
            values="count",
            title="Disaster Frequency by Decade"
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)