import click
from ..auth import client
from ..output import handle_response, print_error


@click.group("reports")
@click.pass_context
def reports(ctx):
    """Reports - list and download company reports."""
    pass


@reports.command("list")
@click.pass_context
def list_reports(ctx):
    """List all company reports."""
    with client() as c:
        resp = c.get("/company/reports")
    handle_response(ctx, resp, ["id", "name"], "reports")


@reports.command("download")
@click.argument("report_id", type=int)
@click.option("--format", "fmt", required=True, type=click.Choice(["pdf", "csv", "xlsx"]), help="File format")
@click.option("--output", "-o", "output_file", help="Output file path")
@click.option("--include-info", is_flag=True, help="Include info")
@click.option("--locale", help="Report locale")
@click.pass_context
def download_report(ctx, report_id, fmt, output_file, include_info, locale):
    """Download a report by ID."""
    params = {"format": fmt}
    if include_info:
        params["includeInfo"] = "true"
    if locale:
        params["locale"] = locale
    with client() as c:
        resp = c.get(f"/company/reports/{report_id}/download", params=params)
    if resp.status_code >= 400:
        print_error(f"HTTP {resp.status_code}: {resp.text}")
        return
    if output_file:
        with open(output_file, "wb") as f:
            f.write(resp.content)
        click.echo(f"Report saved to {output_file}")
    else:
        click.echo(resp.text)


@reports.command("download-async")
@click.argument("report_id", type=int)
@click.option("--format", "fmt", required=True, type=click.Choice(["pdf", "csv", "xlsx"]), help="File format")
@click.option("--include-info", is_flag=True, help="Include info")
@click.option("--locale", help="Report locale")
@click.pass_context
def download_async(ctx, report_id, fmt, include_info, locale):
    """Get a report download URL for async polling."""
    params = {"format": fmt}
    if include_info:
        params["includeInfo"] = "true"
    if locale:
        params["locale"] = locale
    with client() as c:
        resp = c.get(f"/company/reports/{report_id}/download-async", params=params)
    if resp.status_code >= 400:
        print_error(f"HTTP {resp.status_code}: {resp.text}")
        return
    location = resp.headers.get("Location", "")
    if location:
        click.echo(f"Download URL: {location}")
    else:
        handle_response(ctx, resp)


@reports.command("download-file")
@click.argument("report_name")
@click.option("--output", "-o", "output_file", help="Output file path")
@click.pass_context
def download_file(ctx, report_name, output_file):
    """Download a report by file name (from async URL)."""
    with client() as c:
        resp = c.get(f"/company/reports/download/{report_name}")
    if resp.status_code == 204:
        click.echo("Report not ready yet. Try again later.")
        return
    if resp.status_code >= 400:
        print_error(f"HTTP {resp.status_code}: {resp.text}")
        return
    if output_file:
        with open(output_file, "wb") as f:
            f.write(resp.content)
        click.echo(f"Report saved to {output_file}")
    else:
        click.echo(resp.text)
