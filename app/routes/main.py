"""
Main routes — home, dashboard, about
"""

from flask import Blueprint, render_template, session

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/dashboard")
def dashboard():
    resume_data = session.get("resume_data", {})
    return render_template("dashboard.html", resume_data=resume_data)


@main_bp.route("/scorecard")
def scorecard():
    scorecard_data = session.get("scorecard", {})
    interview_history = session.get("interview_history", [])
    return render_template(
        "scorecard.html",
        scorecard=scorecard_data,
        history=interview_history,
    )
