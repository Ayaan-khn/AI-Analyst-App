from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from services.storage_service import create_dataset_record
from utils.helpers import normalize_dataframe


def process_uploaded_file(uploaded_file: FileStorage, config: dict) -> str:
    upload_folder = Path(config["UPLOAD_FOLDER"])
    upload_folder.mkdir(parents=True, exist_ok=True)

    safe_name = secure_filename(uploaded_file.filename or "dataset")
    if not safe_name:
        raise ValueError("Please choose a valid file.")

    file_path = upload_folder / safe_name
    uploaded_file.save(file_path)

    dataframe = load_dataframe(file_path)
    if dataframe.empty:
        raise ValueError("The uploaded dataset is empty after cleaning.")

    cleaned_df, warnings = normalize_dataframe(dataframe)
    if cleaned_df.empty:
        raise ValueError("No usable rows were found after cleaning the uploaded dataset.")

    _persist_clean_copy(cleaned_df, file_path)
    return create_dataset_record(cleaned_df, safe_name, file_path, warnings)


def load_dataframe(file_path: Path) -> pd.DataFrame:
    extension = file_path.suffix.lower()

    if extension == ".csv":
        return pd.read_csv(file_path)
    if extension == ".xlsx":
        return pd.read_excel(file_path)
    if extension == ".json":
        return _load_json(file_path)

    raise ValueError("Unsupported file type. Please upload CSV, XLSX, or JSON.")


def _load_json(file_path: Path) -> pd.DataFrame:
    with file_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    if isinstance(payload, list):
        return pd.json_normalize(payload)
    if isinstance(payload, dict):
        if "data" in payload and isinstance(payload["data"], list):
            return pd.json_normalize(payload["data"])
        return pd.json_normalize(payload)

    raise ValueError("JSON structure is not supported. Use a list of records or an object.")


def _persist_clean_copy(dataframe: pd.DataFrame, file_path: Path) -> None:
    clean_path = file_path.with_name(f"{file_path.stem}_clean.csv")
    dataframe.to_csv(clean_path, index=False)
