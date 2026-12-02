#!/usr/bin/env bash
# Standalone entry point; the full validator shares one Gradle invocation.
# Usage: bash scripts/runtime_launch_check.sh <target> [--build-result <json> --run-id <current-run>]
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$SCRIPT_DIR/gradle_verification.py" runtime "$@"
