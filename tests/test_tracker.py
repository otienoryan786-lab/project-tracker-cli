import pytest

from utils.errors import DuplicateError, NotFoundError, ValidationError


@pytest.fixture
def seeded(tracker):
    tracker.add_user("Alex", "alex@mail.com")
    tracker.add_user("Sam")
    tracker.add_project("Alex", "CLI Tool", "A command line app")
    tracker.add_project("Sam", "Website", "Landing page")
    return tracker


def test_duplicate_user(seeded):
    with pytest.raises(DuplicateError):
        seeded.add_user("alex")


def test_project_needs_existing_user(seeded):
    with pytest.raises(NotFoundError):
        seeded.add_project("Nobody", "X")


def test_duplicate_project(seeded):
    with pytest.raises(DuplicateError):
        seeded.add_project("Sam", "cli tool")


def test_user_projects_one_to_many(seeded):
    seeded.add_project("Alex", "Second")
    assert len(seeded.get_user("Alex").projects) == 2


def test_add_task_assign_adds_contributor(seeded):
    seeded.add_task("Website", "Design", "Alex")
    assert "Alex" in seeded.get_project("Website").contributors
    assert seeded.get_project("Website") in seeded.projects_for_user("Alex")


def test_complete_task_and_twice(seeded):
    task = seeded.add_task("CLI Tool", "Do it")
    seeded.complete_task(task.id)
    assert task.is_complete
    with pytest.raises(ValidationError):
        seeded.complete_task(task.id)


def test_complete_unknown_task(seeded):
    with pytest.raises(NotFoundError):
        seeded.complete_task(42)


def test_assign_task(seeded):
    task = seeded.add_task("CLI Tool", "Do it")
    seeded.assign_task(task.id, "Sam")
    assert task.assigned_to == "Sam"


def test_search(seeded):
    assert [p.title for p in seeded.search_projects("landing")] == ["Website"]
    assert seeded.search_projects("cli", user_name="Sam") == []
    assert len(seeded.search_projects("")) == 2


def test_update_project(seeded):
    seeded.update_project("Website", new_title="Site", due_date="2031-02-03")
    assert seeded.get_project("site").due_date.year == 2031
    with pytest.raises(DuplicateError):
        seeded.update_project("Site", new_title="CLI Tool")
