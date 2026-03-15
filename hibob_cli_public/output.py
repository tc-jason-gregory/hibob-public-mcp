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


def _dither_to_braille(img_bytes, width, height, target_cols=40):
    """Floyd-Steinberg dither an image to braille characters.

    Each braille char represents a 2x4 pixel block, so:
    - target_cols braille chars = target_cols*2 pixels wide
    - rows = height scaled proportionally, rounded to multiple of 4
    """
    from PIL import Image
    import io

    img = Image.open(io.BytesIO(img_bytes)).convert("L")
    # Scale: target_cols braille chars = target_cols*2 pixels wide
    pw = target_cols * 2
    ph = int(img.height * pw / img.width)
    ph = ph - (ph % 4)  # round down to multiple of 4
    img = img.resize((pw, ph), Image.LANCZOS)

    pixels = list(img.getdata())
    w, h = img.size

    # Floyd-Steinberg dithering
    buf = [float(p) for p in pixels]
    for y in range(h):
        for x in range(w):
            idx = y * w + x
            old = buf[idx]
            new = 255.0 if old >= 128 else 0.0
            buf[idx] = new
            err = old - new
            if x + 1 < w:           buf[idx + 1]     += err * 7 / 16
            if y + 1 < h and x > 0: buf[idx + w - 1]  += err * 3 / 16
            if y + 1 < h:           buf[idx + w]       += err * 5 / 16
            if y + 1 < h and x + 1 < w: buf[idx + w + 1] += err * 1 / 16

    # Convert to braille — each char is 2 wide x 4 tall dots
    # Braille dot positions: col0=[0,1,2,6] col1=[3,4,5,7]
    DOT_MAP = ((0, 3), (1, 4), (2, 5), (6, 7))
    lines = []
    for by in range(0, h, 4):
        line = ""
        for bx in range(0, w, 2):
            code = 0x2800
            for row in range(4):
                for col in range(2):
                    py, px = by + row, bx + col
                    if py < h and px < w and buf[py * w + px] < 128:
                        code |= 1 << DOT_MAP[row][col]
            line += chr(code)
        lines.append(line)
    return lines


def print_profile(data, avatar_url=""):
    """Print employee profile with pixel-art avatar alongside info."""
    import httpx

    name = data.get("displayName") or data.get("fullName") or "Employee"

    # Build info lines
    info_fields = [
        ("Email", data.get("email") or _flat_value(data.get("/root/email", ""))),
        ("Title", _flat_value(data.get("/work/title", ""))),
        ("Department", _flat_value(data.get("/work/department", ""))),
        ("Site", _flat_value(data.get("/work/site", ""))),
        ("Start Date", _flat_value(data.get("/work/startDate", ""))),
        ("About", _flat_value(data.get("/about/about", ""))),
        ("Hobbies", _flat_value(data.get("/about/hobbies", ""))),
    ]
    info_lines = []
    for label, val in info_fields:
        if val and len(val) < 80:
            info_lines.append((label, val))

    # Try to download and dither avatar
    avatar_lines = []
    if avatar_url:
        try:
            resp = httpx.get(avatar_url, timeout=10, follow_redirects=True)
            if resp.status_code == 200:
                avatar_lines = _dither_to_braille(resp.content, 0, 0, target_cols=30)
        except Exception:
            pass

    # Render side by side
    text = Text()
    text.append(f"\n  {name}\n", style="bold cyan")
    text.append("  " + "─" * 50 + "\n", style="dim")

    if avatar_lines:
        # Pad info to match avatar height
        padded_info = []
        for label, val in info_lines:
            padded_info.append(f"  {label}: {val}")

        max_lines = max(len(avatar_lines), len(padded_info))
        for i in range(max_lines):
            av = avatar_lines[i] if i < len(avatar_lines) else " " * 30
            if i < len(padded_info):
                text.append(f"  {av}  ", style="white")
                lbl, val = info_lines[i]
                text.append(f"{lbl}: ", style="bold")
                text.append(f"{val}\n")
            else:
                text.append(f"  {av}\n", style="white")
    else:
        for label, val in info_lines:
            text.append(f"  {label}: ", style="bold")
            text.append(f"{val}\n")

    text.append("")
    console.print(Panel(text, border_style="cyan", expand=False))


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
