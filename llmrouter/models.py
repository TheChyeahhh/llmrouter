from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Model:
    id: str
    provider: str          # claude | openai
    tier: str              # fast | balanced | powerful
    cost_per_1k: float     # USD per 1k output tokens (approx)
    strengths: list[str]


MODELS: list[Model] = [
    # ── Claude ────────────────────────────────────────────────────────────────
    Model(
        id="claude-haiku-4-5-20251001",
        provider="claude",
        tier="fast",
        cost_per_1k=0.001,
        strengths=["summarization", "classification", "simple_qa", "formatting"],
    ),
    Model(
        id="claude-sonnet-4-6",
        provider="claude",
        tier="balanced",
        cost_per_1k=0.015,
        strengths=["code", "analysis", "writing", "reasoning"],
    ),
    Model(
        id="claude-opus-4-7",
        provider="claude",
        tier="powerful",
        cost_per_1k=0.075,
        strengths=["complex_reasoning", "architecture", "research", "math", "code"],
    ),
    # ── OpenAI ────────────────────────────────────────────────────────────────
    Model(
        id="gpt-4o-mini",
        provider="openai",
        tier="fast",
        cost_per_1k=0.001,
        strengths=["summarization", "classification", "simple_qa", "formatting"],
    ),
    Model(
        id="gpt-4o",
        provider="openai",
        tier="balanced",
        cost_per_1k=0.015,
        strengths=["code", "analysis", "writing", "reasoning"],
    ),
]


def get_model(provider: str, tier: str) -> Model:
    for m in MODELS:
        if m.provider == provider and m.tier == tier:
            return m
    # Fallback to balanced
    for m in MODELS:
        if m.provider == provider and m.tier == "balanced":
            return m
    return MODELS[0]
