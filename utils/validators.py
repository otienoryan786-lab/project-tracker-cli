"""Input validation helpers shared by the models and the CLI."""
import re
from datetime import date

from dateutil import parser as date_parser

from utils.errors import ValidationError

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_non_empty(value, field="value"):
    """Return the stripped string, or raise ValidationError if it is empty."""
    if value is None or not str(value).strip():
        raise ValidationError(f"{field} cannot be empty.")
    return str(value).strip()


def validate_email(email):
    """Return a cleaned email. An empty email is allowed (it is optional)."""
    email = (email or "").strip()
    if email and not EMAIL_RE.match(email):
        raise ValidationError(f"'{email}' is not a valid email address.")
    return email


def parse_due_date(text):
    """Parse a human-friendly date string (e.g. 2026-12-31, '31 Dec 2026') into a date."""
    try:
        return date_parser.parse(str(text).strip()).date()
    except (ValueError, OverflowError, TypeError):
        raise ValidationError(
            f"Could not understand the date '{text}'. Try the format YYYY-MM-DD."
        )
