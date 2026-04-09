from flask import Blueprint, jsonify, request, session

from services.query_service import execute_rule_based_query
from services.storage_service import get_dataset_record


query_bp = Blueprint("query", __name__)


@query_bp.post("/api/query")
def run_query():
    dataset = get_dataset_record(session.get("dataset_id"))
    if not dataset:
        return jsonify({"error": "Upload a dataset first."}), 404

    query_text = (request.form.get("query") or "").strip()
    if not query_text:
        return jsonify({"error": "Enter a question to analyze the uploaded data."}), 400

    try:
        result = execute_rule_based_query(dataset["dataframe"], query_text)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify(result)
