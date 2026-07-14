"""
IBM watsonx.ai Client — singleton wrapper
"""

import os
import logging
from typing import Optional
from ibm_watsonx_ai import Credentials, APIClient
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Module-level singleton so we authenticate once per process
# ---------------------------------------------------------------------------
_model: Optional[ModelInference] = None


def _get_model() -> ModelInference:
    global _model
    if _model is not None:
        return _model

    api_key = os.environ.get("IBM_API_KEY", "")
    project_id = os.environ.get("IBM_PROJECT_ID", "")
    url = os.environ.get("IBM_REGIONAL_URL", "https://us-south.ml.cloud.ibm.com")
    model_id = os.environ.get("WATSONX_MODEL_ID", "meta-llama/llama-3-3-70b-instruct")

    if not api_key or not project_id:
        raise EnvironmentError(
            "IBM_API_KEY and IBM_PROJECT_ID must be set in environment / .env"
        )

    credentials = Credentials(url=url, api_key=api_key)
    _model = ModelInference(
        model_id=model_id,
        credentials=credentials,
        project_id=project_id,
        params={
            GenParams.MAX_NEW_TOKENS: 1024,
            GenParams.TEMPERATURE: 0.7,
            GenParams.TOP_P: 0.9,
            GenParams.REPETITION_PENALTY: 1.1,
        },
    )
    logger.info("watsonx.ai model initialised: %s", model_id)
    return _model


def generate_text(prompt: str, max_tokens: int = 1024, temperature: float = 0.7) -> str:
    """
    Call the watsonx.ai model and return the generated text.
    Raises RuntimeError on failure so callers can surface a friendly error.
    """
    try:
        model = _get_model()
        params = {
            GenParams.MAX_NEW_TOKENS: max_tokens,
            GenParams.TEMPERATURE: temperature,
            GenParams.TOP_P: 0.9,
            GenParams.REPETITION_PENALTY: 1.1,
        }
        response = model.generate_text(prompt=prompt, params=params)
        return response.strip() if response else ""
    except Exception as exc:
        logger.exception("watsonx.ai generation failed")
        raise RuntimeError(f"AI generation error: {exc}") from exc
