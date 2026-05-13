from __future__ import annotations

import os
import sys
import click
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.rule import Rule
from rich.table import Table
from dotenv import load_dotenv

from .router import select_model, route
from .models import MODELS

load_dotenv()
console = Console()

TIER_COLORS = {"fast": "green", "balanced": "yellow", "powerful": "red"}
COMPLEXITY_COLORS = {"LOW": "green", "MEDIUM": "yellow", "HIGH": "red"}


@click.command()
@click.argument("task", nargs=-1, required=False)
@click.option("--provider", "-p", default=None,
              type=click.Choice(["claude", "openai"], case_sensitive=False),
              help="Force a specific AI provider.")
@click.option("--dry-run", "-d", is_flag=True, default=False,
              help="Show routing decision without running the task.")
@click.option("--system", "-s", default=None,
              help="Optional system prompt to pass to the model.")
@click.option("--list-models", "-m", is_flag=True, default=False,
              help="List all available models and exit.")
def main(task: tuple[str, ...], provider: str | None,
         dry_run: bool, system: str | None, list_models: bool) -> None:
    """Route any task to the best AI model automatically.

    \b
    Examples:
      llmrouter "what is a closure in JavaScript"
      llmrouter "design a distributed cache" --dry-run
      llmrouter "refactor this module" --provider claude
      llmrouter --list-models
    """
    if list_models:
        _print_models()
        return

    task_str = " ".join(task).strip()
    if not task_str:
        click.echo(click.get_current_context().get_help())
        return

    selected_provider = provider or os.getenv("AI_PREFERRED_PROVIDER")
    model, complexity, task_type, reason = select_model(task_str, selected_provider)

    tier_color = TIER_COLORS.get(model.tier, "white")
    comp_color = COMPLEXITY_COLORS.get(complexity, "white")

    console.print()
    console.print(Rule("[dim]llmrouter[/dim]"))
    console.print()

    table = Table(box=None, pad_edge=False, show_header=False)
    table.add_column("key", style="dim", width=16)
    table.add_column("value")
    table.add_row("Model", f"[bold]{model.id}[/bold]")
    table.add_row("Provider", model.provider)
    table.add_row("Tier", f"[{tier_color}]{model.tier}[/{tier_color}]")
    table.add_row("Complexity", f"[{comp_color}]{complexity}[/{comp_color}]")
    table.add_row("Task type", task_type)
    table.add_row("Reason", f"[dim]{reason}[/dim]")
    console.print(Panel(table, title="[bold cyan]Routing Decision[/bold cyan]",
                        border_style="cyan", padding=(1, 2)))
    console.print()

    if dry_run:
        console.print("[dim]Dry run — task not executed.[/dim]\n")
        return

    with console.status(f"[bold green]Running on {model.id}...[/bold green]"):
        try:
            result = route(task_str, selected_provider, system=system)
        except ValueError as e:
            console.print(f"[bold red]Error:[/bold red] {e}")
            sys.exit(1)
        except Exception as e:
            console.print(f"[bold red]Unexpected error:[/bold red] {e}")
            sys.exit(1)

    console.print(
        Panel(
            Markdown(result.response),
            title=f"[bold cyan]Response[/bold cyan]  [dim]{model.id}[/dim]",
            border_style="cyan",
            padding=(1, 2),
        )
    )
    console.print()


def _print_models() -> None:
    table = Table(title="Available Models", border_style="cyan")
    table.add_column("Model ID", style="bold")
    table.add_column("Provider")
    table.add_column("Tier")
    table.add_column("Cost / 1k tokens")
    table.add_column("Best for")
    for m in MODELS:
        color = TIER_COLORS.get(m.tier, "white")
        table.add_row(
            m.id, m.provider,
            f"[{color}]{m.tier}[/{color}]",
            f"${m.cost_per_1k:.4f}",
            ", ".join(m.strengths[:3]),
        )
    console.print()
    console.print(table)
    console.print()


if __name__ == "__main__":
    main()
