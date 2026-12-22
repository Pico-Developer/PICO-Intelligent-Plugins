#!/usr/bin/env python3
"""Atomically finalize .pico-cli/config.json after successful initialization."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path
from typing import Any

from environment import check_environment

REQUIRED_BOOTSTRAP_PACKAGES = (
    "com.unity.ai.assistant",
    "com.bytedance.pico.mcp-extensions",
    "com.bytedance.pico.xr",
    "com.bytedance.pico.spatialadapter",
    "com.plattar.unitygltf",
)


def verify_bootstrap_dependencies(project_root: Path, expected_assistant: str) -> None:
    manifest_path = project_root / "Packages/manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    dependencies = manifest.get("dependencies") if isinstance(manifest, dict) else None
    if not isinstance(dependencies, dict):
        raise ValueError(f"{manifest_path} must contain a dependencies object")
    missing = [
        package
        for package in REQUIRED_BOOTSTRAP_PACKAGES
        if not isinstance(dependencies.get(package), str) or not dependencies[package].strip()
    ]
    if missing:
        raise ValueError("Missing required bootstrap dependencies: " + ", ".join(missing))
    if not expected_assistant.strip():
        raise ValueError("Capture the expected AI Assistant version before bootstrap changes")
    actual = dependencies["com.unity.ai.assistant"]
    if actual != expected_assistant:
        raise ValueError("AI Assistant dependency changed: com.unity.ai.assistant")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--project-name", required=True)
    parser.add_argument("--mode", required=True, choices=("picoxr", "openxr", "picospatial"))
    parser.add_argument("--unity-version", required=True)
    parser.add_argument("--device", action="append", dest="devices", required=True)
    parser.add_argument("--business-type", required=True, choices=("toB", "toC"))
    parser.add_argument("--editor-open-verified", action="store_true")
    parser.add_argument("--expected-ai-assistant-version", required=True)
    return parser.parse_args()


def read_existing_config(config_path: Path) -> dict[str, Any]:
    if not config_path.exists():
        return {}

    with config_path.open(encoding="utf-8") as config_file:
        config = json.load(config_file)

    if not isinstance(config, dict):
        raise ValueError(f"{config_path} must contain a JSON object")

    return config


def write_atomic(config_path: Path, config: dict[str, Any]) -> None:
    config_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=config_path.parent,
            prefix=f".{config_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            json.dump(config, temp_file, ensure_ascii=False, indent=2)
            temp_file.write("\n")
            temp_file.flush()
            os.fsync(temp_file.fileno())
            temp_path = Path(temp_file.name)
        os.replace(temp_path, config_path)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


def main() -> None:
    args = parse_args()
    if not args.editor_open_verified:
        raise ValueError("Verify the target Editor opened past terms/license blockers first")
    environment = check_environment(args.unity_version)
    if not environment["ready_to_open"]:
        raise ValueError(
            "Unity terms and valid Editor license must be reverified before completion"
        )
    project_root = args.project_root.resolve()
    config_path = project_root / ".pico-cli" / "config.json"
    config = read_existing_config(config_path)
    config.pop("sdk", None)
    config.update(
        {
            "project_name": args.project_name,
            "mode": args.mode,
            "unity_version": args.unity_version,
            "platform": "android",
            "devices": args.devices,
            "business_type": args.business_type,
            "pico_unity_init_completed": True,
        }
    )
    verify_bootstrap_dependencies(project_root, args.expected_ai_assistant_version)
    write_atomic(config_path, config)
    print(config_path)


if __name__ == "__main__":
    main()
