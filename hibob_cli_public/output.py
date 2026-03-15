import json as json_mod
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

console = Console()


def is_json_mode(ctx):
    return ctx.find_root().params.get("json_output", False)


def _flat_value(v):
    """Extract display value from HiBob's nested {value: ...} format."""
    if isinstance(v, dict) and "value" in v:
        v = v["value"]
    if isinstance(v, list):
        return ", ".join(str(i) for i in v) if v else ""
    if v is None:
        return ""
    return str(v)


def _pretty_key(k):
    """Turn '/work/department' into 'Department'."""
    name = k.rsplit("/", 1)[-1]
    # camelCase to Title Case
    result = []
    for c in name:
        if c.isupper() and result:
            result.append(" ")
        result.append(c)
    return "".join(result).replace("_", " ").title()


def print_record(ctx, data):
    """Pretty-print a single record (e.g. one employee) as a panel."""
    if is_json_mode(ctx):
        click.echo(json_mod.dumps(data, indent=2, default=str))
        return
    title = data.get("displayName") or data.get("fullName") or "Record"
    lines = Text()
    skip = {"displayName", "fullName", "custom"}
    seen_labels = set()
    for k, v in data.items():
        if k in skip:
            continue
        val = _flat_value(v)
        if not val or len(val) > 120:
            continue
        label = _pretty_key(k)
        if label in seen_labels:
            continue
        seen_labels.add(label)
        lines.append(f"  {label}: ", style="bold")
        lines.append(f"{val}\n")
    console.print(Panel(lines, title=f"[bold cyan]{title}[/bold cyan]", border_style="cyan", expand=False))


def print_result(ctx, data, table_columns=None):
    if is_json_mode(ctx):
        click.echo(json_mod.dumps(data, indent=2, default=str))
        return
    if table_columns and isinstance(data, list):
        table = Table(show_header=True, header_style="bold cyan", show_lines=False)
        for col in table_columns:
            table.add_column(_pretty_key(col), no_wrap=(col in ("id", "startDate", "endDate")))
        for row in data:
            table.add_row(*[_flat_value(row.get(c, "")) for c in table_columns])
        console.print(table)
    elif isinstance(data, dict):
        print_record(ctx, data)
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
