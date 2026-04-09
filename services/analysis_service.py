from __future__ import annotations

from typing import Any

import pandas as pd

from utils.helpers import detect_semantic_columns


def build_dashboard_payload(dataset: dict[str, Any]) -> dict[str, Any]:
    dataframe = dataset["dataframe"]
    summary = summarize_dataframe(dataframe)
    semantic_columns = detect_semantic_columns(dataframe)

    return {
        "file_name": dataset["file_name"],
        "warnings": dataset["warnings"],
        "row_count": int(len(dataframe)),
        "column_count": int(len(dataframe.columns)),
        "columns": list(dataframe.columns),
        "preview_rows": dataframe.head(25).fillna("").to_dict(orient="records"),
        "column_details": build_column_details(dataframe),
        "summary_stats": summary,
        "semantic_columns": semantic_columns,
        "chart_recommendation": recommend_chart(dataframe, semantic_columns),
    }


def build_column_details(dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    details = []
    total_rows = max(len(dataframe), 1)

    for column in dataframe.columns:
        missing = int(dataframe[column].isna().sum())
        details.append(
            {
                "name": column,
                "dtype": str(dataframe[column].dtype),
                "missing": missing,
                "missing_percent": round((missing / total_rows) * 100, 2),
            }
        )

    return details


def summarize_dataframe(dataframe: pd.DataFrame) -> dict[str, Any]:
    numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
    stats: dict[str, Any] = {}

    for column in numeric_columns[:6]:
        series = dataframe[column].dropna()
        if series.empty:
            continue

        mode_value = series.mode().iloc[0] if not series.mode().empty else None
        stats[column] = {
            "mean": round(float(series.mean()), 2),
            "median": round(float(series.median()), 2),
            "mode": round(float(mode_value), 2) if mode_value is not None else None,
            "min": round(float(series.min()), 2),
            "max": round(float(series.max()), 2),
        }

    return stats


def recommend_chart(dataframe: pd.DataFrame, semantic_columns: dict[str, str | None]) -> dict[str, str | None]:
    numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
    categorical_columns = dataframe.select_dtypes(exclude="number").columns.tolist()

    if semantic_columns.get("date") and numeric_columns:
        return {
            "chart_type": "line",
            "x_column": semantic_columns["date"],
            "y_column": semantic_columns.get("sales") or numeric_columns[0],
        }

    if categorical_columns and numeric_columns:
        return {
            "chart_type": "bar",
            "x_column": categorical_columns[0],
            "y_column": numeric_columns[0],
        }

    if len(numeric_columns) >= 1:
        return {"chart_type": "histogram", "x_column": numeric_columns[0], "y_column": None}

    return {"chart_type": "bar", "x_column": None, "y_column": None}
