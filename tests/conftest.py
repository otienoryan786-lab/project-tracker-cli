"""Shared fixtures: reset ID counters and give every test its own temp data file."""
import pytest

from models import Project, Task, User


@pytest.fixture(autouse=True)
def reset_counters():
    for cls in (User, Project, Task):
        cls.reset_counter()
    yield


@pytest.fixture
def data_file(tmp_path):
    return tmp_path / "tracker.json"


@pytest.fixture
def tracker(data_file):
    from models import Tracker
    return Tracker(data_file)
