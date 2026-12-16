"""Tracker: the service layer that owns all users/projects/tasks and talks to storage."""
import logging
from pathlib import Path

from models.project import Project
from models.task import Task
from models.user import User
from utils.errors import DuplicateError, NotFoundError, StorageError, ValidationError
from utils.storage import DEFAULT_PATH, load_data, save_data

logger = logging.getLogger(__name__)


class Tracker:
    """Holds every user and project in memory and saves/loads them as JSON."""

    def __init__(self, path=DEFAULT_PATH):
        self.path = Path(path)
        self.users = []
        self.projects = []

    # ---------- persistence ----------
    @classmethod
    def load(cls, path=DEFAULT_PATH):
        """Create a Tracker from a JSON file (handles missing/corrupt files)."""
        tracker = cls(path)
        data = load_data(path)
        try:
            tracker.users = [User.from_dict(u) for u in data["users"]]
            for p in data["projects"]:
                project = Project.from_dict(p)
                owner = tracker.get_user_by_id(project.owner_id)
                owner.add_project(project)
                tracker.projects.append(project)
        except (KeyError, TypeError, ValueError, NotFoundError) as exc:
            raise StorageError(f"Data file {path} has an unexpected structure: {exc!r}")
        logger.debug("Loaded %d users, %d projects", len(tracker.users), len(tracker.projects))
        return tracker

    def save(self):
        """Write everything to the JSON file."""
        save_data({"users": [u.to_dict() for u in self.users],
                   "projects": [p.to_dict() for p in self.projects]}, self.path)
        logger.debug("Saved data to %s", self.path)

    # ---------- lookups ----------
    def get_user(self, name):
        """Find a user by name (case-insensitive)."""
        for u in self.users:
            if u.name.lower() == str(name).strip().lower():
                return u
        raise NotFoundError(f"User '{name}' not found.")

    def get_user_by_id(self, user_id):
        """Find a user by ID."""
        for u in self.users:
            if u.id == user_id:
                return u
        raise NotFoundError(f"User #{user_id} not found.")

    def get_project(self, title):
        """Find a project by title (case-insensitive)."""
        for p in self.projects:
            if p.title.lower() == str(title).strip().lower():
                return p
        raise NotFoundError(f"Project '{title}' not found.")

    def all_tasks(self):
        """Every task across every project."""
        return [t for p in self.projects for t in p.tasks]

    def find_task(self, task_id):
        """Find a task by ID, returning (project, task)."""
        for p in self.projects:
            for t in p.tasks:
                if t.id == task_id:
                    return p, t
        raise NotFoundError(f"Task #{task_id} not found.")

    # ---------- users ----------
    def add_user(self, name, email=""):
        """Create a user. Names must be unique."""
        try:
            self.get_user(name)
        except NotFoundError:
            user = User(name, email)
            self.users.append(user)
            return user
        raise DuplicateError(f"User '{name}' already exists.")

    # ---------- projects ----------
    def add_project(self, user_name, title, description="", due_date=None):
        """Create a project owned by an existing user. Titles must be unique."""
        owner = self.get_user(user_name)
        try:
            self.get_project(title)
        except NotFoundError:
            project = Project(title, owner.id, description, due_date)
            project.add_contributor(owner.name)
            owner.add_project(project)
            self.projects.append(project)
            return project
        raise DuplicateError(f"Project '{title}' already exists.")

    def update_project(self, title, new_title=None, description=None, due_date=None):
        """Edit a project's title, description and/or due date."""
        project = self.get_project(title)
        if new_title is not None and new_title.lower() != project.title.lower():
            try:
                self.get_project(new_title)
                raise DuplicateError(f"Project '{new_title}' already exists.")
            except NotFoundError:
                pass
        if new_title is not None:
            project.title = new_title
        if description is not None:
            project.description = description
        if due_date is not None:
            project.due_date = due_date
        return project

    def add_contributor(self, project_title, user_name):
        """Make an existing user a contributor on a project (many-to-many)."""
        project, user = self.get_project(project_title), self.get_user(user_name)
        project.add_contributor(user.name)
        return project

    def projects_for_user(self, user_name):
        """Projects the user owns or contributes to."""
        user = self.get_user(user_name)
        return [p for p in self.projects
                if p.owner_id == user.id or user.name.lower() in (c.lower() for c in p.contributors)]

    def search_projects(self, keyword="", user_name=None):
        """Search projects by keyword in title/description, optionally for one user."""
        pool = self.projects_for_user(user_name) if user_name else self.projects
        keyword = (keyword or "").strip().lower()
        return [p for p in pool if keyword in p.title.lower() or keyword in p.description.lower()]

    # ---------- tasks ----------
    def add_task(self, project_title, title, assigned_to=None):
        """Add a task to a project; assigning a user also makes them a contributor."""
        project = self.get_project(project_title)
        if assigned_to:
            user = self.get_user(assigned_to)
            assigned_to = user.name
            project.add_contributor(user.name)
        return project.add_task(Task(title, project.id, assigned_to))

    def assign_task(self, task_id, user_name):
        """Assign an existing task to a user."""
        project, task = self.find_task(task_id)
        user = self.get_user(user_name)
        task.assigned_to = user.name
        project.add_contributor(user.name)
        return task

    def complete_task(self, task_id):
        """Mark a task complete."""
        _, task = self.find_task(task_id)
        if task.is_complete:
            raise ValidationError(f"Task #{task_id} is already complete.")
        task.mark_complete()
        return task
