"""Person: a base class holding a validated name and email (parent of User)."""
from utils.validators import validate_email, validate_non_empty


class Person:
    """A generic person with a name and an optional email."""

    def __init__(self, name, email=""):
        self.name = name
        self.email = email

    @property
    def name(self):
        """The person's name (cannot be empty)."""
        return self._name

    @name.setter
    def name(self, value):
        self._name = validate_non_empty(value, "Name")

    @property
    def email(self):
        """The person's email (optional, validated)."""
        return self._email

    @email.setter
    def email(self, value):
        self._email = validate_email(value)

    def __str__(self):
        return f"{self.name} <{self.email}>" if self.email else self.name
