import json
import click
from ..auth import client
from ..output import handle_response, print_error, print_success, is_json_mode, print_result, print_record


@click.group("people")
@click.pass_context
def people(ctx):
    """People management - employees, profiles, avatars, history."""
    pass


@people.command("list")
@click.option("--show-inactive", is_flag=True, help="Include inactive employees")
@click.option("--human-readable", is_flag=True, help="Human readable values")
@click.option("--fields", "-f", multiple=True, help="Field paths to return (repeatable)")
@click.pass_context
def list_people(ctx, show_inactive, human_readable, fields):
    """List all company employees (via POST /people/search)."""
    body = {}
    if show_inactive:
        body["showInactive"] = True
    if human_readable:
        body["humanReadable"] = "true"
    if fields:
        body["fields"] = list(fields)
    with client() as c:
        resp = c.post("/people/search", json=body)
    handle_response(ctx, resp, ["displayName", "email", "/work/department", "/work/title", "/work/site"], "employees")


@people.command("get")
@click.argument("identifier")
@click.option("--human-readable", is_flag=True, help="Human readable values")
@click.option("--fields", "-f", multiple=True, help="Field paths to return (repeatable)")
@click.pass_context
def get_person(ctx, identifier, human_readable, fields):
    """Get employee by ID or email (via POST /people/search with filter)."""
    field_path = "root.email" if "@" in identifier else "root.id"
    body = {"filters": [{"fieldPath": field_path, "operator": "equals", "values": [identifier]}]}
    if human_readable:
        body["humanReadable"] = "true"
    if fields:
        body["fields"] = list(fields)
    with client() as c:
        resp = c.post("/people/search", json=body)
    if resp.status_code >= 400:
        print_error(f"HTTP {resp.status_code}: {resp.text}")
        return
    data = resp.json()
    employees = data.get("employees", [])
    if employees:
        print_record(ctx, employees[0])
    else:
        print_error(f"No employee found for '{identifier}'")


@people.command("create")
@click.option("--first-name", required=True, help="First name")
@click.option("--surname", required=True, help="Last name")
@click.option("--email", required=True, help="Email address")
@click.option("--site", help="Work site")
@click.option("--start-date", help="Start date (YYYY-MM-DD)")
@click.pass_context
def create_person(ctx, first_name, surname, email, site, start_date):
    """Create a new employee."""
    body = {"firstName": first_name, "surname": surname, "email": email}
    if site or start_date:
        body["work"] = {}
        if site:
            body["work"]["site"] = site
        if start_date:
            body["work"]["startDate"] = start_date
    with client() as c:
        resp = c.post("/people", json=body)
    handle_response(ctx, resp)


@people.command("update")
@click.argument("identifier")
@click.argument("fields_json")
@click.pass_context
def update_person(ctx, identifier, fields_json):
    """Update an employee. Pass fields as JSON string."""
    body = json.loads(fields_json)
    with client() as c:
        resp = c.put(f"/people/{identifier}", json=body)
    handle_response(ctx, resp)


@people.command("update-email")
@click.argument("employee_id")
@click.option("--email", required=True, help="New email address")
@click.pass_context
def update_email(ctx, employee_id, email):
    """Update an employee's email address."""
    with client() as c:
        resp = c.put(f"/people/{employee_id}/email", json={"email": email})
    handle_response(ctx, resp)


@people.command("profiles")
@click.option("--sort-by", help="Field to sort by")
@click.pass_context
def list_profiles(ctx, sort_by):
    """List public profiles of all active employees."""
    params = {}
    if sort_by:
        params["sortBy"] = sort_by
    with client() as c:
        resp = c.get("/profiles", params=params)
    handle_response(ctx, resp, ["id", "firstName", "surname", "email"], "employees")


@people.command("invite")
@click.argument("employee_id")
@click.option("--wizard-id", required=True, help="Welcome wizard ID")
@click.pass_context
def invite(ctx, employee_id, wizard_id):
    """Invite an employee with a welcome wizard."""
    with client() as c:
        resp = c.post(f"/employees/{employee_id}/invitations", json={"welcomeWizardId": wizard_id})
    handle_response(ctx, resp)


@people.command("set-start-date")
@click.argument("employee_id")
@click.option("--date", required=True, help="Start date (YYYY-MM-DD)")
@click.option("--reason", help="Reason for change")
@click.pass_context
def set_start_date(ctx, employee_id, date, reason):
    """Set or update an employee's start date."""
    body = {"startDate": date}
    if reason:
        body["reason"] = reason
    with client() as c:
        resp = c.post(f"/employees/{employee_id}/start-date", json=body)
    handle_response(ctx, resp)


@people.command("uninvite")
@click.argument("identifier")
@click.pass_context
def uninvite(ctx, identifier):
    """Revoke access to Bob for an employee."""
    with client() as c:
        resp = c.post(f"/employees/{identifier}/uninvite")
    handle_response(ctx, resp)


