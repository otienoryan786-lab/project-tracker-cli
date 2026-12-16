"""Command-line entry point for the Project Management CLI Tool.

Run `python main.py --help` to see every command.
"""
import argparse
import logging
import sys

from models import Tracker
from utils import display
from utils.errors import TrackerError
from utils.storage import DEFAULT_PATH


def build_parser():
    """Create the argparse parser with all subcommands."""
    parser = argparse.ArgumentParser(
        prog="tracker", description="Manage users, projects and tasks from the command line.")
    parser.add_argument("--data", default=str(DEFAULT_PATH), help="path to the JSON data file")
    parser.add_argument("-v", "--verbose", action="store_true", help="show debug logging")
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    def cmd(name, help_text):
        return sub.add_parser(name, help=help_text, description=help_text)

    p = cmd("add-user", "Create a new user")
    p.add_argument("--name", required=True)
    p.add_argument("--email", default="", help="optional email address")

    cmd("list-users", "List all users")

    p = cmd("add-project", "Add a project to a user")
    p.add_argument("--user", required=True, help="owner's name")
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--due", help="due date, e.g. 2026-12-31")

    p = cmd("list-projects", "List projects (optionally only one user's)")
    p.add_argument("--user", help="only show projects this user owns or contributes to")

    p = cmd("search-projects", "Search projects by keyword")
    p.add_argument("--keyword", required=True)
    p.add_argument("--user", help="limit the search to one user's projects")

    p = cmd("show-project", "Show a project's details and tasks")
    p.add_argument("--project", required=True, help="project title")

    p = cmd("update-project", "Edit a project's title, description or due date")
    p.add_argument("--project", required=True, help="current project title")
    p.add_argument("--title", help="new title")
    p.add_argument("--description")
    p.add_argument("--due")

    p = cmd("add-contributor", "Add a user as a contributor to a project")
    p.add_argument("--project", required=True)
    p.add_argument("--user", required=True)

    p = cmd("add-task", "Add a task to a project")
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--assign", help="user name to assign the task to")

    p = cmd("list-tasks", "List tasks (optionally for one project or status)")
    p.add_argument("--project")
    p.add_argument("--status", choices=["pending", "in-progress", "complete"])

    p = cmd("assign-task", "Assign a task to a user")
    p.add_argument("--id", type=int, required=True, help="task ID")
    p.add_argument("--user", required=True)

    p = cmd("complete-task", "Mark a task as complete")
    p.add_argument("--id", type=int, required=True, help="task ID")
    return parser


# ---------- command handlers: each returns True if data changed ----------
def add_user(t, a):
    display.success(f"Added {t.add_user(a.name, a.email)}")
    return True


def list_users(t, a):
    display.show_users(t.users)
    return False


def add_project(t, a):
    display.success(f"Added {t.add_project(a.user, a.title, a.description, a.due)}")
    return True


def _owners(t):
    return {u.id: u for u in t.users}


def list_projects(t, a):
    projects = t.projects_for_user(a.user) if a.user else t.projects
    display.show_projects(projects, _owners(t))
    return False


def search_projects(t, a):
    display.show_projects(t.search_projects(a.keyword, a.user), _owners(t))
    return False


def show_project(t, a):
    p = t.get_project(a.project)
    display.info(f"{p}\nDescription: {p.description or '-'}\n"
                 f"Contributors: {', '.join(p.contributors) or '-'}\nProgress: {p.progress}%")
    display.show_tasks(p.tasks, {p.id: p.title})
    return False


def update_project(t, a):
    display.success(f"Updated {t.update_project(a.project, a.title, a.description, a.due)}")
    return True


def add_contributor(t, a):
    p = t.add_contributor(a.project, a.user)
    display.success(f"{a.user} is now a contributor on '{p.title}'")
    return True


def add_task(t, a):
    display.success(f"Added {t.add_task(a.project, a.title, a.assign)}")
    return True


def list_tasks(t, a):
    tasks = t.get_project(a.project).tasks if a.project else t.all_tasks()
    if a.status:
        tasks = [x for x in tasks if x.status == a.status]
    display.show_tasks(tasks, {p.id: p.title for p in t.projects})
    return False


def assign_task(t, a):
    display.success(f"Assigned {t.assign_task(a.id, a.user)} to {a.user}")
    return True


def complete_task(t, a):
    display.success(f"Completed {t.complete_task(a.id)}")
    return True


HANDLERS = {
    "add-user": add_user, "list-users": list_users, "add-project": add_project,
    "list-projects": list_projects, "search-projects": search_projects,
    "show-project": show_project, "update-project": update_project,
    "add-contributor": add_contributor, "add-task": add_task, "list-tasks": list_tasks,
    "assign-task": assign_task, "complete-task": complete_task,
}


def main(argv=None):
    """Parse arguments, run the chosen command, save if needed. Returns an exit code."""
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.WARNING,
                        format="%(levelname)s %(name)s: %(message)s")
    try:
        tracker = Tracker.load(args.data)
        if HANDLERS[args.command](tracker, args):
            tracker.save()
        return 0
    except TrackerError as exc:
        display.error(str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
