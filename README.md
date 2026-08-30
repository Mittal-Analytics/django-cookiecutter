# Mittal Analytics Django cookiecutter

A deterministic, PostgreSQL-first Django foundation for small, maintainable
server-rendered applications.

## Defaults

- Python 3.12 (Python 3.13 is also offered)
- Django 6.1
- PostgreSQL 16 (MySQL remains available for existing teams)
- django-environ, Gunicorn, and WhiteNoise
- pytest/pytest-django, Ruff, djLint, and pre-commit
- systemd deployment example (Docker or no deployment files are optional)

## Generate a project

```bash
uv tool install cookiecutter
cookiecutter https://github.com/Mittal-Analytics/django-cookiecutter
```

Generation is offline-safe after the template is present locally. The post-generation
hook never calls `curl`, `wget`, package installers, or other network commands. It only
removes deployment files that were not selected and prints deterministic next steps.

To generate from an existing checkout without network access:

```bash
cookiecutter --no-input . project_name="Example" project_slug="example"
```

## Development

```bash
uv venv --python 3.12 .venv
uv pip sync --python .venv/bin/python requirements.txt
.venv/bin/pytest
.venv/bin/ruff check .
```

Generation smoke tests render Python 3.12 and 3.13 projects across PostgreSQL,
MySQL, systemd, Docker, and deployment-free variants. They run Django checks, verify
deterministic output, and ensure no unresolved Jinja expressions remain.

## Clean-code boundaries

Generated projects keep settings split by environment, use explicit domain modules,
and include a hard 500-line source-file guard. Prefer files below 250 lines, review
files over 350 lines, expose small public service surfaces, and avoid catch-all helper
modules or speculative framework layers.

Existing projects can continue selecting MySQL. Legacy Uberspace/uWSGI automation is
not generated because it conflicts with the Gunicorn-first runtime; teams that still
need it should retain their existing deployment files during an update. The old
destructive `fetch_updates.sh` workflow is intentionally retired; update generated
projects through reviewed branches or Cookiecutter replay instead.
