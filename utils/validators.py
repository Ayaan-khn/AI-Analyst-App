from werkzeug.datastructures import ImmutableMultiDict


def validate_upload_request(files: ImmutableMultiDict, allowed_extensions: set[str]) -> str | None:
    if "dataset" not in files:
        return "Please choose a file to upload."

    uploaded_file = files["dataset"]
    if not uploaded_file.filename:
        return "Please choose a file before uploading."

    extension = uploaded_file.filename.rsplit(".", 1)[-1].lower() if "." in uploaded_file.filename else ""
    if extension not in allowed_extensions:
        return "Unsupported file type. Upload CSV, XLSX, or JSON."

    return None
