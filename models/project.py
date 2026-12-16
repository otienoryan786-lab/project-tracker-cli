"""Project model: belongs to one owner (User) and holds many tasks and contributors."""
from datetime import date

from models.base import Entity
from models.task import Task
from utils.errors import NotFoundError
from utils.validators import parse_due_date, validate_non_empty


class Project(Entity):
    """A project with a title, description, optional due date, tasks and contributors.

    Relationships:
      * one-to-many: User -> Projects (via owner_id)
      * one-to-many: Project -> Tasks
      * many-to-many: Users <-> Projects through `contributors` (a list of user names)
    """

    def __init__(self, title, owner_id, description="", due_date=None,
                 contributors=None, project_id=None):
        self.id = self._assign_id(project_id)
        self.title = title
        self.description = description or ""
        self.due_date = due_date
        self.owner_id = owner_id
        self.contributors = list(contributors or [])
        self._tasks = []

    @property
    def title(self):
        """Project title (cannot be empty)."""
        return self._title

    @title.setter
    def title(self, value):
        self._title = validate_non_empty(value, "Project title")

    @property
    def due_date(self):
        """Due date as a `date` (or None)."""
        return self._due_date

    @due_date.setter
    def due_date(self, value):
        if value is None or value == "" or isinstance(value, date):
            self._due_date = value or None
        else:
            self._due_date = parse_due_date(value)

    @property
    def tasks(self):
        """A copy of this project's task list."""
        return list(self._tasks)

    @property
    def progress(self):
        """Percentage (0-100) of tasks that are complete."""
        if not self._tasks:
            return 0
        done = sum(1 for t in self._tasks if t.is_complete)
        return round(100 * done / len(self._tasks))

    @property
    def is_overdue(self):
        """True if the due date has passed and the project is not 100% complete."""
        return bool(self._due_date and self._due_date < date.today()
                    and (not self._tasks or self.progress < 100))

    def add_task(self, task):
        """Attach a Task object to this project."""
        self._tasks.append(task)
        return task

    def get_task(self, task_id):
        """Find a task by ID or raise NotFoundError."""
        for t in self._tasks:
            if t.id == task_id:
                return t
        raise NotFoundError(f"Task #{task_id} not found in project '{self.title}'.")

    def add_contributor(self, user_name):
        """Add a user (by name) as a contributor; ignores duplicates."""
        if user_name.lower() not in (c.lower() for c in self.contributors):
            self.contributors.append(user_name)

    def to_dict(self):
        """Convert to a JSON-friendly dict, including nested tasks."""
        return {"id": self.id, "title": self.title, "description": self.description,
                "due_date": self.due_date.isoformat() if self.due_date else None,
                "owner_id": self.owner_id, "contributors": self.contributors,
                "tasks": [t.to_dict() for t in self._tasks]}

    @classmethod
    def from_dict(cls, data):
        """Rebuild a Project (and its tasks) from a saved dict."""
        project = cls(data["title"], data["owner_id"], data.get("description", ""),
                      data.get("due_date"), data.get("contributors"), data["id"])
        for task_data in data.get("tasks", []):
            project.add_task(Task.from_dict(task_data))
        return project

    def __str__(self):
        due = self.due_date or "no due date"
        return f"Project #{self.id}: {self.title} (due {due}, {len(self._tasks)} tasks)"

    def __repr__(self):
        return f"Project(id={self.id}, title={self.title!r})"
