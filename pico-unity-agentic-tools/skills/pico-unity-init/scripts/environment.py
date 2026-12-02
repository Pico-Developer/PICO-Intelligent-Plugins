#!/usr/bin/env python3
"""Probe Unity initialization prerequisites and reconcile a browser sign-in."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def resolve_unity() -> str:
    path = shutil.which("unity")
    if path:
        return path
    executable = "unity.exe" if sys.platform == "win32" else "unity"
    roots = []
    if os.environ.get("UNITY_CLI_HOME"):
        roots.append(Path(os.environ["UNITY_CLI_HOME"]))
    if sys.platform == "win32" and os.environ.get("LOCALAPPDATA"):
        roots.append(Path(os.environ["LOCALAPPDATA"]) / "Unity")
    roots.append(Path.home() / ".unity")
    for root in roots:
        candidate = root / "bin" / executable
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return "unity"


def query(args: list[str]) -> dict[str, Any]:
    try:
        result = subprocess.run(
            [resolve_unity(), *args, "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        payload = json.loads(result.stdout)
        if not isinstance(payload, dict):
            raise ValueError("Expected a JSON object")
        errors = payload.get("errors", [])
        if not isinstance(errors, list) or any(not isinstance(error, dict) for error in errors):
            raise ValueError("Invalid errors array")
        return {
            "exit_code": result.returncode,
            "success": payload.get("success") is True,
            "data": payload.get("data"),
            "error_codes": [error.get("code", "UNKNOWN") for error in errors],
        }
    except (OSError, subprocess.TimeoutExpired, ValueError) as error:
        # Do not forward raw CLI output: it can contain account/credential data.
        return {"error_codes": [type(error).__name__], "success": False}


def boolean_state(result: dict[str, Any], field: str) -> bool | None:
    data = result.get("data")
    value = data.get(field) if isinstance(data, dict) else None
    if (
        result.get("success") is True
        and result.get("exit_code") == 0
        and not result.get("error_codes")
        and isinstance(value, bool)
    ):
        return value
    # Unity uses structured errors for missing sessions and inactive licenses.
    # Network, storage and malformed-output failures remain unknown.
    codes = result.get("error_codes", [])
    if (
        field == "loggedIn"
        and result.get("success") is False
        and result.get("exit_code") == 3
        and codes
        and set(codes) <= {"NOT_SIGNED_IN", "SESSION_EXPIRED"}
        and value is not True
    ):
        return False
    if (
        field == "active"
        and result.get("success") is False
        and result.get("exit_code") == 4
        and codes
        and set(codes) == {"LICENSE_NOT_ACTIVE"}
        and value is False
    ):
        return False
    return None


def terms_state(result: dict[str, Any], version: str) -> bool | None:
    if (
        result.get("success") is not True
        or result.get("exit_code") != 0
        or result.get("error_codes")
    ):
        return None
    data = result.get("data")
    if not isinstance(data, dict) or data.get("partial") is not False:
        return None
    items = data.get("items")
    if not isinstance(items, list):
        return None
    selected = [item for item in items if isinstance(item, dict) and item.get("version") == version]
    if not selected:
        return None
    states = []
    for item in selected:
        if item.get("status") == "no-terms-file":
            states.append(True)
        elif isinstance(item.get("accepted"), bool):
            states.append(item["accepted"])
        else:
            return None
    return all(states)


def find_hub() -> str | None:
    for name in ("Unity Hub", "unityhub"):
        path = shutil.which(name)
        if path:
            return path
    candidates = []
    if sys.platform == "win32":
        for variable in ("ProgramFiles", "ProgramFiles(x86)"):
            if os.environ.get(variable):
                candidates.append(Path(os.environ[variable]) / "Unity Hub" / "Unity Hub.exe")
        if os.environ.get("LOCALAPPDATA"):
            candidates.append(
                Path(os.environ["LOCALAPPDATA"]) / "Programs" / "Unity Hub" / "Unity Hub.exe"
            )
    elif sys.platform == "darwin":
        candidates = [
            Path(root) / "Unity Hub.app/Contents/MacOS/Unity Hub"
            for root in ("/Applications", str(Path.home() / "Applications"))
        ]
    else:
        candidates = [Path("/opt/unityhub/unityhub")]
    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    return None


def check_environment(version: str) -> dict[str, Any]:
    auth = query(["auth", "status"])
    terms = query(["terms", "status", version])
    license_result = query(["license", "status"])
    signed_in = boolean_state(auth, "loggedIn")
    accepted = terms_state(terms, version)
    active = boolean_state(license_result, "active")
    hub = find_hub()
    # A valid serial/offline/floating license does not require browser sign-in.
    ready = accepted is True and active is True
    return {
        "unity_version": version,
        "cli_path": resolve_unity(),
        "hub_path": hub,
        "hub_detected": hub is not None,
        "logged_in": signed_in,
        "terms_accepted": accepted,
        "license_active": active,
        "ready_to_open": ready,
        "checks": {
            name: {key: value for key, value in result.items() if key != "data"}
            for name, result in (("auth", auth), ("terms", terms), ("license", license_result))
        },
    }


def login() -> dict[str, Any]:
    before = query(["auth", "status"])
    state = boolean_state(before, "loggedIn")
    if state is not False:
        return {
            "status": "signed_in" if state is True else "query_error",
            "login_started": False,
            "auth": {key: value for key, value in before.items() if key != "data"},
        }
    print("Waiting for Unity browser authorization; keep this process running.", file=sys.stderr)
    # Native progress remains visible on stderr; only our final result uses stdout.
    # No subprocess timeout: a Host wait yield is not a Unity session expiry.
    try:
        result = subprocess.run(
            [resolve_unity(), "auth", "login", "--json"], stdout=sys.stderr, stderr=sys.stderr
        )
    except OSError as error:
        return {"status": "process_error", "error_code": type(error).__name__}
    if result.returncode < 0 or result.returncode == 130:
        return {"status": "cancelled", "login_exit_code": result.returncode}
    after = query(["auth", "status"])
    state = boolean_state(after, "loggedIn")
    return {
        "status": (
            "signed_in" if state is True else "signed_out" if state is False else "query_error"
        ),
        "login_started": True,
        "login_exit_code": result.returncode,
        "auth": {key: value for key, value in after.items() if key != "data"},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check")
    check.add_argument("--unity-version", required=True)
    commands.add_parser("login")
    args = parser.parse_args()
    try:
        report = check_environment(args.unity_version) if args.command == "check" else login()
    except KeyboardInterrupt:
        print(json.dumps({"status": "cancelled"}))
        return 130
    print(json.dumps(report, ensure_ascii=False))
    if args.command == "check":
        return 0 if report["ready_to_open"] else 1
    if report["status"] == "cancelled":
        return 130
    return 0 if report["status"] == "signed_in" else 1


if __name__ == "__main__":
    sys.exit(main())
