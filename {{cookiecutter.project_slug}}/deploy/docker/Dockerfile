FROM python:{{cookiecutter.python_version}}-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
{% if cookiecutter.database == "mysql" %}
RUN apt-get update \
    && apt-get install --yes --no-install-recommends \
        default-libmysqlclient-dev \
        gcc \
        libmariadb3 \
        pkg-config
{% endif %}
COPY requirements/ requirements/
RUN pip install --no-cache-dir --requirement requirements/requirements.txt
{% if cookiecutter.database == "mysql" %}
RUN apt-get purge --yes --auto-remove default-libmysqlclient-dev gcc pkg-config \
    && rm -rf /var/lib/apt/lists/*
{% endif %}
COPY . .
RUN DJANGO_SECRET_KEY=container-build-only-secret-not-for-runtime \
    DJANGO_ALLOWED_HOSTS=localhost \
{% if cookiecutter.database == "postgres" %}
    DATABASE_URL=postgresql://build:build@127.0.0.1:5432/build \
{% else %}
    DATABASE_URL=mysql://build:build@127.0.0.1:3306/build \
{% endif %}
    python manage.py collectstatic --noinput --settings={{cookiecutter.project_slug}}.settings.production

USER 65532:65532
CMD ["gunicorn", "{{cookiecutter.project_slug}}.wsgi:application", "--config", "gunicorn.conf.py"]
