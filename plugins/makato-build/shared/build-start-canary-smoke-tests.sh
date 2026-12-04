#!/usr/bin/env bash
# Run behavioral subprocess/environment regressions, not skill-text assertions.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/test_build_start_canary.py" "$@"
