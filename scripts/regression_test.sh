#!/usr/bin/env bash
set -euo pipefail

uv run python manage.py check
uv run python manage.py test
