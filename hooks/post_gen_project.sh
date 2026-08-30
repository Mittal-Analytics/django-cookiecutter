#!/usr/bin/env bash
set -euo pipefail

# Generation must be deterministic and offline-safe. All project assets are
# vendored in this template; this hook performs local cleanup only.
case "{{ cookiecutter.deployment }}" in
  systemd)
    rm -rf deploy/docker
    ;;
  docker)
    rm -rf deploy/systemd
    ;;
  none)
    rm -rf deploy
    ;;
  *)
    printf 'Unsupported deployment option: %s\n' "{{ cookiecutter.deployment }}" >&2
    exit 1
    ;;
esac

printf '\nProject generated without network access.\n'
printf 'Next steps:\n'
printf '  cd %s\n' "{{ cookiecutter.project_slug }}"
printf '  uv venv --python %s .venv\n' "{{ cookiecutter.python_version }}"
printf '  uv pip sync --python .venv/bin/python requirements/requirements-dev.txt\n'
printf '  cp .env.sample .env\n'
printf '  .venv/bin/python manage.py migrate\n'
printf '  .venv/bin/python manage.py check\n'
