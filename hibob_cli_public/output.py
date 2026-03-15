import json as json_mod
import click
from rich.console import Console
from rich.table import Table

console = Console()


def is_json_mode(ctx):
    return ctx.find_root().params.get("json_output", False)


def print_result(ctx, data, table_columns=None):
    if is_json_mode(ctx):
        click.echo(json_mod.dumps(data, indent=2, default=str))
        return
    if table_columns and isinstance(data, list):
        table = Table(show_header=True, header_style="bold cyan")
        for col in table_columns:
            table.add_column(col)
        for row in data:
            table.add_row(*[str(row.get(c, "")) for c in table_columns])
        console.print(table)
    else:
        click.echo(json_mod.dumps(data, indent=2, default=str))


def print_error(msg):
    console.print(f"[bold red]Error:[/bold red] {msg}")


def print_success(msg):
    console.print(f"[bold green]{msg}[/bold green]")


def handle_response(ctx, resp, table_columns=None, data_key=None):
    if resp.status_code >= 400:
        print_error(f"HTTP {resp.status_code}: {resp.text}")
        return None
    if resp.status_code == 204:
        print_success("Success (no content)")
        return None
    content_type = resp.headers.get("content-type", "")
    if "application/json" not in content_type:
        click.echo(resp.text)
        return None
    data = resp.json()
    if data_key and isinstance(data, dict) and data_key in data:
        data = data[data_key]
    print_result(ctx, data, table_columns)
    return data
