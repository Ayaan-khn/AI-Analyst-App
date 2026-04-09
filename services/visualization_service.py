from __future__ import annotations

import pandas as pd
import plotly.express as px
from plotly.io import to_html


def generate_chart(dataframe: pd.DataFrame, chart_request: dict[str, str | None]) -> str:
    chart_type = chart_request.get("chart_type") or "bar"
    x_column = chart_request.get("x_column")
    y_column = chart_request.get("y_column")

    if not x_column or x_column not in dataframe.columns:
        return "<div class='empty-state'>Pick chart columns to visualize your dataset.</div>"

    if chart_type == "line":
        if not y_column or y_column not in dataframe.columns:
            return "<div class='empty-state'>Choose a numeric y-axis column for the line chart.</div>"
        figure = px.line(dataframe, x=x_column, y=y_column, title=f"{y_column} over {x_column}")
    elif chart_type == "pie":
        if not y_column or y_column not in dataframe.columns:
            return "<div class='empty-state'>Choose a values column for the pie chart.</div>"
        grouped = dataframe.groupby(x_column, dropna=False)[y_column].sum().reset_index()
        figure = px.pie(grouped, names=x_column, values=y_column, title=f"{y_column} by {x_column}")
    elif chart_type == "histogram":
        figure = px.histogram(dataframe, x=x_column, title=f"Distribution of {x_column}")
    else:
        if not y_column or y_column not in dataframe.columns:
            return "<div class='empty-state'>Choose a numeric y-axis column for the bar chart.</div>"
        grouped = dataframe.groupby(x_column, dropna=False)[y_column].sum().reset_index()
        figure = px.bar(grouped, x=x_column, y=y_column, title=f"{y_column} by {x_column}")

    figure.update_layout(margin={"l": 20, "r": 20, "t": 50, "b": 20}, template="plotly_white")
    return to_html(figure, full_html=False, include_plotlyjs="cdn")
