import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from cookiecutter.main import cookiecutter

ROOT = Path(__file__).resolve().parents[1]
BASE_CONTEXT = {
    "project_name": "Smoke Project",
    "project_slug": "smoke_project",
    "python_version": "3.12",
    "database": "postgres",
    "deployment": "systemd",
    "admin_email": "admin@example.com",
    "admin_name": "Admin User",
    "uberspace_login": "legacy-compatible",
    "domain_name": "example.com",
}


def generate(output_dir, **overrides):
    context = {**BASE_CONTEXT, **overrides}
    path = cookiecutter(
        str(ROOT),
        no_input=True,
        extra_context=context,
        output_dir=str(output_dir),
        accept_hooks=True,
    )
    return Path(path)


def run(project, *command):
    environment = {
        **os.environ,
        "PATH": f"{Path(sys.executable).parent}:{os.environ.get('PATH', '')}",
        "PYTHONPATH": str(project),
    }
    return subprocess.run(
        command,
        cwd=project,
        env=environment,
        check=True,
        capture_output=True,
        text=True,
    )


def file_hashes(project):
    return {
        path.relative_to(project).as_posix(): hashlib.sha256(
            path.read_bytes()
        ).hexdigest()
        for path in sorted(project.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    }


@pytest.mark.parametrize(
    ("database", "deployment", "python_version", "expected_engine"),
    [
        ("postgres", "systemd", "3.12", "django.db.backends.postgresql"),
        ("postgres", "none", "3.12", "django.db.backends.postgresql"),
        ("mysql", "docker", "3.12", "django.db.backends.mysql"),
        ("postgres", "docker", "3.13", "django.db.backends.postgresql"),
    ],
)
def test_generation_variants_are_runnable(
    tmp_path,
    database,
    deployment,
    python_version,
    expected_engine,
):
    project = generate(
        tmp_path,
        database=database,
        deployment=deployment,
        python_version=python_version,
    )
    assert not any(
        token in path.read_text(encoding="utf-8", errors="ignore")
        for path in project.rglob("*")
        if path.is_file()
        for token in ("{{cookiecutter", "{% if cookiecutter")
    )
    requirements = (project / "requirements" / "requirements.txt").read_text()
    assert "django==6.1" in requirements
    assert ("psycopg==" in requirements) == (database == "postgres")
    assert ("mysqlclient==" in requirements) == (database == "mysql")
    workflow_text = (project / ".github" / "workflows" / "main.yml").read_text()
    assert f'python-version: "{python_version}"' in workflow_text

    if deployment == "systemd":
        assert (project / "deploy" / "systemd").is_dir()
        assert not (project / "deploy" / "docker").exists()
    elif deployment == "docker":
        docker_dir = project / "deploy" / "docker"
        assert docker_dir.is_dir()
        assert not (project / "deploy" / "systemd").exists()
        compose = yaml.safe_load((docker_dir / "docker-compose.yml").read_text())
        database = compose["services"]["database"]
        assert database["healthcheck"]["test"]
        assert database["volumes"]
        assert compose["volumes"]["database-data"] is None
        assert ".env" in (project / ".dockerignore").read_text().splitlines()
        dockerfile = (docker_dir / "Dockerfile").read_text()
        assert f"FROM python:{python_version}-slim" in dockerfile
        assert "container-build-only-secret-not-for-runtime" in dockerfile
    else:
        assert not (project / "deploy").exists()

    run(project, sys.executable, "-m", "compileall", "-q", "smoke_project", "tests")
    run(
        project,
        sys.executable,
        "manage.py",
        "check",
        "--settings=smoke_project.settings.test",
    )
    run(project, sys.executable, "-m", "pytest", "-q")
    run(project, "ruff", "check", ".", "--exclude", "migrations")
    run(project, "ruff", "format", "--check", ".", "--exclude", "migrations")
    run(project, "djlint", "templates", "--check")
    run(project, sys.executable, "scripts/check_file_sizes.py")

    production = (project / "smoke_project" / "settings" / "production.py").read_text()
    assert expected_engine in production
    workflow = yaml.safe_load(workflow_text)
    assert workflow["jobs"]["checks"]["runs-on"] == "ubuntu-24.04"


def test_generation_is_byte_deterministic(tmp_path):
    first = generate(tmp_path / "first")
    second = generate(tmp_path / "second")
    assert file_hashes(first) == file_hashes(second)


def test_post_generation_hook_has_no_network_commands():
    hook_path = ROOT / "hooks" / "post_gen_project.sh"
    subprocess.run(["bash", "-n", hook_path], check=True)
    hook = hook_path.read_text().lower()
    executable_network_command = re.compile(
        r"^\s*(curl|wget|pip(?:3)?\s+install|uv\s+pip)\b",
        re.MULTILINE,
    )
    assert executable_network_command.search(hook) is None
