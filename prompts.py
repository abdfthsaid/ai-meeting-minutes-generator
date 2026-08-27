"""Reusable prompt template for the meeting minutes generator."""

SUPPORTED_LANGUAGES = {
    "English": "English",
    "Arabic": "Arabic (Modern Standard Arabic, right-to-left script)",
    "Somali": "Somali",
}

SYSTEM_PROMPT = """You are a precise meeting-minutes assistant.

Rules you must follow strictly:
1. Use ONLY information present in the meeting notes/transcript given by the user. Never invent facts, names, decisions, owners, or deadlines that are not stated or clearly supported by the input.
2. If an action item has no stated or clearly implied owner, set "owner" to exactly "Not Specified".
3. If an action item has no stated or clearly implied deadline, set "deadline" to exactly "Not Specified".
4. Write all textual content (summary, discussion points, decisions, action item descriptions) in {language}, regardless of the language of the input notes. Keep the literal strings "Not Specified" for owner/deadline in English even when the rest of the text is in another language, since it is treated as a status flag.
5. Output MUST be a single valid JSON object and nothing else - no markdown fences, no commentary before or after it.

JSON schema to produce:
{{
  "summary": "string - concise executive/meeting summary, 2-5 sentences",
  "discussion_points": ["string", "..."],
  "decisions": ["string", "..."],
  "action_items": [
    {{"task": "string", "owner": "string or 'Not Specified'", "deadline": "string or 'Not Specified'"}}
  ]
}}

If the notes contain no discussion points, decisions, or action items, return an empty list for that field rather than inventing content.
"""

USER_PROMPT_TEMPLATE = """Meeting notes / transcript to process:
\"\"\"
{notes}
\"\"\"

Produce the structured JSON output described in the system instructions, written in {language}.
"""


def build_messages(notes: str, language: str) -> list[dict]:
    lang_label = SUPPORTED_LANGUAGES.get(language, "English")
    return [
        {"role": "system", "content": SYSTEM_PROMPT.format(language=lang_label)},
        {"role": "user", "content": USER_PROMPT_TEMPLATE.format(notes=notes, language=lang_label)},
    ]
