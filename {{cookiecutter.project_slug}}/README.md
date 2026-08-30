# {{cookiecutter.project_name}}

Generated from the Mittal Analytics Django foundation with Python
{{cookiecutter.python_version}}, Django 6.1, {{cookiecutter.database}}, and
{{cookiecutter.deployment}} deployment files.

## Setup

```bash
uv venv --python {{cookiecutter.python_version}} .venv
uv pip sync --python .venv/bin/python requirements/requirements-dev.txt
cp .env.sample .env
```

Create the selected database and update `DATABASE_URL` in `.env`.
PostgreSQL 16 is the default and recommended option:

```sql
CREATE ROLE {{cookiecutter.project_slug}} LOGIN PASSWORD 'change-me' CREATEDB;
CREATE DATABASE {{cookiecutter.project_slug}} OWNER {{cookiecutter.project_slug}};
```

Then initialize and run the project:

```bash
.venv/bin/python manage.py migrate
.venv/bin/python manage.py check
.venv/bin/python manage.py runserver
```

## Quality gates

```bash
ruff check .
ruff format --check .
djlint templates --check
python scripts/check_file_sizes.py
python manage.py makemigrations --check --dry-run
pytest
```

CI tests against the selected database service. SQLite is used only when the
isolated test settings have no `TEST_DATABASE_URL`.

## Deployment

{% if cookiecutter.deployment == "systemd" %}Adapt the example unit in `deploy/systemd/`; it is never installed automatically.
{% elif cookiecutter.deployment == "docker" %}Use the files in `deploy/docker/` after replacing development credentials. Apply migrations explicitly with `docker compose -f deploy/docker/docker-compose.yml run --rm web python manage.py migrate` before starting the web service.
{% else %}No deployment files were generated.
{% endif %}
Before starting any service, set a production secret and database URL, then run:

```bash
python manage.py check --deploy --settings={{cookiecutter.project_slug}}.settings.production
python manage.py migrate --check --settings={{cookiecutter.project_slug}}.settings.production
python manage.py collectstatic --noinput --settings={{cookiecutter.project_slug}}.settings.production
```