@people.command("terminate")
@click.argument("identifier")
@click.option("--date", required=True, help="Termination date (YYYY-MM-DD)")
@click.option("--reason", help="Termination reason")
@click.option("--reason-type", help="Reason type")
@click.option("--notice-period", help="Notice period")
@click.option("--last-day-of-work", help="Last day of work (YYYY-MM-DD)")
@click.pass_context
def terminate(ctx, identifier, date, reason, reason_type, notice_period, last_day_of_work):
    """Terminate a company employee."""
    body = {"terminationDate": date}
    if reason:
        body["terminationReason"] = reason
    if reason_type:
        body["reasonType"] = reason_type
    if notice_period:
        body["noticePeriod"] = notice_period
    if last_day_of_work:
        body["lastDayOfWork"] = last_day_of_work
    with client() as c:
        resp = c.post(f"/employees/{identifier}/terminate", json=body)
    handle_response(ctx, resp)


# --- Avatars ---

@people.command("avatar")
@click.argument("employee_id")
@click.pass_context
def get_avatar(ctx, employee_id):
    """Get avatar URL for an employee."""
    with client() as c:
        resp = c.get(f"/avatars/{employee_id}")
    if resp.status_code >= 400:
        print_error(f"HTTP {resp.status_code}: {resp.text}")
    else:
        click.echo(resp.text)


@people.command("avatar-by-email")
@click.option("--email", required=True, help="Employee email")
@click.pass_context
def get_avatar_by_email(ctx, email):
    """Get avatar URL by email."""
    with client() as c:
        resp = c.get("/avatars", params={"email": email})
    if resp.status_code >= 400:
        print_error(f"HTTP {resp.status_code}: {resp.text}")
    else:
        click.echo(resp.text)


@people.command("upload-avatar")
@click.argument("employee_id")
@click.option("--url", required=True, help="Image URL")
@click.pass_context
def upload_avatar(ctx, employee_id, url):
    """Upload an employee avatar by image URL."""
    with client() as c:
        resp = c.put(f"/avatars/{employee_id}", json={"url": url})
    handle_response(ctx, resp)


@people.command("my-avatar")
@click.pass_context
def my_avatar(ctx):
    """Get avatar for logged-in user."""
    with client() as c:
        resp = c.get("/my/avatar")
    if resp.status_code >= 400:
        print_error(f"HTTP {resp.status_code}: {resp.text}")
    else:
        click.echo(resp.text)


# --- Work History ---

@people.command("work-history")
@click.argument("employee_id")
@click.pass_context
def work_history(ctx, employee_id):
    """List employee's work history."""
    with client() as c:
        resp = c.get(f"/people/{employee_id}/work")
    handle_response(ctx, resp, ["id", "effectiveDate", "title", "department", "site", "reportsTo"], "values")


@people.command("create-work-entry")
@click.argument("employee_id")
@click.argument("entry_json")
@click.pass_context
def create_work_entry(ctx, employee_id, entry_json):
    """Create a work history entry. Pass entry as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.post(f"/people/{employee_id}/work", json=body)
    handle_response(ctx, resp)


@people.command("update-work-entry")
@click.argument("employee_id")
@click.argument("entry_id", type=int)
@click.argument("entry_json")
@click.pass_context
def update_work_entry(ctx, employee_id, entry_id, entry_json):
    """Update a work history entry. Pass fields as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.put(f"/people/{employee_id}/work/{entry_id}", json=body)
    handle_response(ctx, resp)


@people.command("delete-work-entry")
@click.argument("employee_id")
@click.argument("entry_id", type=int)
@click.pass_context
def delete_work_entry(ctx, employee_id, entry_id):
    """Delete a work history entry."""
    with client() as c:
        resp = c.delete(f"/people/{employee_id}/work/{entry_id}")
    handle_response(ctx, resp)


# --- Employment History ---

@people.command("employment-history")
@click.argument("employee_id")
@click.pass_context
def employment_history(ctx, employee_id):
    """List employee's employment history."""
    with client() as c:
        resp = c.get(f"/people/{employee_id}/employment")
    handle_response(ctx, resp, ["id", "effectiveDate", "contract", "type", "salaryPayType"], "values")


@people.command("create-employment-entry")
@click.argument("employee_id")
@click.argument("entry_json")
@click.pass_context
def create_employment_entry(ctx, employee_id, entry_json):
    """Create an employment history entry. Pass entry as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.post(f"/people/{employee_id}/employment", json=body)
    handle_response(ctx, resp)


@people.command("update-employment-entry")
@click.argument("employee_id")
@click.argument("entry_id", type=int)
@click.argument("entry_json")
@click.pass_context
def update_employment_entry(ctx, employee_id, entry_id, entry_json):
    """Update an employment history entry. Pass fields as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.put(f"/people/{employee_id}/employment/{entry_id}", json=body)
    handle_response(ctx, resp)


