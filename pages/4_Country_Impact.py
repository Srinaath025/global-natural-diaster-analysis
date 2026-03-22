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
)

st.set_page_config(page_title="Country Impact", layout="wide")
apply_custom_css()

df = load_data()
filters = sidebar_filters(df, "country")
filtered = filter_data(df, filters)

render_header(
    "Country Impact Analysis",
    "Compare countries based on disaster frequency, fatalities, affected population, and economic damage."
)

show_active_filters(filters, len(filtered))

if not empty_warning(filtered):
    impact = (
        filtered.groupby(["country", "continent"], as_index=False)
        .agg(
            disaster_count=("country", "size"),
            fatalities=("deaths", "sum"),
            affected_population=("affected_population", "sum"),
            damage=("damage", "sum")
        )
    )

    metric = st.selectbox(
        "Rank Countries By",
        ["disaster_count", "fatalities", "affected_population", "damage"]
    )

    top = impact.sort_values(metric, ascending=False).head(15)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        fig = px.bar(
            top,
            x=metric,
            y="country",
            orientation="h",
            color="continent",
            title=f"Top Countries by {metric.replace('_', ' ').title()}"
        )
        fig = chart_template(fig)
        fig.update_layout(yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        fig = px.scatter(
            impact,
            x="disaster_count",
            y="fatalities",
            size="damage",
            color="continent",
            hover_name="country",
            title="Frequency vs Fatalities"
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.dataframe(top, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)