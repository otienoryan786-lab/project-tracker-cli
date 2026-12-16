import json

import pytest

from models import Tracker
from utils.errors import StorageError
from utils.storage import load_data, save_data


def test_missing_file_gives_empty_data(data_file):
    assert load_data(data_file) == {"users": [], "projects": []}


def test_save_then_load(data_file):
    save_data({"users": [], "projects": []}, data_file)
    assert load_data(data_file)["users"] == []


def test_corrupt_file_is_backed_up(data_file):
    data_file.write_text("{ not json")
    assert load_data(data_file) == {"users": [], "projects": []}
    assert data_file.with_suffix(".json.bak").exists()


def test_wrong_structure_is_treated_as_corrupt(data_file):
    data_file.write_text(json.dumps({"hello": 1}))
    assert load_data(data_file)["projects"] == []


def test_bad_records_raise_storage_error(data_file):
    data_file.write_text(json.dumps({"users": [{"oops": 1}], "projects": []}))
    with pytest.raises(StorageError):
        Tracker.load(data_file)


def test_tracker_persists_everything(tracker, data_file):
    tracker.add_user("Alex", "alex@mail.com")
    tracker.add_project("Alex", "CLI Tool", "demo", "2030-01-01")
    tracker.add_task("CLI Tool", "Implement add-task", "Alex")
    tracker.save()
    loaded = Tracker.load(data_file)
    assert loaded.get_user("alex").email == "alex@mail.com"
    assert loaded.get_project("cli tool").tasks[0].assigned_to == "Alex"
    assert len(loaded.get_user("Alex").projects) == 1
