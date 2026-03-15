import json
import click
from .auth import save_config, load_config, client
from .output import handle_response, print_error, print_success, is_json_mode, print_result, print_profile
from .commands.people import people
from .commands.timeoff import timeoff
from .commands.tasks import tasks
from .commands.reports import reports
from .commands.metadata import metadata
from .commands.docs import docs


@click.group(invoke_without_command=True)
@click.option("--json", "json_output", is_flag=True, help="Output in JSON format")
@click.pass_context
def cli(ctx, json_output):
    """HiBob Public API CLI.

    Interact with the HiBob public API using service account credentials.
    Run 'hibob auth' first to configure your credentials.
    """
    ctx.ensure_object(dict)
    ctx.params["json_output"] = json_output
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


# --- Auth command ---

@cli.command("auth")
@click.option("--id", "service_id", required=True, help="Service account ID")
@click.option("--token", required=True, help="Service account token")
@click.pass_context
def auth(ctx, service_id, token):
    """Configure API credentials (service account)."""
    config = load_config()
    config["service_account_id"] = service_id
    config["service_account_token"] = token
    save_config(config)
    print_success("Credentials saved to ~/.hibob/config.json")


# --- Raw request command ---

@cli.command("req")
@click.argument("method", type=click.Choice(["GET", "POST", "PUT", "DELETE", "PATCH"], case_sensitive=False))
@click.argument("path")
@click.option("--data", "-d", help="Request body (JSON string)")
@click.option("--param", "-p", multiple=True, help="Query param as key=value (repeatable)")
@click.pass_context
def req(ctx, method, path, data, param):
    """Make a raw API request.

    Example: hibob req GET /people
    """
    params = {}
    for p in param:
        k, _, v = p.partition("=")
        params[k] = v
    body = json.loads(data) if data else None
    with client() as c:
        resp = c.request(method.upper(), path, json=body, params=params or None)
    handle_response(ctx, resp)


# --- Attendance ---

@cli.group("attendance")
@click.pass_context
def attendance(ctx):
    """Attendance - import attendance data."""
    pass


@attendance.command("import")
@click.argument("import_method", type=click.Choice(["aggregate", "immediate"]))
@click.argument("data_json")
@click.pass_context
def import_attendance(ctx, import_method, data_json):
    """Import attendance data. Pass data as JSON string.

    IMPORT_METHOD: aggregate or immediate
    """
    body = json.loads(data_json)
    with client() as c:
        resp = c.post(f"/attendance/import/{import_method}", json=body)
    handle_response(ctx, resp)


# --- Onboarding ---

@cli.group("onboarding")
@click.pass_context
def onboarding(ctx):
    """Onboarding - wizards."""
    pass


@onboarding.command("wizards")
@click.pass_context
def list_wizards(ctx):
    """List all onboarding wizards."""
    with client() as c:
        resp = c.get("/onboarding/wizards")
    handle_response(ctx, resp)


# --- Payroll ---

@cli.group("payroll")
@click.pass_context
def payroll(ctx):
    """Payroll - history."""
    pass


@payroll.command("history")
@click.option("--department", help="Filter by department")
@click.option("--show-inactive", is_flag=True, help="Include inactive employees")
@click.pass_context
def payroll_history(ctx, department, show_inactive):
    """Read payroll history."""
    params = {}
    if department:
        params["department"] = department
    if show_inactive:
        params["showInactive"] = "true"
    with client() as c:
        resp = c.get("/payroll/history", params=params)
    handle_response(ctx, resp, ["id", "firstName", "surname", "email"], "employees")


# --- Profile command ---

@cli.command("profile")
@click.argument("identifier")
@click.pass_context
def profile(ctx, identifier):
    """Show employee profile with pixel art avatar.

    Example: hibob profile ori.danus@hibob.com
    """
    field_path = "root.email" if "@" in identifier else "root.id"
    body = {"filters": [{"fieldPath": field_path, "operator": "equals", "values": [identifier]}]}
    with client() as c:
        resp = c.post("/people/search", json=body)
    if resp.status_code >= 400:
        print_error(f"HTTP {resp.status_code}: {resp.text}")
        return
    data = resp.json()
    employees = data.get("employees", [])
    if not employees:
        print_error(f"No employee found for '{identifier}'")
        return
    emp = employees[0]
    if is_json_mode(ctx):
        click.echo(json.dumps(emp, indent=2, default=str))
        return
    # Get avatar URL
    avatar_url = emp.get("avatarUrl") or ""
    if not avatar_url:
        av = emp.get("/about/avatar") or emp.get("/root/avatarUrl") or {}
        if isinstance(av, dict):
            avatar_url = av.get("value", "")
        elif isinstance(av, str):
            avatar_url = av
    print_profile(emp, avatar_url)


# --- Register command groups ---

cli.add_command(people)
cli.add_command(timeoff)
cli.add_command(tasks)
cli.add_command(reports)
cli.add_command(metadata)
cli.add_command(docs)
