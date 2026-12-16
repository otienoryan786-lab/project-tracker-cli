"""Task model."""
from models.base import Entity
from utils.errors import ValidationError
from utils.validators import validate_non_empty

VALID_STATUSES = ("pending", "in-progress", "complete")


class Task(Entity):
    """A unit of work inside a project, optionally assigned to a user (by name)."""

    def __init__(self, title, project_id, assigned_to=None, status="pending", task_id=None):
        self.id = self._assign_id(task_id)
        self.title = title
        self.project_id = project_id
        self.assigned_to = assigned_to
        self.status = status

    @property
    def title(self):
        """Task title (cannot be empty)."""
        return self._title

    @title.setter
    def title(self, value):
        self._title = validate_non_empty(value, "Task title")

    @property
    def status(self):
        """One of: pending, in-progress, complete."""
        return self._status

    @status.setter
    def status(self, value):
        if value not in VALID_STATUSES:
            raise ValidationError(f"Status must be one of {', '.join(VALID_STATUSES)}.")
        self._status = value

    @property
    def is_complete(self):
        """True when the task is finished."""
        return self._status == "complete"

    def mark_complete(self):
        """Mark this task as complete."""
        self.status = "complete"

    def to_dict(self):
        """Convert to a JSON-friendly dict."""
        return {"id": self.id, "title": self.title, "status": self.status,
                "assigned_to": self.assigned_to, "project_id": self.project_id}

    @classmethod
    def from_dict(cls, data):
        """Rebuild a Task from a saved dict."""
        return cls(data["title"], data["project_id"], data.get("assigned_to"),
                   data.get("status", "pending"), data["id"])

    def __str__(self):
        return f"Task #{self.id}: {self.title} ({self.status})"

    def __repr__(self):
        return f"Task(id={self.id}, title={self.title!r}, status={self.status!r})"
