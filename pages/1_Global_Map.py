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

st.set_page_config(page_title="Global Map", layout="wide")
apply_custom_css()

df = load_data()
filters = sidebar_filters(df, "map")
filtered = filter_data(df, filters)

render_header(
    "Global Disaster Map",
    "Geographic distribution of disaster events across the world."
)

show_active_filters(filters, len(filtered))

if not empty_warning(filtered):
    st.markdown('<div class="panel">', unsafe_allow_html=True)

    has_coords = filtered["latitude"].notna().any() and filtered["longitude"].notna().any()

    if has_coords:
        map_df = filtered.dropna(subset=["latitude", "longitude"]).copy()
        fig = px.scatter_geo(
            map_df,
            lat="latitude",
            lon="longitude",
            color="disaster_type",
            size=map_df["deaths"].clip(lower=1),
            hover_name="country",
            hover_data={"year": True, "deaths": True, "damage": True},
            projection="natural earth",
            title="Event-level Geographic Distribution",
            color_discrete_map=get_color_map(filtered)
        )
    else:
        map_df = (
            filtered.groupby(["country", "disaster_type"], as_index=False)
            .agg(events=("country", "size"), deaths=("deaths", "sum"))
        )
        fig = px.scatter_geo(
            map_df,
            locations="country",
            locationmode="country names",
            color="disaster_type",
            size="events",
            hover_name="country",
            hover_data={"events": True, "deaths": True},
            title="Country-level Geographic Distribution",
            color_discrete_map=get_color_map(filtered)
        )

    fig = chart_template(fig)
    fig.update_geos(showcoastlines=True, coastlinecolor="gray", showland=True, landcolor="#f8fafc")
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        top_locations = filtered.groupby("country").size().reset_index(name="count").sort_values("count", ascending=False).head(15)
        fig = px.bar(
            top_locations,
            x="count",
            y="country",
            orientation="h",
            title="Highest Frequency Countries",
            color="count",
            color_continuous_scale="Bluered"
        )
        fig = chart_template(fig)
        fig.update_layout(yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        comp = filtered["disaster_type"].value_counts().reset_index()
        comp.columns = ["disaster_type", "count"]
        fig = px.sunburst(
            comp,
            path=["disaster_type"],
            values="count",
            title="Disaster Category Composition",
            color="disaster_type",
            color_discrete_map=get_color_map(filtered)
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)