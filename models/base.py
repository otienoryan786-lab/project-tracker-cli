"""Shared base class giving each entity an auto-incrementing ID (class attribute counter)."""


class Entity:
    """Base for objects with a unique integer ID.

    Each subclass keeps its own counter in `_next_id`. When loading from a file we pass
    the saved ID in, and the counter jumps ahead so new IDs never collide.
    """

    _next_id = 1

    @classmethod
    def _assign_id(cls, explicit=None):
        """Return `explicit` (when loading) or the next free ID, and advance the counter."""
        value = cls._next_id if explicit is None else explicit
        cls._next_id = max(cls._next_id, value + 1)
        return value

    @classmethod
    def reset_counter(cls):
        """Reset the ID counter (used by tests)."""
        cls._next_id = 1
