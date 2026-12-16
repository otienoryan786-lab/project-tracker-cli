import json

import pytest

from main import build_parser, main


def run(data_file, *args):
    return main(["--data", str(data_file), *args])


def test_full_workflow(data_file, capsys):
    assert run(data_file, "add-user", "--name", "Alex", "--email", "a@b.co") == 0
    assert run(data_file, "add-project", "--user", "Alex", "--title", "CLI Tool", "--due", "2030-01-01") == 0
    assert run(data_file, "add-task", "--project", "CLI Tool", "--title", "Implement add-task") == 0
    assert run(data_file, "complete-task", "--id", "1") == 0
    saved = json.loads(data_file.read_text())
    assert saved["projects"][0]["tasks"][0]["status"] == "complete"
    capsys.readouterr()
    assert run(data_file, "list-projects", "--user", "Alex") == 0
    assert "CLI Tool" in capsys.readouterr().out


def test_errors_return_exit_code_1(data_file, capsys):
    assert run(data_file, "add-project", "--user", "Ghost", "--title", "X") == 1
    assert "not found" in capsys.readouterr().out


def test_invalid_email_is_reported(data_file):
    assert run(data_file, "add-user", "--name", "Bad", "--email", "nope") == 1


def test_read_only_commands_do_not_create_file(data_file):
    run(data_file, "list-users")
    assert not data_file.exists()


def test_search_command(data_file, capsys):
    run(data_file, "add-user", "--name", "Alex")
    run(data_file, "add-project", "--user", "Alex", "--title", "Alpha", "--description", "billing system")
    capsys.readouterr()
    run(data_file, "search-projects", "--keyword", "billing")
    assert "Alpha" in capsys.readouterr().out


def test_missing_command_exits():
    with pytest.raises(SystemExit):
        build_parser().parse_args([])
