from __future__ import annotations

import json
from typing import Any
from urllib import error, parse, request

from .config import Settings


def _extract_text(payload: dict[str, Any]) -> str:
    candidates = payload.get("candidates") or []
    if not candidates:
        return ""

    parts = candidates[0].get("content", {}).get("parts", [])
    text_parts = [part.get("text", "") for part in parts if part.get("text")]
    return "\n".join(text_parts).strip()


def _generate_text(
    settings: Settings,
    prompt: str,
    *,
    temperature: float = 0.3,
    max_output_tokens: int = 160,
) -> str:
    endpoint = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent?key={parse.quote(settings.gemini_api_key)}"
    )
    body = json.dumps(
        {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_output_tokens,
                "responseMimeType": "text/plain",
            },
        }
    ).encode("utf-8")

    http_request = request.Request(
        endpoint,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with request.urlopen(http_request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return _extract_text(payload)


def summarize_with_gemini(
    settings: Settings,
    agent_name: str,
    symbol: str,
    context: dict[str, Any],
) -> list[str]:
    if not settings.gemini_enabled:
        return []

    prompt = f"""
You are the {agent_name} in a multi-agent stock intelligence system.
Symbol: {symbol.upper()}
Context: {json.dumps(context, ensure_ascii=True)}

Requirements:
- exactly 2 bullets
- each bullet should be one complete sentence
- each bullet should be between 12 and 24 words
- focus on reasoning support, risk, and explainability
- no markdown
- return the bullets as two plain lines only
Do not mention that you are an AI model.
""".strip()

    try:
        text = _generate_text(settings, prompt, temperature=0.3, max_output_tokens=220)
    except error.HTTPError as exc:
        return [f"Gemini request failed with HTTP {exc.code}. Falling back to deterministic reasoning."]
    except error.URLError:
        return ["Gemini request was unreachable. Falling back to deterministic reasoning."]
    if not text:
        return ["Gemini returned no text. Falling back to deterministic reasoning."]

    lines = []
    for raw_line in text.splitlines():
        line = raw_line.strip().lstrip("-").strip()
        if line:
            lines.append(line)
    return lines[:2]


def supervisor_summary_with_gemini(
    settings: Settings,
    symbol: str,
    context: dict[str, Any],
) -> str | None:
    if not settings.gemini_enabled:
        return None

    prompt = f"""
You are the supervisor-agent in a multi-agent stock intelligence platform.
Symbol: {symbol.upper()}
Inputs: {json.dumps(context, ensure_ascii=True)}

Write one concise executive summary paragraph between 35 and 60 words.
Requirements:
- reconcile technical, sentiment, macro, and portfolio signals
- mention risk discipline
- frame the output as decision support, not certainty
- avoid markdown, bullets, and headlines
""".strip()

    try:
        text = _generate_text(settings, prompt, temperature=0.2, max_output_tokens=220)
    except error.HTTPError:
        return None
    except error.URLError:
        return None

    return text.strip() or None
