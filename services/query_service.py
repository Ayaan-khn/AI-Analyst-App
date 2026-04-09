from __future__ import annotations

import re
from typing import Any

import pandas as pd

from utils.helpers import detect_semantic_columns


def execute_rule_based_query(dataframe: pd.DataFrame, query_text: str) -> dict[str, Any]:
    lowered = query_text.lower()
    semantic = detect_semantic_columns(dataframe)
    filtered_df = _apply_date_filter(dataframe, lowered, semantic.get("date"))

    results: list[str] = []
    tables: dict[str, list[dict[str, Any]]] = {}

    sales_column = semantic.get("sales")
    product_column = semantic.get("product")
    group_column = semantic.get("category") or product_column

    if "trend" in lowered:
        if not semantic.get("date") or not sales_column:
            raise ValueError("A trend query needs a date column and a numeric sales-like column.")
        trend_df = filtered_df.groupby(semantic["date"])[sales_column].sum().reset_index().sort_values(semantic["date"])
        tables["trend"] = trend_df.tail(20).fillna("").to_dict(orient="records")
        results.append(f"Built a trend view for {sales_column} over {semantic['date']}.")

    if any(keyword in lowered for keyword in ["top", "most", "best"]):
        if not product_column or not sales_column:
            raise ValueError("A top-product query needs product and sales-like columns.")
        top_n = _extract_top_n(lowered)
        grouped = filtered_df.groupby(product_column)[sales_column].sum().reset_index().sort_values(sales_column, ascending=False)
        tables["top_products"] = grouped.head(top_n).fillna("").to_dict(orient="records")
        if not grouped.empty:
            winner = grouped.iloc[0]
            results.append(f"Top product is {winner[product_column]} with {round(float(winner[sales_column]), 2)} total {sales_column}.")

    if any(keyword in lowered for keyword in ["average", "mean", "avg"]):
        metric_column = sales_column or _pick_first_numeric(filtered_df)
        if not metric_column:
            raise ValueError("An average query needs at least one numeric column.")
        if "by" in lowered and group_column:
            grouped_average = filtered_df.groupby(group_column)[metric_column].mean().reset_index().sort_values(metric_column, ascending=False)
            tables["averages"] = grouped_average.head(20).fillna("").to_dict(orient="records")
            results.append(f"Calculated average {metric_column} by {group_column}.")
        else:
            results.append(f"Average {metric_column} is {round(float(filtered_df[metric_column].mean()), 2)}.")

    if "record" in lowered or "show" in lowered:
        tables["records"] = filtered_df.head(25).fillna("").to_dict(orient="records")
        results.append(f"Showing {min(len(filtered_df), 25)} records from the filtered dataset.")

    if not results:
        raise ValueError(
            "I could not map that question yet. Try phrases like 'sales trend over time', "
            "'top 10 products by revenue', or 'average salary by department'."
        )

    return {
        "summary": " ".join(results),
        "row_count": int(len(filtered_df)),
        "tables": tables,
    }


def _apply_date_filter(dataframe: pd.DataFrame, query_text: str, date_column: str | None) -> pd.DataFrame:
    if not date_column:
        return dataframe

    full_years = re.findall(r"(?:19|20)\d{2}", query_text)
    if len(full_years) < 2:
        return dataframe

    start_year, end_year = int(full_years[0]), int(full_years[1])
    series = pd.to_datetime(dataframe[date_column], errors="coerce")
    mask = series.dt.year.between(start_year, end_year, inclusive="both")
    return dataframe.loc[mask].copy()


def _extract_top_n(query_text: str) -> int:
    match = re.search(r"top\s+(\d+)", query_text)
    return int(match.group(1)) if match else 10


def _pick_first_numeric(dataframe: pd.DataFrame) -> str | None:
    numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
    return numeric_columns[0] if numeric_columns else None
