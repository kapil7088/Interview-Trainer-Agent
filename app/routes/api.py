"""
API utility routes — health check, session info, etc.
"""

import os
from flask import Blueprint, jsonify, session

api_bp = Blueprint("api", __name__)


@api_bp.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "model": os.environ.get("WATSONX_MODEL_ID", "not configured"),
        "region": os.environ.get("IBM_REGIONAL_URL", "not configured"),
        "api_key_set": bool(os.environ.get("IBM_API_KEY")),
        "project_id_set": bool(os.environ.get("IBM_PROJECT_ID")),
    })


@api_bp.route("/session-info")
def session_info():
    return jsonify({
        "has_resume": "resume_data" in session,
        "has_interview": "current_interview" in session,
        "has_scorecard": "scorecard" in session,
        "resume_name": session.get("resume_data", {}).get("filename", None),
        "interview_type": session.get("current_interview", {}).get("type", None),
        "questions_count": len(
            session.get("current_interview", {}).get("questions", [])
        ),
    })
