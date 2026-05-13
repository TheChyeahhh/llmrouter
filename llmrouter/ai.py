from __future__ import annotations

import os
from .models import Model


def execute(task: str, model: Model, system: str | None = None) -> str:
    if model.provider == "claude":
        return _claude(task, model.id, system)
    return _openai(task, model.id, system)


def _claude(task: str, model_id: str, system: str | None) -> str:
    import anthropic
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not set.")
    client = anthropic.Anthropic(api_key=api_key)
    kwargs: dict = dict(
        model=model_id,
        max_tokens=2048,
        messages=[{"role": "user", "content": task}],
    )
    if system:
        kwargs["system"] = system
    msg = client.messages.create(**kwargs)
    return msg.content[0].text.strip()


def _openai(task: str, model_id: str, system: str | None) -> str:
    from openai import OpenAI
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set.")
    client = OpenAI(api_key=api_key)
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": task})
    response = client.chat.completions.create(
        model=model_id,
        messages=messages,
        max_tokens=2048,
    )
    return response.choices[0].message.content.strip()
