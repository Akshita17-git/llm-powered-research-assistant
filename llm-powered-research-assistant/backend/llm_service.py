import json, logging
from google import genai
from google.genai import types, errors
from config import API_KEY, MODEL
from .prompts import SYSTEM

class LLMError(RuntimeError):
    pass

def generate(prompt, as_json=False):
    if not API_KEY:
        raise LLMError("Add GEMINI_API_KEY to your .env file, then restart the app.")
    cfg = types.GenerateContentConfig(
        system_instruction=SYSTEM,
        response_mime_type="application/json" if as_json else "text/plain")
    try:
        with genai.Client(api_key=API_KEY) as client:
            text = client.models.generate_content(model=MODEL, contents=prompt, config=cfg).text
        if not text:
            raise LLMError("Gemini returned an empty response. Try again.")
        return json.loads(text) if as_json else text
    except errors.APIError as e:
        logging.warning("Gemini API error %s", e.code)
        hint = {429: "Rate limit reached; wait a minute.", 404: "Model not found; check GEMINI_MODEL."}
        raise LLMError(hint.get(e.code, f"Gemini request failed ({e.code}). Check your key.")) from e
    except json.JSONDecodeError as e:
        raise LLMError("Gemini returned malformed JSON. Try again.") from e
    except LLMError:
        raise
    except Exception as e:
        raise LLMError("Could not reach Gemini. Check your connection.") from e
