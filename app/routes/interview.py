"""
Interview session routes — HR and Technical interview flows
"""

import logging
from flask import (
    Blueprint,
    request,
    render_template,
    session,
    jsonify,
)
from app.watsonx_client import generate_text
from app.prompts import (
    build_hr_questions_prompt,
    build_technical_questions_prompt,
    build_personalized_questions_prompt,
    build_evaluation_prompt,
    build_scorecard_prompt,
    build_feedback_prompt,
)
from app.utils import safe_json_parse, parse_numbered_list

logger = logging.getLogger(__name__)
interview_bp = Blueprint("interview", __name__)


# ---------------------------------------------------------------------------
# Page routes
# ---------------------------------------------------------------------------

@interview_bp.route("/hr")
def hr_interview():
    return render_template("interview_hr.html")


@interview_bp.route("/technical")
def technical_interview():
    return render_template("interview_technical.html")


# ---------------------------------------------------------------------------
# Question generation
# ---------------------------------------------------------------------------

@interview_bp.route("/generate-questions", methods=["POST"])
def generate_questions():
    data = request.get_json(silent=True) or {}
    interview_type = data.get("type", "hr")
    role = data.get("role", "Software Engineer").strip() or "Software Engineer"
    experience = data.get("experience", "Mid-level").strip() or "Mid-level"
    tech_stack = data.get("tech_stack", "Python, JavaScript").strip() or "Python, JavaScript"
    num_questions = min(int(data.get("num_questions", 5)), 10)
    use_resume = data.get("use_resume", False)

    resume_context = session.get("resume_text", "") if use_resume else ""

    try:
        if use_resume and resume_context:
            prompt = build_personalized_questions_prompt(
                resume_text=resume_context,
                role=role,
                interview_type="HR" if interview_type == "hr" else "Technical",
                num_questions=num_questions,
            )
        elif interview_type == "technical":
            prompt = build_technical_questions_prompt(
                role=role,
                tech_stack=tech_stack,
                experience_level=experience,
                resume_context=resume_context,
                num_questions=num_questions,
            )
        else:
            prompt = build_hr_questions_prompt(
                role=role,
                experience_level=experience,
                resume_context=resume_context,
                num_questions=num_questions,
            )

        raw = generate_text(prompt, max_tokens=512, temperature=0.75)
        questions = parse_numbered_list(raw)

        if not questions:
            return jsonify({"error": "Could not generate questions. Please try again."}), 500

        # Store in session
        session["current_interview"] = {
            "type": interview_type,
            "role": role,
            "experience": experience,
            "tech_stack": tech_stack,
            "questions": questions,
            "answers": [],
            "evaluations": [],
        }

        return jsonify({"questions": questions, "count": len(questions)})

    except RuntimeError as exc:
        logger.error("Question generation failed: %s", exc)
        return jsonify({"error": str(exc)}), 503


# ---------------------------------------------------------------------------
# Answer evaluation
# ---------------------------------------------------------------------------

@interview_bp.route("/evaluate-answer", methods=["POST"])
def evaluate_answer():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()
    answer = data.get("answer", "").strip()
    role = data.get("role", "Software Engineer").strip()
    interview_type = data.get("interview_type", "HR")

    if not question or not answer:
        return jsonify({"error": "Question and answer are required"}), 400

    if len(answer) < 10:
        return jsonify({"error": "Please provide a more detailed answer"}), 400

    try:
        prompt = build_evaluation_prompt(question, answer, role, interview_type)
        raw = generate_text(prompt, max_tokens=512, temperature=0.3)
        evaluation = safe_json_parse(raw)

        if not evaluation:
            evaluation = {
                "score": 5,
                "rating": "Fair",
                "strengths": ["Answer provided"],
                "weaknesses": ["Could not fully analyse"],
                "feedback": "Please try re-evaluating or refine your answer.",
                "ideal_answer_hints": "Provide a structured, detailed answer.",
                "keywords_missing": [],
            }

        # Persist in session
        interview = session.get("current_interview", {})
        if interview:
            interview.setdefault("answers", []).append(answer)
            interview.setdefault("evaluations", []).append({
                "question": question,
                "answer": answer,
                **evaluation,
            })
            session["current_interview"] = interview

        return jsonify(evaluation)

    except RuntimeError as exc:
        logger.error("Evaluation failed: %s", exc)
        return jsonify({"error": str(exc)}), 503


# ---------------------------------------------------------------------------
# Real-time feedback (quick, lightweight)
# ---------------------------------------------------------------------------

@interview_bp.route("/realtime-feedback", methods=["POST"])
def realtime_feedback():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()
    answer = data.get("answer", "").strip()
    role = data.get("role", "Software Engineer").strip()

    if not question or not answer or len(answer) < 20:
        return jsonify({"feedback": "Keep going — write more to get feedback."})

    try:
        prompt = build_feedback_prompt(question, answer, role)
        feedback = generate_text(prompt, max_tokens=150, temperature=0.6)
        return jsonify({"feedback": feedback})
    except RuntimeError as exc:
        return jsonify({"feedback": "Feedback unavailable right now."}), 503


# ---------------------------------------------------------------------------
# Final scorecard generation
# ---------------------------------------------------------------------------

@interview_bp.route("/generate-scorecard", methods=["POST"])
def generate_scorecard():
    data = request.get_json(silent=True) or {}
    interview = session.get("current_interview", {})
    qa_pairs = data.get("qa_pairs") or interview.get("evaluations", [])
    role = data.get("role") or interview.get("role", "Software Engineer")
    interview_type = data.get("interview_type") or interview.get("type", "hr").upper()

    if not qa_pairs:
        return jsonify({"error": "No interview data found. Please complete an interview first."}), 400

    try:
        prompt = build_scorecard_prompt(role, interview_type, qa_pairs)
        raw = generate_text(prompt, max_tokens=1024, temperature=0.3)
        scorecard = safe_json_parse(raw)

        if not scorecard:
            avg_score = sum(q.get("score", 5) for q in qa_pairs) / len(qa_pairs)
            scorecard = {
                "overall_score": int(avg_score * 10),
                "hire_recommendation": "Maybe",
                "strengths": ["Completed the interview"],
                "weaknesses": ["Analysis unavailable"],
                "learning_recommendations": [],
                "summary": "Please retry scorecard generation.",
                "next_steps": ["Review your answers", "Practice more"],
            }

        # Persist scorecard and history
        session["scorecard"] = scorecard
        session["interview_history"] = qa_pairs

        return jsonify(scorecard)

    except RuntimeError as exc:
        logger.error("Scorecard generation failed: %s", exc)
        return jsonify({"error": str(exc)}), 503


@interview_bp.route("/clear-session", methods=["POST"])
def clear_session():
    session.pop("current_interview", None)
    return jsonify({"success": True})
