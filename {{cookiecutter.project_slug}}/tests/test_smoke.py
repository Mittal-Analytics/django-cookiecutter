import pytest
from django.conf import settings
from django.core.mail import mailers
from django.urls import reverse


@pytest.mark.django_db
def test_generated_project_homepage(client):
    response = client.get(reverse("home"))
    assert response.status_code == 200
    assert b"{{cookiecutter.project_name}}" in response.content


def test_test_database_url_selects_its_backend():
    if settings.TEST_DATABASE_URL:
        scheme = settings.TEST_DATABASE_URL.partition(":")[0]
        expected_engines = {
            "mysql": "django.db.backends.mysql",
            "postgres": "django.db.backends.postgresql",
            "postgresql": "django.db.backends.postgresql",
            "sqlite": "django.db.backends.sqlite3",
        }
        assert settings.DATABASES["default"]["ENGINE"] == expected_engines[scheme]


def test_default_mailer_uses_test_backend():
    assert mailers.default.__class__.__module__ == "django.core.mail.backends.locmem"