@people.command("delete-employment-entry")
@click.argument("employee_id")
@click.argument("entry_id", type=int)
@click.pass_context
def delete_employment_entry(ctx, employee_id, entry_id):
    """Delete an employment history entry."""
    with client() as c:
        resp = c.delete(f"/people/{employee_id}/employment/{entry_id}")
    handle_response(ctx, resp)


# --- Lifecycle History ---

@people.command("lifecycle-history")
@click.argument("employee_id")
@click.pass_context
def lifecycle_history(ctx, employee_id):
    """List employee's lifecycle status history."""
    with client() as c:
        resp = c.get(f"/people/{employee_id}/lifecycle")
    handle_response(ctx, resp, ["id", "effectiveDate", "status", "category"], "values")


# --- Salary ---

@people.command("salaries")
@click.argument("employee_id")
@click.pass_context
def list_salaries(ctx, employee_id):
    """List employee's salary history."""
    with client() as c:
        resp = c.get(f"/people/{employee_id}/salaries")
    handle_response(ctx, resp, ["id", "effectiveDate", "payPeriod", "payFrequency"], "values")


@people.command("create-salary")
@click.argument("employee_id")
@click.argument("entry_json")
@click.pass_context
def create_salary(ctx, employee_id, entry_json):
    """Create a salary entry. Pass entry as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.post(f"/people/{employee_id}/salaries", json=body)
    handle_response(ctx, resp)


@people.command("delete-salary")
@click.argument("employee_id")
@click.argument("entry_id", type=int)
@click.pass_context
def delete_salary(ctx, employee_id, entry_id):
    """Delete a salary entry."""
    with client() as c:
        resp = c.delete(f"/people/{employee_id}/salaries/{entry_id}")
    handle_response(ctx, resp)


# --- Equities ---

@people.command("equities")
@click.argument("employee_id")
@click.pass_context
def list_equities(ctx, employee_id):
    """List employee's equity grants."""
    with client() as c:
        resp = c.get(f"/people/{employee_id}/equities")
    handle_response(ctx, resp, ["id", "quantity", "equityType", "vestingCommencementDate"], "values")


@people.command("create-equity")
@click.argument("employee_id")
@click.argument("entry_json")
@click.pass_context
def create_equity(ctx, employee_id, entry_json):
    """Create an equity grant. Pass entry as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.post(f"/people/{employee_id}/equities", json=body)
    handle_response(ctx, resp)


@people.command("update-equity")
@click.argument("employee_id")
@click.argument("entry_id", type=int)
@click.argument("entry_json")
@click.pass_context
def update_equity(ctx, employee_id, entry_id, entry_json):
    """Update an equity grant. Pass fields as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.put(f"/people/{employee_id}/equities/{entry_id}", json=body)
    handle_response(ctx, resp)


@people.command("delete-equity")
@click.argument("employee_id")
@click.argument("entry_id", type=int)
@click.pass_context
def delete_equity(ctx, employee_id, entry_id):
    """Delete an equity grant."""
    with client() as c:
        resp = c.delete(f"/people/{employee_id}/equities/{entry_id}")
    handle_response(ctx, resp)


# --- Variable Payments ---

@people.command("variable-payments")
@click.argument("employee_id")
@click.pass_context
def list_variable(ctx, employee_id):
    """List employee's variable payments."""
    with client() as c:
        resp = c.get(f"/people/{employee_id}/variable")
    handle_response(ctx, resp, ["id", "type", "paymentPeriod", "companyPercent"], "values")


@people.command("create-variable-payment")
@click.argument("employee_id")
@click.argument("entry_json")
@click.pass_context
def create_variable(ctx, employee_id, entry_json):
    """Create a variable payment. Pass entry as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.post(f"/people/{employee_id}/variable", json=body)
    handle_response(ctx, resp)


@people.command("delete-variable-payment")
@click.argument("employee_id")
@click.argument("entry_id", type=int)
@click.pass_context
def delete_variable(ctx, employee_id, entry_id):
    """Delete a variable payment."""
    with client() as c:
        resp = c.delete(f"/people/{employee_id}/variable/{entry_id}")
    handle_response(ctx, resp)


# --- Training ---

@people.command("training")
@click.argument("employee_id")
@click.pass_context
def list_training(ctx, employee_id):
    """List employee's training records."""
    with client() as c:
        resp = c.get(f"/people/{employee_id}/training")
    handle_response(ctx, resp, ["id", "name", "status", "startDate", "endDate"], "values")


@people.command("create-training")
@click.argument("employee_id")
@click.argument("entry_json")
@click.pass_context
def create_training(ctx, employee_id, entry_json):
    """Create a training record. Pass entry as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.post(f"/people/{employee_id}/training", json=body)
    handle_response(ctx, resp)


@people.command("delete-training")
@click.argument("employee_id")
@click.argument("entry_id", type=int)
@click.pass_context
def delete_training(ctx, employee_id, entry_id):
    """Delete a training record."""
    with client() as c:
        resp = c.delete(f"/people/{employee_id}/training/{entry_id}")
    handle_response(ctx, resp)
