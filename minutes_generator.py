"""Core logic: input validation, OpenRouter API call, and response parsing."""

import json
import os
import re

import requests

from prompts import build_messages

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-4o-mini"
MIN_WORD_COUNT = 15


class ValidationError(Exception):
    """Raised when the input notes are not meaningful meeting content."""


class LLMError(Exception):
    """Raised when the LLM API call fails or returns an unusable response."""


def validate_notes(notes: str) -> None:
    """Validate that the input looks like meaningful meeting content."""
    if not notes or not notes.strip():
        raise ValidationError("Please paste meeting notes or a transcript before generating minutes.")

    words = re.findall(r"\w+", notes, flags=re.UNICODE)
    if len(words) < MIN_WORD_COUNT:
        raise ValidationError(
            f"The input looks too short to be meaningful meeting content "
            f"(found {len(words)} words, need at least {MIN_WORD_COUNT})."
        )

    unique_words = {w.lower() for w in words}
    if len(unique_words) < 5:
        raise ValidationError(
            "The input does not look like meaningful meeting content "
            "(too repetitive). Please check what you pasted."
        )


def _extract_json(text: str) -> dict:
    """Best-effort extraction of a JSON object from the model's raw response."""
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text.strip(), flags=re.IGNORECASE).strip()
    text = re.sub(r"```$", "", text.strip()).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            raise LLMError(f"The model returned a response that could not be parsed as JSON: {exc}") from exc

    raise LLMError("The model returned a response that could not be parsed as JSON.")


def _normalize_result(data: dict) -> dict:
    """Fill in any missing fields defensively so the UI never crashes."""
    result = {
        "summary": data.get("summary") or "",
        "discussion_points": data.get("discussion_points") or [],
        "decisions": data.get("decisions") or [],
        "action_items": [],
    }
    for item in data.get("action_items") or []:
        if not isinstance(item, dict):
            continue
        result["action_items"].append(
            {
                "task": item.get("task") or "Not Specified",
                "owner": item.get("owner") or "Not Specified",
                "deadline": item.get("deadline") or "Not Specified",
            }
        )
    return result


def generate_minutes(notes: str, language: str = "English", model: str | None = None) -> dict:
    """Call the LLM API (via OpenRouter) and return structured meeting minutes."""
    validate_notes(notes)

    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise LLMError(
            "OPENROUTER_API_KEY is not set. Add it to your .env file before running the app."
        )

    model = model or os.environ.get("OPENROUTER_MODEL", DEFAULT_MODEL)
    messages = build_messages(notes, language)

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://localhost",
        "X-Title": "AI Meeting Minutes Generator",
    }
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
    }

    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=60)
    except requests.exceptions.Timeout as exc:
        raise LLMError("The request to the LLM API timed out. Please try again.") from exc
    except requests.exceptions.ConnectionError as exc:
        raise LLMError("Could not connect to the LLM API. Check your internet connection.") from exc
    except requests.exceptions.RequestException as exc:
        raise LLMError(f"Request to the LLM API failed: {exc}") from exc

    if response.status_code == 401:
        raise LLMError("Authentication failed. Check that OPENROUTER_API_KEY is valid.")
    if response.status_code == 429:
        raise LLMError("Rate limit reached on the LLM API. Please wait a moment and try again.")
    if response.status_code >= 400:
        try:
            detail = response.json().get("error", {}).get("message", response.text)
        except (ValueError, AttributeError):
            detail = response.text
        raise LLMError(f"LLM API returned an error ({response.status_code}): {detail}")

    try:
        body = response.json()
        content = body["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise LLMError(f"Unexpected response format from the LLM API: {exc}") from exc

    data = _extract_json(content)
    return _normalize_result(data)
