"""
JSON utilities — parse LLM output that may be wrapped in markdown fences.
"""

import json
import re
import logging

logger = logging.getLogger(__name__)


def safe_json_parse(text: str) -> dict:
    """
    Try to extract a JSON object from text that may contain
    markdown code fences or surrounding prose.
    Returns an empty dict on failure.
    """
    if not text:
        return {}

    # 1. Try raw parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 2. Strip ```json ... ``` fences
    fence_match = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", text)
    if fence_match:
        try:
            return json.loads(fence_match.group(1))
        except json.JSONDecodeError:
            pass

    # 3. Grab first {...} block
    brace_match = re.search(r"\{[\s\S]+\}", text)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass

    logger.warning("Could not parse JSON from LLM output: %s", text[:200])
    return {}


def parse_numbered_list(text: str) -> list[str]:
    """
    Convert '1. Question text\n2. Another question' into a plain list of strings.
    """
    lines = text.strip().splitlines()
    result = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Strip leading numbering like "1." "1)" "Q1."
        cleaned = re.sub(r"^[\dQq]+[\.\)]\s*", "", line).strip()
        if cleaned:
            result.append(cleaned)
    return result
