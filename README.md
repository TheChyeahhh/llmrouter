# llmrouter

> Route any task to the best AI model automatically. No config. No LangChain. Just works.

LLM routing done right — detect complexity, pick the model, run it. Use it as a CLI or import it directly into your Python code.

---

## How it works

1. You give it a task
2. It detects **complexity** (LOW / MEDIUM / HIGH) and **type** (CODE / MATH / GENERAL)
3. It picks the right model tier (fast → balanced → powerful)
4. It runs the task and returns the response

Simple tasks go to cheap fast models. Complex tasks go to powerful models. You save money without thinking about it.

---

## Routing table

| Complexity | Task Type | Claude | OpenAI |
| --- | --- | --- | --- |
| LOW | Any | Haiku (fast) | GPT-4o-mini |
| MEDIUM | Code / General | Sonnet (balanced) | GPT-4o |
| HIGH | Code / General | Opus (powerful) | GPT-4o |

---

## Demo

```bash
$ llmrouter "what is a closure in JavaScript"
```

```text
──────────────────────────────── llmrouter ──────────────────────────────────

╭──────────────────────── Routing Decision ────────────────────────────────────╮
│  Model       claude-haiku-4-5                                                │
│  Provider    claude                                                           │
│  Tier        fast                                                             │
│  Complexity  LOW                                                              │
│  Task type   CODE                                                             │
│  Reason      simple task · code-related · est. cost $0.0020                  │
╰──────────────────────────────────────────────────────────────────────────────╯

╭──────────── Response  claude-haiku-4-5 ─────────────────────────────────────╮
│  A closure is a function that retains access to variables from its           │
│  outer scope even after that scope has finished executing...                 │
╰──────────────────────────────────────────────────────────────────────────────╯
```

---

## As a Python library

```python
from llmrouter import route

result = route("explain the CAP theorem in distributed systems")

print(result.model.id)       # claude-opus-4-7
print(result.complexity)     # HIGH
print(result.task_type)      # GENERAL
print(result.reason)         # complex task · est. cost $0.0150
print(result.response)       # full AI response
```

---

## Installation

**Mac / Linux:**

```bash
git clone https://github.com/TheChyeahhh/llmrouter.git
cd llmrouter
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

**Windows:**

```bash
git clone https://github.com/TheChyeahhh/llmrouter.git
cd llmrouter
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

---

## Setup

```bash
cp .env.example .env
```

```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
OPENAI_API_KEY=sk-your-key-here
AI_PREFERRED_PROVIDER=claude
```

---

## Usage

```bash
# Auto-route and run
llmrouter "your task here"

# See routing decision without running
llmrouter "design a microservices architecture" --dry-run

# Force a specific provider
llmrouter "write a binary search function" --provider claude

# Add a system prompt
llmrouter "review this code" --system "You are a senior Go engineer"

# List all models
llmrouter models
```

---

## Requirements

- Python 3.9+
- A [Claude API key](https://console.anthropic.com) and/or [OpenAI API key](https://platform.openai.com)

---

## Future Ideas

- Custom routing rules via `.llmrouter.yaml`
- Token counting before routing for more accurate cost estimates
- Response streaming
- Benchmark mode — run same task on all models and compare

---

## License

MIT
