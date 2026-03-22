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

st.set_page_config(page_title="Disaster Types", layout="wide")
apply_custom_css()

df = load_data()
filters = sidebar_filters(df, "types")
filtered = filter_data(df, filters)

render_header(
    "Disaster Type Analysis",
    "Distribution, subtype composition, and severity patterns of disaster categories."
)

show_active_filters(filters, len(filtered))

if not empty_warning(filtered):
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        type_df = filtered["disaster_type"].value_counts().reset_index()
        type_df.columns = ["disaster_type", "count"]
        fig = px.pie(
            type_df,
            names="disaster_type",
            values="count",
            hole=0.55,
            title="Distribution of Disaster Types",
            color="disaster_type",
            color_discrete_map=get_color_map(filtered)
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        severity = (
            filtered.groupby("disaster_type", as_index=False)
            .agg(
                deaths=("deaths", "sum"),
                affected_population=("affected_population", "sum"),
                damage=("damage", "sum")
            )
            .sort_values("deaths", ascending=False)
        )
        fig = px.scatter(
            severity,
            x="affected_population",
            y="deaths",
            size="damage",
            color="disaster_type",
            hover_name="disaster_type",
            title="Severity vs Affected Population",
            color_discrete_map=get_color_map(filtered)
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="panel">', unsafe_allow_html=True)
    subtype_df = (
        filtered.groupby(["disaster_type", "disaster_subtype"], as_index=False)
        .size()
        .rename(columns={"size": "count"})
        .sort_values("count", ascending=False)
        .head(25)
    )
    fig = px.treemap(
        subtype_df,
        path=["disaster_type", "disaster_subtype"],
        values="count",
        title="Disaster Subtype Breakdown",
        color="disaster_type",
        color_discrete_map=get_color_map(filtered)
    )
    fig = chart_template(fig)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)