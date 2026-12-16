"""Pretty terminal output using the `rich` package."""
from rich.console import Console
from rich.markup import escape
from rich.table import Table

console = Console()


def success(message):
    console.print(f"[bold green]OK[/bold green] {escape(message)}")


def error(message):
    console.print(f"[bold red]Error:[/bold red] {escape(message)}")


def info(message):
    console.print(escape(message))


def show_users(users):
    """Print a table of users and how many projects each owns."""
    if not users:
        return info("No users yet. Add one with: add-user --name \"Alex\"")
    table = Table(title="Users")
    for col in ("ID", "Name", "Email", "Projects"):
        table.add_column(col)
    for u in users:
        table.add_row(str(u.id), escape(u.name), escape(u.email or "-"), str(len(u.projects)))
    console.print(table)


def show_projects(projects, owners):
    """Print a table of projects. `owners` maps owner_id -> User."""
    if not projects:
        return info("No projects found.")
    table = Table(title="Projects")
    for col in ("ID", "Title", "Owner", "Due", "Tasks", "Progress"):
        table.add_column(col)
    for p in projects:
        owner = owners.get(p.owner_id)
        due = str(p.due_date) if p.due_date else "-"
        if p.is_overdue:
            due = f"[red]{due} (overdue)[/red]"
        table.add_row(str(p.id), escape(p.title), escape(owner.name if owner else "?"),
                      due, str(len(p.tasks)), f"{p.progress}%")
    console.print(table)


def show_tasks(tasks, project_titles=None):
    """Print a table of tasks. `project_titles` maps project_id -> title."""
    if not tasks:
        return info("No tasks found.")
    project_titles = project_titles or {}
    table = Table(title="Tasks")
    for col in ("ID", "Title", "Project", "Status", "Assigned to"):
        table.add_column(col)
    for t in tasks:
        colour = {"complete": "green", "in-progress": "yellow"}.get(t.status, "white")
        table.add_row(str(t.id), escape(t.title), escape(project_titles.get(t.project_id, "?")),
                      f"[{colour}]{t.status}[/{colour}]", escape(t.assigned_to or "-"))
    console.print(table)
