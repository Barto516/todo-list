# TODO list

[![CI](https://github.com/Barto516/todo-list/actions/workflows/ci.yml/badge.svg?branch=dev)](https://github.com/Barto516/todo-list/actions/workflows/ci.yml)

A simple Django application for planning tasks and grouping them with tags.

## Features

- Task list ordered from not done to done and from newest to oldest
- Optional deadline and any number of tags for each task
- "Complete" and "Undo" buttons that change the task status
- Pages for adding, updating and deleting tasks and tags
- Sidebar with links to the home page and the tag list on every page

## Technologies

Python 3.14, Django 6.1, SQLite, Bootstrap 5, django-crispy-forms

## Installation

You need Python 3.12 or newer (developed and tested on 3.14).

1. Clone the repository and open its folder:

   ```bash
   git clone https://github.com/Barto516/todo-list.git
   cd todo-list
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

   On Windows use `python -m venv venv` and `venv\Scripts\activate`.

3. Install the requirements:

   ```bash
   pip install -r requirements.txt
   ```

4. Create the `.env` file from the sample (`copy` instead of `cp` on Windows):

   ```bash
   cp .env.sample .env
   ```

   Generate a secret key and paste it into `.env` as `DJANGO_SECRET_KEY`:

   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(50))"
   ```

5. Create the database and start the server:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

6. Open <http://127.0.0.1:8000/>.

The application has no user accounts, so anyone who can open it can change the
tasks. Run it only on your own computer.

## Tests

```bash
python manage.py test
flake8
```
