"""User model (inherits from Person)."""
from models.base import Entity
from models.person import Person


class User(Person, Entity):
    """A team member who owns one or more projects (one-to-many)."""

    def __init__(self, name, email="", user_id=None):
        super().__init__(name, email)
        self.id = self._assign_id(user_id)
        self._projects = []

    @property
    def projects(self):
        """A copy of the projects owned by this user."""
        return list(self._projects)

    def add_project(self, project):
        """Link a Project to this user."""
        if project not in self._projects:
            self._projects.append(project)

    def to_dict(self):
        """Convert to a JSON-friendly dict."""
        return {"id": self.id, "name": self.name, "email": self.email}

    @classmethod
    def from_dict(cls, data):
        """Rebuild a User from a saved dict."""
        return cls(data["name"], data.get("email", ""), data["id"])

    def __str__(self):
        return f"User #{self.id}: {super().__str__()}"

    def __repr__(self):
        return f"User(id={self.id}, name={self.name!r})"
