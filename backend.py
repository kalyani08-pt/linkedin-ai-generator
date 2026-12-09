import os
import logging
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompt_builder import build_prompt
from emoji_policy import enforce_emoji_preference
from refinement import build_refinement_prompt, parse_versions

load_dotenv()
logger = logging.getLogger(__name__)

class GenerationError(Exception):
    """A user-facing generation failure."""

def generate_linkedin_post(topic: str, tone: str, industry: str, **options) -> str:
    text = request_text(build_prompt(topic, tone, industry, **options))
    return enforce_emoji_preference(text, options.get('emojis', 'Minimal'), options.get('category', 'General'))

def request_text(prompt, json_output=False):
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise GenerationError("Set GEMINI_API_KEY in your local .env file.")
    model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    try:
        with genai.Client(api_key=api_key, http_options=types.HttpOptions(
            api_version="v1beta", timeout=30000,
            retry_options=types.HttpRetryOptions(attempts=1)
        )) as client:
            response = client.models.generate_content(
                model=model, contents=prompt,
                config=types.GenerateContentConfig(max_output_tokens=4096 if json_output else 2048,
                    response_mime_type='application/json' if json_output else 'text/plain',
                    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True))
            )
            content = (response.text or "").strip()
        if not content:
            raise GenerationError("Gemini returned no post. Try a different topic.")
        return content
    except GenerationError:
        raise
    except Exception as exc:
        code = getattr(exc, "code", None)
        logger.warning("Generation failed: %s (status %s)", type(exc).__name__, code)
        if code in (400, 401, 403):
            message = "Check your API key and Gemini API access."
        elif code == 404:
            message = "The configured Gemini model is unavailable for your account."
        elif code == 503:
            message = "Gemini is temporarily unavailable. Try again or choose another supported model."
        elif code == 429:
            message = "Gemini quota or rate limit reached. Try again later."
        else:
            message = "Gemini request failed or timed out. Check your connection and try again."
        raise GenerationError(message) from None


def refine_post(text, operation):
    try:
        prompt, count = build_refinement_prompt(text, operation)
        return parse_versions(request_text(prompt, json_output=True), count)
    except ValueError:
        raise GenerationError("Invalid draft or unexpected AI response. Try again.") from None
