import pytest

from models import Person, Project, Task, User
from utils.errors import NotFoundError, ValidationError


def test_user_inherits_person():
    assert issubclass(User, Person)


def test_user_ids_increment():
    assert User("A").id == 1
    assert User("B").id == 2


def test_name_cannot_be_empty():
    with pytest.raises(ValidationError):
        User("   ")


def test_invalid_email_rejected():
    with pytest.raises(ValidationError):
        User("Alex", "not-an-email")


def test_valid_email_and_str():
    assert "alex@mail.com" in str(User("Alex", "alex@mail.com"))


def test_task_status_validation_and_complete():
    t = Task("Do it", 1)
    assert t.status == "pending"
    t.mark_complete()
    assert t.is_complete
    with pytest.raises(ValidationError):
        t.status = "bogus"


def test_project_due_date_parsing():
    p = Project("P", 1, due_date="2030-05-01")
    assert p.due_date.year == 2030
    with pytest.raises(ValidationError):
        Project("P2", 1, due_date="not a date")


def test_project_progress_and_get_task():
    p = Project("P", 1)
    t1, t2 = p.add_task(Task("a", p.id)), p.add_task(Task("b", p.id))
    assert p.progress == 0
    t1.mark_complete()
    assert p.progress == 50
    assert p.get_task(t2.id) is t2
    with pytest.raises(NotFoundError):
        p.get_task(999)


def test_overdue():
    assert Project("Old", 1, due_date="2000-01-01").is_overdue
    assert not Project("Future", 1, due_date="2999-01-01").is_overdue


def test_contributors_no_duplicates():
    p = Project("P", 1)
    p.add_contributor("Alex")
    p.add_contributor("alex")
    assert p.contributors == ["Alex"]


def test_round_trip_dict():
    p = Project("P", 1, "desc", "2030-01-01")
    p.add_task(Task("a", p.id, "Alex"))
    clone = Project.from_dict(p.to_dict())
    assert clone.to_dict() == p.to_dict()
