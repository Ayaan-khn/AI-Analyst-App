from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for

from services.analysis_service import build_dashboard_payload
from services.storage_service import get_dataset_record
from services.visualization_service import generate_chart


data_bp = Blueprint("data", __name__)


@data_bp.get("/dashboard")
def dashboard():
    dataset = get_dataset_record(session.get("dataset_id"))
    if not dataset:
        return redirect(url_for("upload.home"))

    payload = build_dashboard_payload(dataset)
    chart_request = {
        "chart_type": request.args.get("chart_type") or payload["chart_recommendation"]["chart_type"],
        "x_column": request.args.get("x_column") or payload["chart_recommendation"]["x_column"],
        "y_column": request.args.get("y_column") or payload["chart_recommendation"]["y_column"],
    }
    chart_html = generate_chart(dataset["dataframe"], chart_request)
    return render_template("dashboard.html", payload=payload, chart_html=chart_html, chart_request=chart_request)


@data_bp.post("/api/chart")
def chart_api():
    dataset = get_dataset_record(session.get("dataset_id"))
    if not dataset:
        return jsonify({"error": "Upload a dataset first."}), 404

    chart_html = generate_chart(
        dataset["dataframe"],
        {
            "chart_type": request.form.get("chart_type"),
            "x_column": request.form.get("x_column"),
            "y_column": request.form.get("y_column"),
        },
    )
    return jsonify({"chart_html": chart_html})
