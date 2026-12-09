import os
import logging
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
logger = logging.getLogger(__name__)

class GenerationError(Exception):
    """A user-facing generation failure."""

def generate_linkedin_post(topic: str, tone: str, industry: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise GenerationError("Set GEMINI_API_KEY in your local .env file.")
    model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    prompt = f"""Write an authentic professional LinkedIn post.
Topic: {topic}
Tone: {tone}
Industry: {industry}
Use a strong hook, short paragraphs and 3-5 relevant hashtags.
Do not invent achievements, employers, metrics or personal experiences.
Return only the post."""
    try:
        with genai.Client(api_key=api_key, http_options=types.HttpOptions(
            api_version="v1beta", timeout=30000,
            retry_options=types.HttpRetryOptions(attempts=1)
        )) as client:
            response = client.models.generate_content(
                model=model, contents=prompt,
                config=types.GenerateContentConfig(max_output_tokens=2048)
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
        elif code == 429:
            message = "Gemini quota or rate limit reached. Try again later."
        else:
            message = "Gemini request failed or timed out. Check your connection and try again."
        raise GenerationError(message) from None
