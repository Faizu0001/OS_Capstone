#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
PYTHON="${PYTHON:-python3}"

usage() {
  printf 'Usage: %s [demo|menu|test|--input FILE [--output FILE] [--format text|json]]\n' "$0"
}

case "${1:-demo}" in
  demo)
    exec "$PYTHON" main.py --input config/sample.json
    ;;
  menu)
    exec "$PYTHON" main.py --menu
    ;;
  test)
    exec "$PYTHON" -m unittest discover -s tests -v
    ;;
  --input)
    exec "$PYTHON" main.py "$@"
    ;;
  -h|--help)
    usage
    ;;
  *)
    usage >&2
    exit 2
    ;;
esac
