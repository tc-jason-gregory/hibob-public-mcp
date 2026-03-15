import click
from ..auth import client
from ..output import handle_response, print_error


@click.group("docs")
@click.pass_context
def docs(ctx):
    """Documents - list, upload, delete employee documents."""
    pass


@docs.command("list")
@click.argument("employee_id")
@click.pass_context
def list_docs(ctx, employee_id):
    """List all documents for an employee."""
    with client() as c:
        resp = c.get(f"/docs/people/{employee_id}")
    handle_response(ctx, resp)


@docs.command("upload-shared")
@click.argument("employee_id")
@click.option("--name", required=True, help="Document name")
@click.option("--url", required=True, help="Document URL")
@click.option("--tags", help="Comma-separated tags")
@click.pass_context
def upload_shared(ctx, employee_id, name, url, tags):
    """Upload a document to an employee's shared folder (by URL)."""
    body = {"documentName": name, "documentUrl": url}
    if tags:
        body["tags"] = [t.strip() for t in tags.split(",")]
    with client() as c:
        resp = c.post(f"/docs/people/{employee_id}/shared", json=body)
    handle_response(ctx, resp)


@docs.command("upload-confidential")
@click.argument("employee_id")
@click.option("--name", required=True, help="Document name")
@click.option("--url", required=True, help="Document URL")
@click.option("--tags", help="Comma-separated tags")
@click.pass_context
def upload_confidential(ctx, employee_id, name, url, tags):
    """Upload a document to an employee's confidential folder (by URL)."""
    body = {"documentName": name, "documentUrl": url}
    if tags:
        body["tags"] = [t.strip() for t in tags.split(",")]
    with client() as c:
        resp = c.post(f"/docs/people/{employee_id}/confidential", json=body)
    handle_response(ctx, resp)


@docs.command("upload-shared-file")
@click.argument("employee_id")
@click.argument("file_path", type=click.Path(exists=True))
@click.pass_context
def upload_shared_file(ctx, employee_id, file_path):
    """Upload a file to an employee's shared folder."""
    with open(file_path, "rb") as f:
        with client() as c:
            resp = c.post(
                f"/docs/people/{employee_id}/shared/upload",
                files={"file": f},
            )
    handle_response(ctx, resp)


@docs.command("upload-confidential-file")
@click.argument("employee_id")
@click.argument("file_path", type=click.Path(exists=True))
@click.pass_context
def upload_confidential_file(ctx, employee_id, file_path):
    """Upload a file to an employee's confidential folder."""
    with open(file_path, "rb") as f:
        with client() as c:
            resp = c.post(
                f"/docs/people/{employee_id}/confidential/upload",
                files={"file": f},
            )
    handle_response(ctx, resp)


@docs.command("delete-shared")
@click.argument("employee_id")
@click.argument("doc_id")
@click.pass_context
def delete_shared(ctx, employee_id, doc_id):
    """Delete a document from an employee's shared folder."""
    with client() as c:
        resp = c.delete(f"/docs/people/{employee_id}/shared/{doc_id}")
    handle_response(ctx, resp)


@docs.command("delete-confidential")
@click.argument("employee_id")
@click.argument("doc_id")
@click.pass_context
def delete_confidential(ctx, employee_id, doc_id):
    """Delete a document from an employee's confidential folder."""
    with client() as c:
        resp = c.delete(f"/docs/people/{employee_id}/confidential/{doc_id}")
    handle_response(ctx, resp)
