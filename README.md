# Project Tracker CLI

A Python command-line tool for managing **users, projects and tasks** for a small development team. Data is saved to a local JSON file, so everything you add is still there next time you run it.

Built for the Moringa School *Summative Lab: Python Project Management CLI Tool*.

## Features

- Create and list users (name + optional email)
- Add projects to a user, list them, search them by keyword, edit them
- Add contributors to a project (many-to-many: users <-> projects)
- Add tasks to projects, assign them to users, mark them complete
- Project progress (% of tasks complete) and overdue highlighting
- Pretty tables in the terminal (via `rich`) and flexible date input (via `python-dateutil`)
- JSON persistence with safe handling of missing or corrupted data files
- Friendly error messages instead of tracebacks; `--help` on every command
- Unit tests with pytest (33 tests, ~90% coverage)

## Project structure

```
project-tracker-cli/
├── main.py              # CLI entry point (argparse subcommands)
├── models/              # Classes: Person -> User, Project, Task, Tracker (service layer)
├── utils/               # storage (JSON I/O), validators, display (rich), errors
├── data/tracker.json    # Local JSON storage (sample data included)
├── tests/               # pytest unit tests
├── Pipfile              # Dependencies (pipenv)
└── requirements.txt     # Dependencies (pip)
```

### Object model

| Relationship | Type |
|---|---|
| User -> Projects | one-to-many (`owner_id`) |
| Project -> Tasks | one-to-many |
| Users <-> Projects | many-to-many (`contributors`) |
| Person -> User | inheritance |

OOP features used: `@property` with setters (validation), class attributes (ID counters), class methods (`from_dict`, `Tracker.load`), `__str__`/`__repr__`, inheritance.

## Setup

Requires **Python 3.10+**.

**With pipenv**
```bash
git clone https://github.com/<your-username>/project-tracker-cli.git
cd project-tracker-cli
pip install pipenv
pipenv install --dev
pipenv shell
```

**Or with pip**
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py --help
python main.py <command> --help
```

| Command | Example |
|---|---|
| add-user | `python main.py add-user --name "Alex" --email alex@example.com` |
| list-users | `python main.py list-users` |
| add-project | `python main.py add-project --user "Alex" --title "CLI Tool" --due 2026-12-31` |
| list-projects | `python main.py list-projects --user "Alex"` |
| search-projects | `python main.py search-projects --keyword "cli"` |
| show-project | `python main.py show-project --project "CLI Tool"` |
| update-project | `python main.py update-project --project "CLI Tool" --due 2027-01-31` |
| add-contributor | `python main.py add-contributor --project "CLI Tool" --user "Wanjiru"` |
| add-task | `python main.py add-task --project "CLI Tool" --title "Implement add-task" --assign "Alex"` |
| list-tasks | `python main.py list-tasks --project "CLI Tool" --status pending` |
| assign-task | `python main.py assign-task --id 2 --user "Wanjiru"` |
| complete-task | `python main.py complete-task --id 1` |

Global options: `--data PATH` (use a different JSON file) and `-v/--verbose` (debug logging).
Names and titles are case-insensitive. Quote values that contain spaces.

## Running the tests

```bash
python -m pytest              # run all tests
python -m pytest --cov=models --cov=utils --cov=main   # with coverage
```

## Known issues / limitations

- Users and project titles must be unique (case-insensitive); there is no rename-user or delete command yet.
- Task assignment stores the user's name, so renaming users is not supported.
- No concurrent-access protection: it is a single-user local tool.
- A corrupted data file is backed up to `tracker.json.bak` and the tool starts fresh.

## Possible future work

Delete commands, due-date reminders, CSV export, task priorities.

## Author

Ryan Otieno, Moringa School
# project-tracker-cli
