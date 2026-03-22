import streamlit as st
import pandas as pd
import plotly.express as px
from sklearn.linear_model import LinearRegression
from utils import (
    load_data,
    apply_custom_css,
    render_header,
    sidebar_filters,
    filter_data,
    show_active_filters,
    empty_warning,
    chart_template,
    format_number,
)

st.set_page_config(page_title="Disaster Prediction", layout="wide")
apply_custom_css()

df = load_data()
filters = sidebar_filters(df, "prediction")
filtered = filter_data(df, filters)

render_header(
    "Disaster Trend Prediction",
    "Simple linear regression forecast of yearly disaster counts. Useful for demo, not a crystal ball."
)

show_active_filters(filters, len(filtered))

if not empty_warning(filtered):
    trend = filtered.groupby("year").size().reset_index(name="count")

    if len(trend) < 5:
        st.warning("Not enough yearly data points for a stable prediction under the current filters.")
    else:
        X = trend["year"].values.reshape(-1, 1)
        y = trend["count"].values

        model = LinearRegression()
        model.fit(X, y)

        future_year = st.slider("Forecast Year", 2022, 2050, 2030)
        pred = max(0, float(model.predict([[future_year]])[0]))

        c1, c2, c3 = st.columns(3)
        c1.metric("Training Years", len(trend))
        c2.metric("Forecast Year", future_year)
        c3.metric("Predicted Disaster Count", format_number(pred))

        forecast_years = pd.DataFrame({"year": list(range(int(trend["year"].min()), future_year + 1))})
        forecast_years["count"] = model.predict(forecast_years[["year"]]).clip(min=0)
        forecast_years["series"] = "Predicted"

        actual = trend.copy()
        actual["series"] = "Actual"

        plot_df = pd.concat([actual, forecast_years], ignore_index=True)

        st.markdown('<div class="panel">', unsafe_allow_html=True)
        fig = px.line(
            plot_df,
            x="year",
            y="count",
            color="series",
            markers=True,
            title="Actual vs Predicted Disaster Trend"
        )
        fig = chart_template(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.info("This uses a simple linear regression model on yearly counts. Real-world disaster forecasting needs richer climate, geospatial, seasonal, and socioeconomic features.")