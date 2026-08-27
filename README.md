# AI Meeting Minutes Generator

Group 4 — AI Capstone Project (Generative AI / LLM track).

Turns pasted meeting notes or a transcript into structured, factual meeting minutes
(summary, discussion points, decisions, action items) without inventing information
that isn't in the source text. Missing owners/deadlines are marked **Not Specified**
rather than guessed.

Supported UI/output languages: **English, Arabic, Somali**.

## Setup

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set your OpenRouter API key:

```
OPENROUTER_API_KEY=your-openrouter-api-key-here
OPENROUTER_MODEL=openai/gpt-4o-mini
```

## Run

```bash
streamlit run app.py
```

Then open the URL Streamlit prints (usually http://localhost:8501).

## Usage

1. Pick a language in the sidebar (English / Arabic / Somali).
2. Paste meeting notes or a transcript into the text box.
3. Click "Generate Minutes".
4. Review the summary, discussion points, decisions, and action items.
5. Edit the generated Markdown if needed, then download it.

## Project structure

- `app.py` — Streamlit UI.
- `minutes_generator.py` — input validation, OpenRouter API call, error handling, response parsing.
- `prompts.py` — reusable prompt template (system + user messages), supported languages.
- `sample_transcripts/` — test inputs: short notes, long notes with clear decisions,
  notes missing owner/deadline info, and Arabic/Somali samples.
- `.env` — local secrets (not committed; see `.gitignore`).

## Testing

Sample inputs in `sample_transcripts/` cover the required test cases:

- `english_short_with_gaps.txt` — short notes, missing owner/deadline for one action item.
- `english_long_with_decisions.txt` — longer transcript with multiple explicit decisions and owners/deadlines.
- `arabic_sample.txt` / `somali_sample.txt` — non-English input notes.
- `not_meaningful.txt` — should be rejected by input validation.

When reviewing output, compare it against the source file to confirm no names,
decisions, or action items were invented, and that missing owners/deadlines are
marked "Not Specified".
