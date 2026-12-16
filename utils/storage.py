"""JSON file persistence: safe loading (missing/corrupt files) and atomic saving."""
import json
import logging
import os
import tempfile
from pathlib import Path

from utils.errors import StorageError

logger = logging.getLogger(__name__)

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "tracker.json"


def empty_data():
    """Return the structure of an empty data file."""
    return {"users": [], "projects": []}


def load_data(path=DEFAULT_PATH):
    """Load tracker data from a JSON file.

    - Missing file  -> returns empty data (first run).
    - Malformed file -> the bad file is backed up to <name>.bak and empty data is returned.
    """
    path = Path(path)
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict) or "users" not in data or "projects" not in data:
            raise ValueError("missing 'users' or 'projects' keys")
        return data
    except FileNotFoundError:
        logger.debug("No data file at %s; starting fresh.", path)
        return empty_data()
    except (json.JSONDecodeError, ValueError) as exc:
        backup = path.with_suffix(path.suffix + ".bak")
        try:
            os.replace(path, backup)
        except OSError as os_exc:
            raise StorageError(f"Data file is corrupt and could not be backed up: {os_exc}")
        logger.warning("Corrupt data file (%s). Backed up to %s.", exc, backup)
        return empty_data()
    except OSError as exc:
        raise StorageError(f"Could not read {path}: {exc}")


def save_data(data, path=DEFAULT_PATH):
    """Write data to disk atomically (write temp file, then replace)."""
    path = Path(path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
        os.replace(tmp, path)
    except OSError as exc:
        raise StorageError(f"Could not save to {path}: {exc}")
