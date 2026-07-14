"""
Resume upload and analysis routes
"""

import os
import uuid
import logging
from flask import (
    Blueprint,
    request,
    render_template,
    session,
    jsonify,
    current_app,
)
from app.resume_parser import allowed_file, extract_text_from_pdf, sanitize_filename
from app.watsonx_client import generate_text
from app.prompts import build_resume_analysis_prompt
from app.utils import safe_json_parse

logger = logging.getLogger(__name__)
resume_bp = Blueprint("resume", __name__)


@resume_bp.route("/", methods=["GET"])
def upload_page():
    resume_data = session.get("resume_data", {})
    return render_template("resume.html", resume_data=resume_data)


@resume_bp.route("/upload", methods=["POST"])
def upload_resume():
    if "resume" not in request.files:
        return jsonify({"error": "No file part in request"}), 400

    file = request.files["resume"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are accepted"}), 400

    try:
        safe_name = sanitize_filename(file.filename)
        unique_name = f"{uuid.uuid4().hex}_{safe_name}"
        filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
        file.save(filepath)

        # Extract text
        resume_text = extract_text_from_pdf(filepath)
        if not resume_text.strip():
            return jsonify({"error": "Could not extract text from PDF. Please upload a text-based PDF."}), 400

        # Store raw text in session for question personalisation
        session["resume_text"] = resume_text[:5000]  # cap to 5k chars

        # Analyse with AI
        prompt = build_resume_analysis_prompt(resume_text)
        ai_response = generate_text(prompt, max_tokens=1024, temperature=0.3)
        resume_data = safe_json_parse(ai_response)

        if not resume_data:
            resume_data = {"summary": "Resume uploaded. AI analysis unavailable.", "overall_score": 70}

        resume_data["filename"] = file.filename
        session["resume_data"] = resume_data

        return jsonify({"success": True, "data": resume_data})

    except RuntimeError as exc:
        logger.error("AI error during resume analysis: %s", exc)
        return jsonify({"error": str(exc)}), 503
    except Exception as exc:
        logger.exception("Resume upload failed")
        return jsonify({"error": "Upload failed. Please try again."}), 500


@resume_bp.route("/clear", methods=["POST"])
def clear_resume():
    session.pop("resume_text", None)
    session.pop("resume_data", None)
    return jsonify({"success": True})
