import click
from ..auth import client
from ..output import handle_response


@click.group("tasks")
@click.pass_context
def tasks(ctx):
    """Tasks management."""
    pass


@tasks.command("list")
@click.pass_context
def list_tasks(ctx):
    """List all open tasks."""
    with client() as c:
        resp = c.get("/tasks")
    handle_response(ctx, resp, ["id", "title", "description", "status"], "tasks")


@tasks.command("mine")
@click.pass_context
def my_tasks(ctx):
    """List my tasks."""
    with client() as c:
        resp = c.get("/my/tasks")
    handle_response(ctx, resp, ["id", "title", "description", "status"], "tasks")


@tasks.command("employee")
@click.argument("employee_id")
@click.option("--status", type=click.Choice(["open", "closed"]), help="Filter by status")
@click.pass_context
def employee_tasks(ctx, employee_id, status):
    """List tasks for a specific employee."""
    params = {}
    if status:
        params["task_status"] = status
    with client() as c:
        resp = c.get(f"/tasks/people/{employee_id}", params=params)
    handle_response(ctx, resp, ["id", "title", "description", "status"], "tasks")


@tasks.command("complete")
@click.argument("task_id")
@click.pass_context
def complete_task(ctx, task_id):
    """Mark a task as complete."""
    with client() as c:
        resp = c.post(f"/tasks/{task_id}/complete")
    handle_response(ctx, resp)
