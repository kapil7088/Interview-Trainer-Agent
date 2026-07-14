"""
All prompt-engineering functions for the Interview Trainer Agent.
Each function returns a string prompt ready to be sent to watsonx.ai.
"""

from typing import List, Dict


# ---------------------------------------------------------------------------
# Question Generation
# ---------------------------------------------------------------------------

def build_hr_questions_prompt(
    role: str,
    experience_level: str,
    resume_context: str = "",
    num_questions: int = 5,
) -> str:
    context_block = (
        f"\nCandidate's resume summary:\n{resume_context}\n"
        if resume_context
        else ""
    )
    return f"""You are a senior HR interviewer at a top-tier company.
Generate exactly {num_questions} thoughtful HR/behavioural interview questions for a candidate applying for the role of "{role}" with {experience_level} experience.
{context_block}
Rules:
- One question per line, numbered 1. 2. 3. …
- Focus on: culture fit, leadership, teamwork, conflict resolution, communication, adaptability
- Tailor questions to the role and experience level
- Do NOT include answers or hints
- Keep each question concise (one sentence)

Output ONLY the numbered list of questions."""


def build_technical_questions_prompt(
    role: str,
    tech_stack: str,
    experience_level: str,
    resume_context: str = "",
    num_questions: int = 5,
) -> str:
    context_block = (
        f"\nCandidate's resume summary:\n{resume_context}\n"
        if resume_context
        else ""
    )
    return f"""You are a principal engineer conducting a technical interview.
Generate exactly {num_questions} technical interview questions for a "{role}" candidate using {tech_stack}, with {experience_level} experience.
{context_block}
Rules:
- One question per line, numbered 1. 2. 3. …
- Mix of: data structures, algorithms, system design, coding concepts, debugging, and best practices
- Match difficulty to experience level
- Do NOT include answers or hints
- Keep each question concise

Output ONLY the numbered list of questions."""


def build_personalized_questions_prompt(
    resume_text: str,
    role: str,
    interview_type: str,
    num_questions: int = 5,
) -> str:
    return f"""You are an expert interviewer. Analyse the candidate's resume and generate {num_questions} highly personalised {interview_type} interview questions for a "{role}" position.

RESUME:
{resume_text[:3000]}

Rules:
- Reference specific projects, skills, or experiences from the resume
- One question per line, numbered 1. 2. 3. …
- Be specific — mention technologies, company names, or project names found in the resume
- Do NOT include answers

Output ONLY the numbered list of questions."""


# ---------------------------------------------------------------------------
# Answer Evaluation
# ---------------------------------------------------------------------------

def build_evaluation_prompt(
    question: str,
    answer: str,
    role: str,
    interview_type: str,
) -> str:
    return f"""You are a strict but fair {interview_type} interviewer evaluating a candidate for the role of "{role}".

QUESTION: {question}

CANDIDATE'S ANSWER: {answer}

Evaluate the answer across these dimensions and provide a JSON response:

{{
  "score": <integer 1-10>,
  "rating": "<Poor|Fair|Good|Excellent>",
  "strengths": ["<strength 1>", "<strength 2>"],
  "weaknesses": ["<weakness 1>", "<weakness 2>"],
  "ideal_answer_hints": "<2-3 sentence summary of what an ideal answer would include>",
  "feedback": "<2-3 sentence personalised, actionable feedback for the candidate>",
  "keywords_missing": ["<keyword 1>", "<keyword 2>"]
}}

Return ONLY valid JSON. No markdown, no explanation."""


# ---------------------------------------------------------------------------
# Resume Analysis
# ---------------------------------------------------------------------------

def build_resume_analysis_prompt(resume_text: str) -> str:
    return f"""You are an expert career coach and resume reviewer.
Analyse the following resume and return a JSON object:

RESUME TEXT:
{resume_text[:4000]}

Return this exact JSON structure:
{{
  "candidate_name": "<name or Unknown>",
  "years_of_experience": "<e.g. 3 years>",
  "primary_role": "<most suitable job title>",
  "technical_skills": ["<skill1>", "<skill2>", "<skill3>"],
  "soft_skills": ["<skill1>", "<skill2>"],
  "education": "<highest degree and field>",
  "key_achievements": ["<achievement1>", "<achievement2>"],
  "strengths": ["<strength1>", "<strength2>", "<strength3>"],
  "gaps": ["<gap1>", "<gap2>"],
  "overall_score": <integer 1-100>,
  "summary": "<3-sentence professional summary of the candidate>"
}}

Return ONLY valid JSON."""


# ---------------------------------------------------------------------------
# Scorecard & Report
# ---------------------------------------------------------------------------

def build_scorecard_prompt(
    role: str,
    interview_type: str,
    qa_pairs: List[Dict],
) -> str:
    qa_text = "\n".join(
        f"Q{i+1}: {pair['question']}\nA{i+1}: {pair['answer']}\nScore: {pair.get('score', 'N/A')}/10"
        for i, pair in enumerate(qa_pairs)
    )
    return f"""You are an expert hiring manager. Based on the following interview Q&A for a "{role}" ({interview_type} interview), generate a comprehensive evaluation report as JSON.

INTERVIEW TRANSCRIPT:
{qa_text}

Return this exact JSON:
{{
  "overall_score": <integer 1-100>,
  "hire_recommendation": "<Strong Hire|Hire|Maybe|No Hire>",
  "strengths": ["<strength1>", "<strength2>", "<strength3>"],
  "weaknesses": ["<weakness1>", "<weakness2>", "<weakness3>"],
  "top_competencies": ["<comp1>", "<comp2>"],
  "areas_to_improve": ["<area1>", "<area2>", "<area3>"],
  "learning_recommendations": [
    {{"topic": "<topic>", "resource": "<book/course/platform>", "reason": "<why this helps>"}},
    {{"topic": "<topic>", "resource": "<book/course/platform>", "reason": "<why this helps>"}},
    {{"topic": "<topic>", "resource": "<book/course/platform>", "reason": "<why this helps>"}}
  ],
  "summary": "<3-4 sentence overall assessment>",
  "next_steps": ["<step1>", "<step2>", "<step3>"]
}}

Return ONLY valid JSON."""


def build_feedback_prompt(question: str, answer: str, role: str) -> str:
    return f"""You are a supportive but honest career coach.
A candidate for "{role}" just answered this interview question:

QUESTION: {question}
ANSWER: {answer}

Give real-time coaching feedback in 2-3 sentences. Be specific, encouraging, and actionable.
Focus on: what they did well, what to add, and how to improve delivery.
Return ONLY the feedback text."""
