import streamlit as st
import plotly.express as px
import pandas as pd
from utils import (
    load_data,
    apply_custom_css,
    render_header,
    sidebar_filters,
    filter_data,
    show_active_filters,
    chart_template,
    month_order,
)

st.set_page_config(page_title="Seasonal Analysis", layout="wide")
apply_custom_css()

df = load_data()
filters = sidebar_filters(df, "season")
filtered = filter_data(df, filters)

render_header(
    "Seasonal Disaster Pattern Analysis",
    "Monthly view of disaster occurrence patterns where month data is available."
)

show_active_filters(filters, len(filtered))

valid = filtered[filtered["month"].between(1, 12)].copy()

if valid.empty:
    st.warning("Usable month values are not available for the selected filters.")
else:
    mapping = month_order()
    valid["month_name"] = valid["month"].map(mapping)
    order = list(mapping.values())

    heat = valid.groupby(["month_name", "disaster_type"]).size().reset_index(name="count")
    heat["month_name"] = pd.Categorical(heat["month_name"], categories=order, ordered=True)
    heat = heat.sort_values("month_name")

    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        fig = px.density_heatmap(
            heat,
            x="month_name",
            y="disaster_type",
            z="count",
            title="Monthly Disaster Frequency Heatmap"
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        monthly = valid.groupby("month_name").size().reset_index(name="count")
        monthly["month_name"] = pd.Categorical(monthly["month_name"], categories=order, ordered=True)
        monthly = monthly.sort_values("month_name")

        fig = px.line(
            monthly,
            x="month_name",
            y="count",
            markers=True,
            title="Overall Monthly Disaster Trend"
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)