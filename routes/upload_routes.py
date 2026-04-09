from flask import Blueprint, current_app, redirect, render_template, request, session, url_for

from services.file_service import process_uploaded_file
from services.storage_service import clear_missing_dataset, get_dataset_record
from utils.validators import validate_upload_request


upload_bp = Blueprint("upload", __name__)


@upload_bp.get("/")
def home():
    clear_missing_dataset(session.get("dataset_id"))
    return render_template("index.html")


@upload_bp.post("/upload")
def upload_file():
    validation_error = validate_upload_request(request.files, current_app.config["ALLOWED_EXTENSIONS"])
    if validation_error:
        return render_template("index.html", error=validation_error), 400

    uploaded_file = request.files["dataset"]

    try:
        dataset_id = process_uploaded_file(uploaded_file, current_app.config)
    except ValueError as exc:
        return render_template("index.html", error=str(exc)), 400
    except Exception:
        return render_template(
            "index.html",
            error="The file could not be processed. Please verify the file structure and try again.",
        ), 500

    session["dataset_id"] = dataset_id
    return redirect(url_for("data.dashboard"))


@upload_bp.get("/health")
def healthcheck():
    return {"status": "ok"}


@upload_bp.app_context_processor
def inject_dataset_status():
    dataset = get_dataset_record(session.get("dataset_id"))
    return {"active_dataset": dataset}
