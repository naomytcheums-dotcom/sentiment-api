import json
import re

from app.config import settings
from app.services.llm_client import LLMNotConfiguredError, get_client

SYSTEM_PROMPT = """You are a precise sentiment and tone analyzer.

Respond with ONLY valid JSON, no markdown fences, in this exact shape:
{
  "sentiment": "positive" | "neutral" | "negative",
  "confidence": 0.0 to 1.0,
  "tone": ["short tone tag", "another tone tag"],
  "explanation": "one or two sentences justifying the verdict"
}

Rules:
- sentiment must be exactly one of: positive, neutral, negative.
- confidence reflects how clear-cut the sentiment is, not how important the text is.
- tone tags are short descriptive words like "sarcastic", "urgent", "enthusiastic",
  "frustrated", "formal" — use as many as genuinely apply, or an empty list.
- Base the verdict only on the text provided, never on assumptions about the author."""


class SentimentAnalysisError(RuntimeError):
    pass


def _strip_code_fence(text: str) -> str:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    return match.group(0) if match else text


def analyze_sentiment(text: str) -> dict:
    try:
        client = get_client()
    except LLMNotConfiguredError as exc:
        raise SentimentAnalysisError(str(exc)) from exc

    try:
        response = client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            temperature=0.2,
            max_tokens=1024,
        )
    except Exception as exc:  # noqa: BLE001 — surfaced as a clean API error
        message = str(exc).split("\n")[0][:200]
        raise SentimentAnalysisError(f"Sentiment analysis request failed: {message}") from exc

    content = response.choices[0].message.content or "{}"
    try:
        parsed = json.loads(_strip_code_fence(content))
    except json.JSONDecodeError:
        parsed = {}

    sentiment = parsed.get("sentiment")
    if sentiment not in ("positive", "neutral", "negative"):
        sentiment = "neutral"

    try:
        confidence = float(parsed.get("confidence", 0.5))
    except (TypeError, ValueError):
        confidence = 0.5
    confidence = max(0.0, min(1.0, confidence))

    tone = parsed.get("tone")
    if not isinstance(tone, list):
        tone = []
    tone = [str(t) for t in tone if str(t).strip()]

    explanation = str(parsed.get("explanation", "")).strip()
    if not explanation:
        explanation = "No explanation was returned by the model."

    return {
        "sentiment": sentiment,
        "confidence": confidence,
        "tone": tone,
        "explanation": explanation,
    }
