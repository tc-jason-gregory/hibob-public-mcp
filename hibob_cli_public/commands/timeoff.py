import json
import click
from ..auth import client
from ..output import handle_response, print_error


@click.group("timeoff")
@click.pass_context
def timeoff(ctx):
    """Time off - requests, who's out, policies, balances."""
    pass


@timeoff.command("whosout")
@click.option("--from", "from_date", required=True, help="Start date (YYYY-MM-DD)")
@click.option("--to", "to_date", required=True, help="End date (YYYY-MM-DD)")
@click.option("--include-hourly", is_flag=True, help="Include hourly requests")
@click.option("--include-private", is_flag=True, help="Show policy type name instead of public name")
@click.pass_context
def whosout(ctx, from_date, to_date, include_hourly, include_private):
    """List who's out of the office."""
    params = {"from": from_date, "to": to_date}
    if include_hourly:
        params["includeHourly"] = "true"
    if include_private:
        params["includePrivate"] = "true"
    with client() as c:
        resp = c.get("/timeoff/whosout", params=params)
    handle_response(ctx, resp, ["employeeId", "employeeDisplayName", "policyTypeDisplayName", "startDate", "endDate", "startPortion", "endPortion"], "outs")


@timeoff.command("outtoday")
@click.option("--date", help="Date to check (YYYY-MM-DD, defaults to today)")
@click.option("--include-hourly", is_flag=True, help="Include hourly requests")
@click.pass_context
def outtoday(ctx, date, include_hourly):
    """List who's out today."""
    params = {}
    if date:
        params["today"] = date
    if include_hourly:
        params["includeHourly"] = "true"
    with client() as c:
        resp = c.get("/timeoff/outtoday", params=params)
    handle_response(ctx, resp, ["employeeId", "employeeDisplayName", "policyTypeDisplayName", "startDate", "endDate"], "outs")


@timeoff.command("submit-request")
@click.argument("employee_id")
@click.option("--policy-type", required=True, help="Policy type name")
@click.option("--start-date", required=True, help="Start date (YYYY-MM-DD)")
@click.option("--end-date", help="End date (YYYY-MM-DD)")
@click.option("--range-type", help="Request range type")
@click.option("--hours", type=int, help="Number of hours")
@click.option("--minutes", type=int, help="Number of minutes")
@click.option("--skip-approval", is_flag=True, help="Skip manager approval")
@click.option("--approver", help="Approver employee ID")
@click.option("--description", help="Request description")
@click.option("--reason-code", help="Reason code")
@click.pass_context
def submit_request(ctx, employee_id, policy_type, start_date, end_date, range_type,
                   hours, minutes, skip_approval, approver, description, reason_code):
    """Submit a new time off request."""
    body = {"policyType": policy_type, "startDate": start_date}
    if end_date:
        body["endDate"] = end_date
    if range_type:
        body["requestRangeType"] = range_type
    if hours is not None:
        body["hours"] = hours
    if minutes is not None:
        body["minutes"] = minutes
    if skip_approval:
        body["skipManagerApproval"] = True
    if approver:
        body["approver"] = approver
    if description:
        body["description"] = description
    if reason_code:
        body["reasonCode"] = reason_code
    with client() as c:
        resp = c.post(f"/timeoff/employees/{employee_id}/requests", json=body)
    handle_response(ctx, resp)


@timeoff.command("get-request")
@click.argument("employee_id")
@click.argument("request_id", type=int)
@click.pass_context
def get_request(ctx, employee_id, request_id):
    """Get details of an existing time off request."""
    with client() as c:
        resp = c.get(f"/timeoff/employees/{employee_id}/requests/{request_id}")
    handle_response(ctx, resp)


@timeoff.command("cancel-request")
@click.argument("employee_id")
@click.argument("request_id", type=int)
@click.pass_context
def cancel_request(ctx, employee_id, request_id):
    """Cancel an existing time off request."""
    with client() as c:
        resp = c.delete(f"/timeoff/employees/{employee_id}/requests/{request_id}")
    handle_response(ctx, resp)


@timeoff.command("changes")
@click.option("--since", required=True, help="ISO-8601 datetime to get changes since")
@click.pass_context
def changes(ctx, since):
    """Get all new/deleted time off requests since a date."""
    with client() as c:
        resp = c.get("/timeoff/requests/changes", params={"since": since})
    handle_response(ctx, resp)


@timeoff.command("balance")
@click.argument("employee_id")
@click.option("--policy-type", required=True, help="Policy type name")
@click.option("--date", required=True, help="Point in time (YYYY-MM-DD)")
@click.pass_context
def balance(ctx, employee_id, policy_type, date):
    """Get the time off balance for an employee."""
    with client() as c:
        resp = c.get(f"/timeoff/employees/{employee_id}/balance", params={"policyType": policy_type, "date": date})
    handle_response(ctx, resp)


@timeoff.command("create-adjustment")
@click.argument("employee_id")
@click.option("--adjustment-type", required=True, help="Adjustment type")
@click.option("--policy-type", required=True, help="Policy type name")
@click.option("--effective-date", required=True, help="Effective date (YYYY-MM-DD)")
@click.option("--amount", required=True, type=float, help="Adjustment amount")
@click.option("--reason", help="Reason for adjustment")
@click.pass_context
def create_adjustment(ctx, employee_id, adjustment_type, policy_type, effective_date, amount, reason):
    """Create a balance adjustment."""
    body = {
        "adjustmentType": adjustment_type,
        "policyType": policy_type,
        "effectiveDate": effective_date,
        "amount": amount,
    }
    if reason:
        body["reason"] = reason
    with client() as c:
        resp = c.post(f"/timeoff/employees/{employee_id}/adjustments", json=body)
    handle_response(ctx, resp)


@timeoff.command("policy-types")
@click.pass_context
def list_policy_types(ctx):
    """List all policy type names."""
    with client() as c:
        resp = c.get("/timeoff/policy-types")
    handle_response(ctx, resp, ["name"], "names")


@timeoff.command("policy-type")
@click.argument("policy_type")
@click.pass_context
def get_policy_type(ctx, policy_type):
    """Get details of a specific policy type."""
    with client() as c:
        resp = c.get(f"/timeoff/policy-types/{policy_type}")
    handle_response(ctx, resp)


@timeoff.command("reason-codes")
@click.argument("policy_type")
@click.pass_context
def get_reason_codes(ctx, policy_type):
    """Get reason codes for a policy type."""
    with client() as c:
        resp = c.get(f"/timeoff/policy-types/{policy_type}/reason-codes")
    handle_response(ctx, resp)


@timeoff.command("add-reason-codes")
@click.argument("policy_type")
@click.argument("codes_json")
@click.pass_context
def add_reason_codes(ctx, policy_type, codes_json):
    """Add reason codes to a policy type. Pass as JSON array of strings."""
    codes = json.loads(codes_json)
    with client() as c:
        resp = c.post(f"/timeoff/policy-types/{policy_type}/reason-codes", json={"reasonCodes": codes})
    handle_response(ctx, resp)


@timeoff.command("policies")
@click.option("--name", required=True, help="Policy name")
@click.pass_context
def get_policy(ctx, name):
    """Get policy details by name."""
    with client() as c:
        resp = c.get("/timeoff/policies", params={"policyName": name})
    handle_response(ctx, resp)


@timeoff.command("policy-names")
@click.option("--policy-type", required=True, help="Policy type name")
@click.pass_context
def list_policy_names(ctx, policy_type):
    """List policy names for a given policy type."""
    with client() as c:
        resp = c.get("/timeoff/policies/names", params={"policyTypeName": policy_type})
    handle_response(ctx, resp)
