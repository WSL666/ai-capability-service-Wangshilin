from __future__ import annotations

import os
import re
from typing import Any, Callable, Dict

from openai import OpenAI


class CapabilityError(Exception):
    def __init__(self, code: str, message: str, details: Dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}


def _mock_summary(text: str, max_length: int) -> str:
    compact_text = " ".join(text.split())
    if len(compact_text) <= max_length:
        return compact_text
    truncated = compact_text[: max(0, max_length - 3)].rstrip()
    return f"{truncated}..."


def _should_use_real_model() -> bool:
    value = os.getenv("USE_REAL_MODEL", "false").strip().lower()
    return value in {"1", "true", "yes", "on"}


def _build_deepseek_client() -> OpenAI:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    base_url = os.getenv("DEEPSEEK_BASE_URL")

    if not api_key:
        raise CapabilityError(
            code="MODEL_CONFIG_ERROR",
            message="DEEPSEEK_API_KEY is not set",
            details={"env": "DEEPSEEK_API_KEY"},
        )
    if not base_url:
        raise CapabilityError(
            code="MODEL_CONFIG_ERROR",
            message="DEEPSEEK_BASE_URL is not set",
            details={"env": "DEEPSEEK_BASE_URL"},
        )

    return OpenAI(api_key=api_key, base_url=base_url)


def _deepseek_summary(text: str, max_length: int) -> str:
    client = _build_deepseek_client()
    model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    prompt = (
        f"请将下面内容总结为不超过 {max_length} 个字符。\n\n"
        f"原文：\n{text}"
    )

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个精确、简洁的文本总结助手。"},
                {"role": "user", "content": prompt},
            ],
            stream=False,
            temperature=0.2,
        )
    except Exception as exc:
        raise CapabilityError(
            code="MODEL_PROVIDER_ERROR",
            message="DeepSeek request failed",
            details={"reason": str(exc)},
        ) from exc

    result = ""
    if response.choices and response.choices[0].message:
        result = (response.choices[0].message.content or "").strip()

    if not result:
        raise CapabilityError(
            code="MODEL_EMPTY_RESPONSE",
            message="DeepSeek returned empty content",
            details={},
        )

    if len(result) > max_length:
        return _mock_summary(result, max_length)
    return result


def run_text_summary(input_data: Dict[str, Any]) -> Dict[str, Any]:
    text = input_data.get("text")
    max_length = input_data.get("max_length", 120)

    if not isinstance(text, str) or not text.strip():
        raise CapabilityError(
            code="INVALID_INPUT",
            message="input.text must be a non-empty string",
            details={"field": "text"},
        )

    if not isinstance(max_length, int) or max_length <= 0:
        raise CapabilityError(
            code="INVALID_INPUT",
            message="input.max_length must be a positive integer",
            details={"field": "max_length"},
        )

    if _should_use_real_model():
        return {"result": _deepseek_summary(text=text, max_length=max_length), "provider": "deepseek"}

    return {"result": _mock_summary(text=text, max_length=max_length), "provider": "mock"}


def run_word_count(input_data: Dict[str, Any]) -> Dict[str, Any]:
    text = input_data.get("text")
    if not isinstance(text, str):
        raise CapabilityError(
            code="INVALID_INPUT",
            message="input.text must be a string",
            details={"field": "text"},
        )

    # If Chinese exists, count each Chinese character.
    chinese_chars = re.findall(r"[\u4e00-\u9fff]", text)
    if chinese_chars:
        return {"result": {"word_count": len(chinese_chars), "count_mode": "zh_char"}}

    # Otherwise, count English words by whitespace splitting.
    words = [w for w in text.split() if w]
    return {"result": {"word_count": len(words), "count_mode": "en_whitespace"}}


CAPABILITY_REGISTRY: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {
    "text_summary": run_text_summary,
    "word_count": run_word_count,
}
