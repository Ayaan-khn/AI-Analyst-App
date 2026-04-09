from __future__ import annotations

from pathlib import Path
from typing import Any
from uuid import uuid4


DATASET_STORE: dict[str, dict[str, Any]] = {}


def create_dataset_record(dataframe, file_name: str, file_path: Path, warnings: list[str]) -> str:
    dataset_id = uuid4().hex
    DATASET_STORE[dataset_id] = {
        "id": dataset_id,
        "file_name": file_name,
        "file_path": str(file_path),
        "dataframe": dataframe,
        "warnings": warnings,
    }
    return dataset_id


def get_dataset_record(dataset_id: str | None) -> dict[str, Any] | None:
    if not dataset_id:
        return None
    return DATASET_STORE.get(dataset_id)


def clear_missing_dataset(dataset_id: str | None) -> None:
    dataset = get_dataset_record(dataset_id)
    if dataset and Path(dataset["file_path"]).exists():
        return
    if dataset_id:
        DATASET_STORE.pop(dataset_id, None)
