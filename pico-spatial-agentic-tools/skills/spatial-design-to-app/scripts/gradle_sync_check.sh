#!/usr/bin/env bash
# Standalone entry point; the full validator shares one Gradle invocation.
# Usage: bash scripts/gradle_sync_check.sh <target>
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$SCRIPT_DIR/gradle_verification.py" sync "$@"
