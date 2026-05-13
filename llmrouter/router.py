from __future__ import annotations

import os
import re
from dataclasses import dataclass

from .models import Model, get_model

# ── Keyword tables ─────────────────────────────────────────────────────────────

COMPLEX_KEYWORDS = {
    "architect", "architecture", "design system", "deep dive", "in depth",
    "analyze", "analysis", "compare and contrast", "evaluate", "research",
    "trade-off", "tradeoff", "strategy", "plan", "comprehensive", "thorough",
    "proof", "derive", "equation", "algorithm", "optimize", "refactor large",
    "security audit", "performance audit", "review entire", "full review",
}

SIMPLE_KEYWORDS = {
    "what is", "what are", "define", "summarize", "briefly", "in one sentence",
    "tldr", "quick", "simple", "easy", "short", "list", "translate",
    "fix typo", "reformat", "convert to",
}

CODE_KEYWORDS = {
    "code", "function", "class", "debug", "implement", "refactor", "bug",
    "error", "test", "unit test", "api", "sql", "regex", "script",
    "dockerfile", "yaml", "json", "typescript", "javascript", "python",
    "rust", "golang", "java",
}

MATH_KEYWORDS = {
    "calculate", "compute", "solve", "equation", "integral", "derivative",
    "probability", "statistics", "math", "formula", "proof",
}


def detect_complexity(task: str) -> str:
    """Return LOW, MEDIUM, or HIGH based on task content and length."""
    lower = task.lower()
    words = len(task.split())

    if any(kw in lower for kw in COMPLEX_KEYWORDS) or words > 120:
        return "HIGH"
    if any(kw in lower for kw in SIMPLE_KEYWORDS) or words < 15:
        return "LOW"
    return "MEDIUM"


def detect_task_type(task: str) -> str:
    """Return CODE, MATH, or GENERAL."""
    lower = task.lower()
    if any(kw in lower for kw in CODE_KEYWORDS):
        return "CODE"
    if any(kw in lower for kw in MATH_KEYWORDS):
        return "MATH"
    return "GENERAL"


def pick_provider() -> str:
    """Use Claude if key is available, fall back to OpenAI."""
    if os.getenv("ANTHROPIC_API_KEY"):
        return "claude"
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    raise ValueError(
        "No API key found. Set ANTHROPIC_API_KEY or OPENAI_API_KEY in your .env file."
    )


def select_model(task: str, provider: str | None = None) -> tuple[Model, str, str, str]:
    """
    Return (model, complexity, task_type, reason).
    """
    complexity = detect_complexity(task)
    task_type = detect_task_type(task)
    resolved_provider = provider or pick_provider()

    tier_map = {
        ("LOW", "GENERAL"): "fast",
        ("LOW", "CODE"): "fast",
        ("LOW", "MATH"): "fast",
        ("MEDIUM", "GENERAL"): "balanced",
        ("MEDIUM", "CODE"): "balanced",
        ("MEDIUM", "MATH"): "balanced",
        ("HIGH", "GENERAL"): "powerful",
        ("HIGH", "CODE"): "powerful",
        ("HIGH", "MATH"): "powerful",
    }

    tier = tier_map.get((complexity, task_type), "balanced")

    # Claude doesn't have a "powerful" open tier for basic OpenAI keys — keep powerful for claude
    model = get_model(resolved_provider, tier)

    reason_parts = []
    if complexity == "HIGH":
        reason_parts.append("complex task")
    elif complexity == "LOW":
        reason_parts.append("simple task")
    else:
        reason_parts.append("moderate complexity")

    if task_type == "CODE":
        reason_parts.append("code-related")
    elif task_type == "MATH":
        reason_parts.append("math/logic")

    cost_estimate = f"~${model.cost_per_1k * 2:.4f}"  # assume ~2k tokens output
    reason_parts.append(f"est. cost {cost_estimate}")

    return model, complexity, task_type, " · ".join(reason_parts)


@dataclass
class RouteResult:
    model: Model
    complexity: str
    task_type: str
    reason: str
    response: str


def route(task: str, provider: str | None = None, system: str | None = None) -> RouteResult:
    """
    Route a task to the best model and return the result.

    Usage:
        from llmrouter import route
        result = route("explain what a closure is in JavaScript")
        print(result.model.id, result.response)
    """
    from .ai import execute

    model, complexity, task_type, reason = select_model(task, provider)
    response = execute(task, model, system=system)
    return RouteResult(
        model=model,
        complexity=complexity,
        task_type=task_type,
        reason=reason,
        response=response,
    )
