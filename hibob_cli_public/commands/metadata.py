import json
import click
from ..auth import client
from ..output import handle_response


@click.group("metadata")
@click.pass_context
def metadata(ctx):
    """Metadata - named lists, people fields, custom tables."""
    pass


# --- Named Lists ---

@metadata.command("lists")
@click.option("--include-archived", is_flag=True, help="Include archived items")
@click.pass_context
def get_lists(ctx, include_archived):
    """Get all company named lists."""
    params = {}
    if include_archived:
        params["includeArchived"] = "true"
    with client() as c:
        resp = c.get("/company/named-lists", params=params)
    handle_response(ctx, resp)


@metadata.command("list-get")
@click.argument("list_name")
@click.option("--include-archived", is_flag=True, help="Include archived items")
@click.pass_context
def get_list(ctx, list_name, include_archived):
    """Get a specific named list by name."""
    params = {}
    if include_archived:
        params["includeArchived"] = "true"
    with client() as c:
        resp = c.get(f"/company/named-lists/{list_name}", params=params)
    handle_response(ctx, resp)


@metadata.command("list-add-item")
@click.argument("list_name")
@click.option("--name", required=True, help="Item name")
@click.option("--parent-id", help="Parent item ID (for hierarchy lists)")
@click.pass_context
def add_list_item(ctx, list_name, name, parent_id):
    """Add a new item to a named list."""
    body = {"name": name}
    if parent_id:
        body["parentId"] = parent_id
    with client() as c:
        resp = c.post(f"/company/named-lists/{list_name}", json=body)
    handle_response(ctx, resp)


@metadata.command("list-update-item")
@click.argument("list_name")
@click.argument("item_id")
@click.option("--name", help="New item name")
@click.option("--parent-id", help="New parent item ID")
@click.pass_context
def update_list_item(ctx, list_name, item_id, name, parent_id):
    """Update an item in a named list."""
    body = {}
    if name:
        body["name"] = name
    if parent_id:
        body["parentId"] = parent_id
    with client() as c:
        resp = c.put(f"/company/named-lists/{list_name}/{item_id}", json=body)
    handle_response(ctx, resp)


@metadata.command("list-delete-item")
@click.argument("list_name")
@click.argument("item_id")
@click.pass_context
def delete_list_item(ctx, list_name, item_id):
    """Delete an item from a named list."""
    with client() as c:
        resp = c.delete(f"/company/named-lists/{list_name}/{item_id}")
    handle_response(ctx, resp)


# --- People Fields ---

@metadata.command("fields")
@click.pass_context
def get_fields(ctx):
    """Get all company people fields."""
    with client() as c:
        resp = c.get("/company/people/fields")
    handle_response(ctx, resp)


@metadata.command("create-field")
@click.option("--name", required=True, help="Field name")
@click.option("--category", help="Field category")
@click.option("--type", "field_type", required=True, help="Field type")
@click.option("--description", help="Field description")
@click.option("--historical", is_flag=True, help="Whether field is historical")
@click.pass_context
def create_field(ctx, name, category, field_type, description, historical):
    """Create a new people field."""
    body = {"name": name, "type": field_type}
    if category:
        body["category"] = category
    if description:
        body["description"] = description
    if historical:
        body["historical"] = True
    with client() as c:
        resp = c.post("/company/people/fields", json=body)
    handle_response(ctx, resp)


@metadata.command("update-field")
@click.argument("field_id")
@click.option("--name", help="New field name")
@click.option("--description", help="New description")
@click.pass_context
def update_field(ctx, field_id, name, description):
    """Update an existing people field."""
    body = {}
    if name:
        body["name"] = name
    if description:
        body["description"] = description
    with client() as c:
        resp = c.put(f"/company/people/fields/{field_id}", json=body)
    handle_response(ctx, resp)


@metadata.command("delete-field")
@click.argument("field_id")
@click.pass_context
def delete_field(ctx, field_id):
    """Delete a people field."""
    with client() as c:
        resp = c.delete(f"/company/people/fields/{field_id}")
    handle_response(ctx, resp)


# --- Custom Tables ---

@metadata.command("custom-tables")
@click.pass_context
def list_custom_tables(ctx):
    """List all custom table metadata."""
    with client() as c:
        resp = c.get("/people/custom-tables/metadata")
    handle_response(ctx, resp)


@metadata.command("custom-table")
@click.argument("table_id")
@click.pass_context
def get_custom_table(ctx, table_id):
    """Get metadata for a specific custom table."""
    with client() as c:
        resp = c.get(f"/people/custom-tables/metadata/{table_id}")
    handle_response(ctx, resp)


@metadata.command("custom-table-entries")
@click.argument("employee_id")
@click.argument("table_id")
@click.option("--include-human-readable", is_flag=True, help="Include human-readable values")
@click.pass_context
def get_custom_table_entries(ctx, employee_id, table_id, include_human_readable):
    """List entries of a custom table for an employee."""
    params = {}
    if include_human_readable:
        params["includeHumanReadable"] = "true"
    with client() as c:
        resp = c.get(f"/people/custom-tables/{employee_id}/{table_id}", params=params)
    handle_response(ctx, resp)


@metadata.command("create-custom-table-entry")
@click.argument("employee_id")
@click.argument("table_id")
@click.argument("entry_json")
@click.pass_context
def create_custom_table_entry(ctx, employee_id, table_id, entry_json):
    """Create a custom table entry. Pass data as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.post(f"/people/custom-tables/{employee_id}/{table_id}", json=body)
    handle_response(ctx, resp)


@metadata.command("update-custom-table-entry")
@click.argument("employee_id")
@click.argument("table_id")
@click.argument("entry_id")
@click.argument("entry_json")
@click.pass_context
def update_custom_table_entry(ctx, employee_id, table_id, entry_id, entry_json):
    """Update a custom table entry. Pass data as JSON string."""
    body = json.loads(entry_json)
    with client() as c:
        resp = c.put(f"/people/custom-tables/{employee_id}/{table_id}/{entry_id}", json=body)
    handle_response(ctx, resp)


@metadata.command("delete-custom-table-entry")
@click.argument("employee_id")
@click.argument("table_id")
@click.argument("entry_id")
@click.pass_context
def delete_custom_table_entry(ctx, employee_id, table_id, entry_id):
    """Delete a custom table entry."""
    with client() as c:
        resp = c.delete(f"/people/custom-tables/{employee_id}/{table_id}/{entry_id}")
    handle_response(ctx, resp)
