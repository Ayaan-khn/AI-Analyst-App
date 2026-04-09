from __future__ import annotations

import re
from typing import Any

import pandas as pd


def normalize_dataframe(dataframe: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    cleaned = dataframe.copy()
    warnings: list[str] = []

    original_columns = list(cleaned.columns)
    cleaned.columns = [_clean_column_name(column) for column in cleaned.columns]
    if original_columns != list(cleaned.columns):
        warnings.append("Column names were normalized for easier analysis.")

    before_rows, before_columns = cleaned.shape
    cleaned = cleaned.dropna(axis=0, how="all").dropna(axis=1, how="all")
    if cleaned.shape != (before_rows, before_columns):
        warnings.append("Empty rows or columns were removed.")

    cleaned = cleaned.loc[:, ~cleaned.columns.duplicated()]

    for column in cleaned.columns:
        if cleaned[column].dtype == object:
            cleaned[column] = cleaned[column].astype(str).str.strip()
            cleaned[column] = cleaned[column].replace({"": pd.NA, "nan": pd.NA, "none": pd.NA})
            numeric_series = pd.to_numeric(cleaned[column], errors="coerce")
            if numeric_series.notna().sum() >= max(int(len(cleaned) * 0.6), 1):
                cleaned[column] = numeric_series
                warnings.append(f"Converted {column} to numeric values.")
                continue

            datetime_series = pd.to_datetime(cleaned[column], errors="coerce")
            if datetime_series.notna().sum() >= max(int(len(cleaned) * 0.6), 1):
                cleaned[column] = datetime_series
                warnings.append(f"Converted {column} to datetime values.")

    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    return cleaned, _deduplicate_warnings(warnings)


def detect_semantic_columns(dataframe: pd.DataFrame) -> dict[str, str | None]:
    mapping: dict[str, str | None] = {"date": None, "sales": None, "product": None, "category": None}

    for column in dataframe.columns:
        lowered = column.lower()
        if mapping["date"] is None and ("date" in lowered or "year" in lowered or pd.api.types.is_datetime64_any_dtype(dataframe[column])):
            mapping["date"] = column
        if mapping["sales"] is None and any(token in lowered for token in ["sales", "revenue", "amount", "price", "income"]):
            mapping["sales"] = column
        if mapping["product"] is None and any(token in lowered for token in ["product", "item", "sku", "name"]):
            mapping["product"] = column
        if mapping["category"] is None and any(token in lowered for token in ["category", "department", "segment", "group"]):
            mapping["category"] = column

    if mapping["sales"] is None:
        numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
        mapping["sales"] = numeric_columns[0] if numeric_columns else None

    if mapping["product"] is None:
        text_columns = dataframe.select_dtypes(exclude="number").columns.tolist()
        fallback = [column for column in text_columns if column != mapping["date"]]
        mapping["product"] = fallback[0] if fallback else None

    return mapping


def _clean_column_name(column: Any) -> str:
    text = str(column).strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    return text or "unnamed_column"


def _deduplicate_warnings(warnings: list[str]) -> list[str]:
    seen = set()
    unique = []
    for warning in warnings:
        if warning in seen:
            continue
        seen.add(warning)
        unique.append(warning)
    return unique
