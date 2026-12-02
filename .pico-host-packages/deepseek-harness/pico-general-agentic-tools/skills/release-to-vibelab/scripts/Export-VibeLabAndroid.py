#!/usr/bin/env python3
"""Export any Unity project as a validated VibeLab Android Gradle repository."""

from __future__ import annotations

import argparse
import contextlib
import uuid
import datetime as dt
import hashlib
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any
from collections.abc import Sequence


MIN_FREE_BYTES = 15 * 1024 * 1024 * 1024
FORBIDDEN_SUFFIXES = {".apk", ".aab", ".keystore", ".jks"}


def fail(message: str) -> None:
    raise RuntimeError(message)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_path(value: str, *, must_exist: bool = False) -> Path:
    path = Path(value).expanduser().resolve(strict=must_exist)
    return path


def read_unity_version(project: Path) -> str:
    version_file = project / "ProjectSettings" / "ProjectVersion.txt"
    if not version_file.is_file():
        fail(f"Unity version file is missing: {version_file}")
    match = re.search(
        r"^m_EditorVersion:\s*(\S+)\s*$",
        version_file.read_text(encoding="utf-8-sig"),
        re.MULTILINE,
    )
    if not match:
        fail(f"Cannot read m_EditorVersion from {version_file}")
    version = match.group(1)
    parsed = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)([abfp])(\d+)", version)
    if not parsed or int(parsed.group(1)) < 6000:
        fail("VibeLab requires Unity 6 (6000.x) or newer.")
    if parsed.group(1, 2) == ("6000", "0") and (
        int(parsed.group(3)) < 38 or (int(parsed.group(3)) == 38 and parsed.group(4) in {"a", "b"})
    ):
        fail("Unity 6000.0 requires 6000.0.38f1 or newer.")
    return version


def resolve_unity_editor(requested: str | None, unity_version: str, host: str) -> Path:
    candidates: list[Path] = []
    if requested:
        candidates.append(normalize_path(requested))
    if host == "Windows":
        candidates.extend(
            [
                Path(
                    rf"C:\Program Files\Unity\Hub\Editor\{unity_version}"
                    r"\Editor\Unity.exe"
                ),
                Path(
                    rf"C:\Program Files\Unity Hub\Editor\{unity_version}"
                    r"\Editor\Unity.exe"
                ),
            ]
        )
    else:
        candidates.extend(
            [
                Path(
                    f"/Applications/Unity/Hub/Editor/{unity_version}/Unity.app/Contents/MacOS/Unity"
                ),
                Path.home()
                / "Applications"
                / "Unity"
                / "Hub"
                / "Editor"
                / unity_version
                / "Unity.app"
                / "Contents"
                / "MacOS"
                / "Unity",
            ]
        )
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    fail(f"Unity {unity_version} was not found on {host}. Pass --unity-editor-path.")


def android_player_root(editor: Path, host: str) -> Path:
    if host == "Windows":
        return editor.parent / "Data" / "PlaybackEngines" / "AndroidPlayer"
    # Hub installs AndroidPlayer beside Unity.app, not under its Contents directory.
    return editor.parents[3] / "PlaybackEngines" / "AndroidPlayer"


def version_key(value: str) -> tuple[int, ...]:
    parts = re.findall(r"\d+", value)
    return tuple(int(part) for part in parts)


def find_build_tool(sdk: Path, name: str) -> Path:
    candidates = [
        directory / name
        for directory in (sdk / "build-tools").iterdir()
        if directory.is_dir() and (directory / name).is_file()
    ]
    if not candidates:
        fail(f"Android build tool '{name}' was not found under {sdk}.")
    return max(candidates, key=lambda path: version_key(path.parent.name))


def find_gradle_launcher(android_root: Path) -> Path:
    candidates = list((android_root / "Tools" / "gradle" / "lib").glob("gradle-launcher-*.jar"))
    if not candidates:
        fail(f"Gradle launcher was not found under {android_root}.")
    return max(candidates, key=lambda path: version_key(path.name))


def run_logged(
    executable: Path,
    arguments: Sequence[str],
    log_path: Path,
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    completed = subprocess.run(
        [str(executable), *map(str, arguments)],
        cwd=str(cwd) if cwd else None,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    log_path.write_text(completed.stdout or "", encoding="utf-8")
    if completed.returncode != 0:
        tail = "\n".join((completed.stdout or "").splitlines()[-80:])
        fail(f"Command failed with exit code {completed.returncode}: {executable}\n{tail}")


def open_unity_processes(project: Path, host: str) -> list[dict[str, Any]]:
    normalized = str(project).replace("\\", "/")
    if host == "Windows":
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell:
            return []
        command = (
            "Get-CimInstance Win32_Process -Filter \"Name = 'Unity.exe'\" | "
            "Select-Object ProcessId,CommandLine | ConvertTo-Json -Compress"
        )
        completed = subprocess.run(
            [shell, "-NoProfile", "-Command", command],
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            check=False,
        )
        if completed.returncode != 0 or not completed.stdout.strip():
            return []
        parsed = json.loads(completed.stdout)
        records = parsed if isinstance(parsed, list) else [parsed]
        return [
            record
            for record in records
            if normalized.lower() in str(record.get("CommandLine") or "").replace("\\", "/").lower()
        ]

    completed = subprocess.run(
        ["/bin/ps", "-axo", "pid=,command="],
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )
    matches: list[dict[str, Any]] = []
    for line in completed.stdout.splitlines():
        match = re.match(r"\s*(\d+)\s+(.+)", line)
        if not match:
            continue
        command_line = match.group(2)
        if "/Unity.app/Contents/MacOS/Unity" in command_line and normalized in command_line.replace(
            "\\", "/"
        ):
            matches.append({"ProcessId": int(match.group(1)), "CommandLine": command_line})
    return matches


def gradle_properties(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith(("#", "!")) or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def jvm_option_keys(source: str) -> set[str]:
    """Scan option keys without applying shell escapes or rewriting JVM input."""
    keys: set[str] = set()
    token: list[str] = []
    quote = ""
    for character in source:
        if quote:
            if character == quote:
                quote = ""
            else:
                token.append(character)
        elif character in "\"'":
            quote = character
        elif character.isspace():
            if token:
                keys.add("".join(token).split("=", 1)[0])
                token.clear()
        else:
            # JVM environment option parsing retains literal path backslashes.
            token.append(character)
    if token:
        keys.add("".join(token).split("=", 1)[0])
    # This is a property guard, not an option validator: leave unrelated input
    # unchanged for the JVM to validate (including malformed unrelated options).
    return keys


def reject_external_skip_property(validator: Any) -> None:
    # The exporter owns the CLI args (and never adds -PskipIl2CppBuild), but Gradle
    # also inherits project properties from environment/JVM options and user home.
    if "ORG_GRADLE_PROJECT_skipIl2CppBuild" in os.environ:
        fail("skipIl2CppBuild must never be configured in the Gradle environment.")
    for name in (
        "GRADLE_OPTS",
        "JAVA_OPTS",
        "JAVA_TOOL_OPTIONS",
        "_JAVA_OPTIONS",
        "JDK_JAVA_OPTIONS",
    ):
        if "-Dorg.gradle.project.skipIl2CppBuild" in jvm_option_keys(os.environ.get(name, "")):
            fail(f"skipIl2CppBuild must never be configured in {name}.")
    home_value = os.environ.get("GRADLE_USER_HOME")
    home = Path(home_value).expanduser() if home_value else Path.home() / ".gradle"
    path = home / "gradle.properties"
    if path.is_file() and validator.declares_skip_property(path.read_text(encoding="utf-8-sig")):
        fail("skipIl2CppBuild must never be configured in user Gradle properties.")


def set_gradle_property(path: Path, name: str, value: str) -> None:
    text = path.read_text(encoding="utf-8-sig")
    pattern = re.compile(rf"^(\s*{re.escape(name)}\s*=).*$", re.MULTILINE)
    if pattern.search(text):
        text = pattern.sub(lambda match: match.group(1) + value, text, count=1)
    else:
        text = text.rstrip() + f"\n{name}={value}\n"
    path.write_text(text, encoding="utf-8")


def validate_source_project(project: Path) -> dict[str, Any]:
    settings_path = project / "ProjectSettings" / "ProjectSettings.asset"
    settings = settings_path.read_text(encoding="utf-8-sig")

    def required(pattern: str, message: str, flags: int = re.MULTILINE) -> re.Match[str]:
        match = re.search(pattern, settings, flags)
        if not match:
            fail(message)
        return match

    application_id = (
        required(
            r"^\s*applicationIdentifier:\s*\r?\n\s+Android:\s*([^\r\n]+)",
            "Android application identifier is missing.",
        )
        .group(1)
        .strip()
    )
    if re.search(r"com\.(?:DefaultCompany|UnityTechnologies)\b|template", application_id, re.I):
        fail("Set a formal, non-template Android package name before exporting.")
    min_sdk = int(
        required(
            r"^\s*AndroidMinSdkVersion:\s*(\d+)\s*$",
            "Android minimum SDK is missing.",
        ).group(1)
    )
    target_sdk = int(
        required(
            r"^\s*AndroidTargetSdkVersion:\s*(\d+)\s*$",
            "Android target SDK is missing.",
        ).group(1)
    )
    if target_sdk not in {0, 35, 36}:
        fail("Android target SDK must be Automatic, 35, or 36.")
    architecture = required(
        r"^\s*AndroidTargetArchitectures:\s*(\d+)\s*$",
        "Android target architectures are missing.",
    ).group(1)
    if architecture != "2":
        fail("Android target architectures must be ARM64 only.")
    custom_keystore = required(
        r"^\s*androidUseCustomKeystore:\s*(\d+)\s*$",
        "Android custom keystore setting is missing.",
    ).group(1)
    if custom_keystore != "0":
        fail("Custom Android keystore must be disabled.")
    backend = required(
        r"^\s*scriptingBackend:\s*\r?\n\s+Android:\s*(\d+)\s*$",
        "Android scripting backend is missing.",
        re.MULTILINE,
    ).group(1)
    if backend != "1":
        fail("Android scripting backend must be IL2CPP.")

    build_settings = (project / "ProjectSettings" / "EditorBuildSettings.asset").read_text(
        encoding="utf-8-sig"
    )
    enabled_scenes = len(re.findall(r"^\s*-\s*enabled:\s*1\s*$", build_settings, re.MULTILINE))
    if enabled_scenes == 0:
        fail("No enabled build scenes were found.")

    return {
        "application_id": application_id,
        "min_sdk": min_sdk,
        "target_sdk": target_sdk,
        "enabled_scenes": enabled_scenes,
    }


def update_unity_library_gradle(path: Path) -> None:
    text = path.read_text(encoding="utf-8-sig")
    pattern = re.compile(
        r"^([ \t]*)jni\.srcDirs[ \t]*=[ \t]*\[[^\r\n]*Il2CppOutputProject[^\r\n]*\][ \t]*$",
        re.MULTILINE,
    )
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        fail(f"Expected one Il2CppOutputProject jni.srcDirs declaration in {path}")
    text = pattern.sub(lambda match: match.group(1) + "jni.srcDirs = []", text, count=1)
    disable = "tasks.named('buildIl2Cpp').configure { enabled = false }"
    text += ("" if text.endswith("\n") else "\n") + f"\n{disable}\n"
    path.write_text(text, encoding="utf-8")


def unique_release_apk(stage: Path) -> Path:
    outputs = stage / "launcher" / "build" / "outputs" / "apk"
    apks = []
    for metadata in outputs.rglob("output-metadata.json"):
        data = json.loads(metadata.read_text(encoding="utf-8"))
        if not str(data.get("variantName", "")).lower().endswith("release"):
            continue
        for element in data.get("elements", []):
            apk = metadata.parent / element.get("outputFile", "")
            if (
                not apk.is_file()
                or apk.suffix.lower() != ".apk"
                or apk.resolve().parent != metadata.parent.resolve()
            ):
                fail("Release metadata must identify an existing launcher APK")
            if element.get("filters"):
                fail("Unity launcher must produce a complete APK, not split APKs")
            apks.append(apk)
    for apk in outputs.rglob("*.apk"):
        if (apk.parent / "output-metadata.json").exists():
            continue
        if any(part.lower().endswith("release") for part in apk.relative_to(outputs).parts[:-1]):
            apks.append(apk)
    if len(apks) != 1:
        fail("Unity launcher must produce exactly one release APK")
    return apks[0]


def copy_tree(source: Path, destination: Path) -> None:
    shutil.copytree(
        source,
        destination,
        dirs_exist_ok=True,
        symlinks=True,
        copy_function=shutil.copy2,
    )


@contextlib.contextmanager
def swap_lock(target: Path):
    """Serialize journal recovery and renames; OS locks are released after a crash."""
    key = hashlib.sha256(str(target).encode()).hexdigest()[:16]
    path = target.parent / f".vibelab-swap-lock-{key}"
    with path.open("a+b") as stream:
        stream.seek(0)
        if not stream.read(1):
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            fail("Another export owns the target directory swap")
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == "nt":
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def write_swap_journal(path: Path, data: dict[str, Any], phase: str) -> None:
    data["phase"] = phase
    data["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat()  # noqa: UP017 - Python 3.9+
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def git_index_lock_path(root: Path) -> Path | None:
    if not (root / ".git").exists():
        return None
    result = subprocess.run(
        [
            "git",
            "--no-replace-objects",
            "-C",
            str(root),
            "rev-parse",
            "--path-format=absolute",
            "--git-path",
            "index.lock",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode or not result.stdout.strip():
        fail("Cannot locate the target Git index lock; original Git metadata retained")
    return Path(result.stdout.strip()).resolve()


def release_owned_git_lock(paths: Sequence[Path], identity: str) -> None:
    marker = ("vibelab-swap:" + identity + "\n").encode("ascii")
    for path in paths:
        if path.is_file() and path.read_bytes() == marker:
            path.unlink()


@contextlib.contextmanager
def git_index_transaction(target: Path, staging: Path, old: Path, identity: str):
    path = git_index_lock_path(target)
    if path is None:
        yield
        return
    marker = ("vibelab-swap:" + identity + "\n").encode("ascii")
    try:
        with path.open("xb") as stream:
            stream.write(marker)
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        fail("Git is writing the target index; retain the original target and retry later")
    # Close the file before directory renames so Windows can move the same metadata.
    candidates = [path]
    if path.is_relative_to(target):
        relative = path.relative_to(target)
        candidates.extend(root / relative for root in (staging, old))
    try:
        yield
    finally:
        release_owned_git_lock(candidates, identity)


def recover_swap(target: Path) -> None:
    """Apply official Appendix B only to a matching target and unambiguous path state."""
    matches = []
    for journal in target.parent.glob(".vibelab-swap-*.json"):
        try:
            data = json.loads(journal.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            fail("Unreadable swap journal; inspect it before another export")
        if not isinstance(data, dict):
            fail("Malformed swap journal; manual recovery is required")
        if data.get("original_path") == str(target):
            matches.append((journal, data))
    if len(matches) > 1:
        fail("Multiple swap journals match this target; manual recovery is required")
    if not matches:
        orphan_old = target.with_name(target.name + ".vibelab-old")
        orphan_staging = target.with_name(target.name + ".vibelab-staging")
        if orphan_old.exists() or orphan_old.is_symlink():
            fail("Old target exists without a swap journal; manual recovery is required")
        if orphan_staging.exists() or orphan_staging.is_symlink():
            fail("Staging exists without an ownership journal; retain it for manual recovery")
    for journal, data in matches:
        if set(data) != {
            "uuid",
            "original_path",
            "staging_path",
            "old_path",
            "phase",
            "updated_at",
        }:
            fail("Swap journal fields do not match Appendix B")
        try:
            identity = str(uuid.UUID(data["uuid"]))
        except (ValueError, TypeError, AttributeError):
            fail("Invalid swap journal identity; manual recovery is required")
        staging = Path(data["staging_path"])
        old = Path(data["old_path"])
        allowed = {
            (
                str(target.with_name(target.name + ".vibelab-staging")),
                str(target.with_name(target.name + ".vibelab-old")),
            ),
            (
                str(target.parent / f"{target.name}.{identity}.vibelab-staging"),
                str(target.parent / f"{target.name}.{identity}.vibelab-old"),
            ),
        }
        if (
            journal.name != f".vibelab-swap-{identity}.json"
            or (str(staging), str(old)) not in allowed
            or any(
                path.is_symlink() or (path.exists() and not path.is_dir())
                for path in (target, staging, old)
            )
        ):
            fail("Unsafe swap journal paths; manual recovery is required")
        state = tuple(path.is_dir() for path in (target, staging, old))
        if data.get("phase") == "prepared" and state in {
            (True, True, False),
            (True, False, False),
        }:
            if staging.exists():
                shutil.rmtree(staging)
        elif data.get("phase") == "original_moved" and state == (False, True, True):
            if (staging / ".git").exists():
                if (old / ".git").exists():
                    fail("Multiple Git metadata copies; retain both for manual recovery")
                (staging / ".git").rename(old / ".git")
            old.rename(target)
            shutil.rmtree(staging)
        elif data.get("phase") == "staging_promoted" and state in {
            (True, False, True),
            (True, False, False),
        }:
            if old.exists():
                if (old / ".git").exists():
                    fail("Old target still owns Git metadata; retain it for manual recovery")
                shutil.rmtree(old)
        else:
            fail(f"Ambiguous swap state {state}; retain all paths and journal for manual recovery")
        lock_path = git_index_lock_path(target)
        if lock_path is not None:
            release_owned_git_lock([lock_path], identity)
        journal.unlink()


def sync_target(stage: Path, target: Path) -> None:
    with swap_lock(target):
        recover_swap(target)
        identity = str(uuid.uuid4())
        staging = target.parent / f"{target.name}.{identity}.vibelab-staging"
        old = target.parent / f"{target.name}.{identity}.vibelab-old"
        journal = target.parent / f".vibelab-swap-{identity}.json"
        staging.mkdir()
        data = {
            "uuid": identity,
            "original_path": str(target),
            "staging_path": str(staging),
            "old_path": str(old),
        }
        write_swap_journal(journal, data, "prepared")
        copy_tree(stage, staging)
        if staging.stat().st_dev != target.stat().st_dev:
            fail("Swap staging and target must share one filesystem; original target retained")
        if (staging / ".git").exists():
            fail("Validated staging must not contain replacement Git metadata")
        if file_inventory(stage) != file_inventory(staging, exclude_git=True):
            fail("Swap staging differs from validated inputs; original target retained")
        with git_index_transaction(target, staging, old, identity):
            target.rename(old)
            write_swap_journal(journal, data, "original_moved")
            if (old / ".git").exists():
                (old / ".git").rename(staging / ".git")
            staging.rename(target)
            if file_inventory(stage) != file_inventory(target, exclude_git=True):
                fail("Promoted target differs from staging; retain old target and journal")
            write_swap_journal(journal, data, "staging_promoted")
            recover_swap(target)


def module_roots(root: Path) -> set[Path]:
    return {root} | {
        path.parent
        for path in root.rglob("build.gradle")
        if "src" not in path.relative_to(root).parts and ".git" not in path.relative_to(root).parts
    }


def remove_generated_outputs(root: Path) -> None:
    explicit = [root / "local.properties", root / "unityLibrary" / "symbols"]
    for path in explicit:
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists():
            path.unlink()
    roots = module_roots(root)
    directories = sorted(
        [
            path
            for path in root.rglob("*")
            if path.is_dir()
            and (
                (path.parent in roots and path.name in {"build", ".gradle", ".cxx"})
                or (path.parent == root and path.name.endswith("_BurstDebugInformation_DoNotShip"))
            )
        ],
        key=lambda path: len(path.parts),
        reverse=True,
    )
    for path in directories:
        if path.exists():
            shutil.rmtree(path)
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in FORBIDDEN_SUFFIXES:
            path.unlink()


def write_export_gitignore(root: Path) -> None:
    path = root / ".gitignore"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    entries = {line.strip() for line in text.splitlines()}
    required = {
        "/local.properties",
        "/unityLibrary/symbols/",
        "/unityLibrary/src/main/Il2CppOutputProject/",
        "/*_BurstDebugInformation_DoNotShip/",
        "*.apk",
        "*.aab",
        "*.keystore",
        "*.jks",
    }
    for module in module_roots(root):
        prefix = module.relative_to(root).as_posix()
        for name in ("build", ".gradle", ".cxx"):
            required.add(f"/{prefix + '/' if prefix != '.' else ''}{name}/")
    additions = sorted(required - entries)
    if additions:
        path.write_text(
            text + ("" if not text or text.endswith("\n") else "\n") + "\n".join(additions) + "\n",
            encoding="utf-8",
        )


def file_inventory(root: Path, *, exclude_git: bool = False) -> dict[str, Any]:
    inventory: dict[str, Any] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if exclude_git and relative.parts and relative.parts[0] == ".git":
            continue
        inventory[relative.as_posix()] = {
            "size": path.stat().st_size,
            "sha256": sha256_file(path),
        }
    return inventory


def write_prebuilt_manifest(
    stage: Path, unity_version: str, ndk_version: str, il2cpp_hash: str
) -> None:
    properties = gradle_properties(stage / "gradle.properties")
    native_dir = stage / "unityLibrary" / "src" / "main" / "jniLibs" / "arm64-v8a"
    metadata = (
        stage
        / "unityLibrary"
        / "src"
        / "main"
        / "assets"
        / "bin"
        / "Data"
        / "Managed"
        / "Metadata"
        / "global-metadata.dat"
    )
    if not metadata.is_file():
        fail(f"Canonical global-metadata.dat is missing: {metadata}")
    native_inventory = [
        {"name": path.name, "sha256": sha256_file(path)} for path in sorted(native_dir.glob("*.so"))
    ]
    manifest = {
        "schema": 1,
        "processor_revision": "il2cpp-prebuild-v6",
        "il2cpp_so_sha256": il2cpp_hash,
        "global_metadata_sha256": sha256_file(metadata),
        "unity_version": unity_version,
        "unity_template_version": properties.get("unityTemplateVersion"),
        "ndk_version": ndk_version,
        "abi": ["arm64-v8a"],
        "target_sdk": int(properties["unity.targetSdkVersion"]),
        "native_inventory": native_inventory,
        "generated_at": dt.datetime.now(
            dt.timezone.utc,  # noqa: UP017 - Distributed export supports Python 3.9 and 3.10.
        ).isoformat(),
    }
    (stage / ".vibelab-prebuilt.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def write_report(path: Path, data: dict[str, Any], page_size_policy: str) -> None:
    warnings = "\n".join(f"- {warning}" for warning in data["warnings"]) or "- None."
    rewrites = (
        "\n".join(
            f"- {phase}: {name}"
            for phase, names in data["source_rewrites"].items()
            for name in names
        )
        or "- None."
    )
    content = f"""# VibeLab Unity Android Gradle Export

Export date: {data["date"]}
Target repository: `{data["target_repo"]}`

## Result

- SDK / XR route and application entry: preserved from the source project
- Host platform: {data["host_platform"]}
- Unity: `{data["unity_version"]}`
- Backend / ABI: IL2CPP / arm64-v8a
- Application ID: `{data["application_id"]}`
- Android SDK: min {data["min_sdk"]} / target {data["target_sdk"]}
- NDK: `{data["ndk_version"]}`
- `libil2cpp.so` SHA-256: `{data["il2cpp_hash"]}`
- Pre-slim APK native libraries: {data["native_library_count"]}
- Post-slim APK native libraries: {data["native_library_count"]}
- Default debug certificate SHA-256: `{data.get("debug_certificate_sha256") or "unsigned local APK"}`
- Final Gradle verification: `:unityLibrary:buildIl2Cpp SKIPPED`
- Page-size policy: `{page_size_policy}`
- Target file count: {data["file_count"]}

## Validation Warnings

{warnings}

## Boundaries

- The target repository contains no APK, AAB, keystore, `local.properties`,
  generated module-root build caches, `unityLibrary/symbols`, or `Il2CppOutputProject`.
- The target repository's `.git` directory was preserved.
- This workflow did not commit, push, or add Git LFS.
- Local Gradle validation does not replace PICO headset runtime validation.
- Local validation does not prove cloud build success.

## Unity Automatic Rewrites

{rewrites}
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-path")
    parser.add_argument("--target-repo")
    parser.add_argument("--unity-editor-path")
    parser.add_argument("--report-path")
    parser.add_argument("--page-size-policy", choices=("warn", "fail"), default="warn")
    parser.add_argument("--preflight-only", action="store_true")
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--keep-work-dir", action="store_true")
    parser.add_argument("--self-test-host", choices=("Windows", "Darwin"), help=argparse.SUPPRESS)
    return parser.parse_args()


def main() -> int:
    if sys.version_info < (3, 9):  # noqa: UP036 - distributed CLI must diagnose older Python.
        fail("Python 3.9 or newer is required.")
    args = parse_args()
    system = args.self_test_host or platform.system()
    if system not in {"Windows", "Darwin"}:
        fail("This export workflow supports Windows and macOS only.")
    host = "Windows" if system == "Windows" else "macOS"
    script = Path(__file__).resolve()
    skill_root = script.parent.parent
    project = (
        normalize_path(args.project_path, must_exist=True)
        if args.project_path
        else Path.cwd().resolve()
    )
    required_project_paths = (
        project / "Assets",
        project / "Packages" / "manifest.json",
        project / "ProjectSettings" / "ProjectVersion.txt",
    )
    if not required_project_paths[0].is_dir() or any(
        not path.is_file() for path in required_project_paths[1:]
    ):
        fail(
            f"Unity project root is invalid: {project}. Run from the Unity project "
            "root or pass --project-path."
        )
    target_value = args.target_repo or os.environ.get("VIBELAB_TARGET_REPO")
    if not target_value:
        fail("Target repository is required. Pass --target-repo or set VIBELAB_TARGET_REPO.")
    target = normalize_path(target_value)
    if project == target or project in target.parents or target in project.parents:
        fail("Target repository must be separate from and outside the Unity source project.")
    report = (
        normalize_path(args.report_path)
        if args.report_path
        else project / "Docs" / f"VibeLab-Android-Gradle-Export-{dt.date.today().isoformat()}.md"
    )

    unity_version = read_unity_version(project)
    unity = resolve_unity_editor(args.unity_editor_path, unity_version, host)
    android_root = android_player_root(unity, host)
    suffix = ".exe" if host == "Windows" else ""
    ndk_host = "windows-x86_64" if host == "Windows" else "darwin-x86_64"
    java = android_root / "OpenJDK" / "bin" / f"java{suffix}"
    sdk = android_root / "SDK"
    ndk = android_root / "NDK"
    readelf = ndk / "toolchains" / "llvm" / "prebuilt" / ndk_host / "bin" / f"llvm-readelf{suffix}"
    gradle_launcher = find_gradle_launcher(android_root)
    zipalign = find_build_tool(sdk, f"zipalign{suffix}")
    apksigner = zipalign.parent / "lib" / "apksigner.jar"
    keytool = java.with_name(f"keytool{suffix}")
    validator = script.parent / "Validate-VibeLabApk.py"
    export_template = skill_root / "assets" / "VibeLabExport.cs"
    for required_path in (
        unity,
        java,
        readelf,
        gradle_launcher,
        zipalign,
        apksigner,
        keytool,
        validator,
        export_template,
    ):
        if not required_path.is_file():
            fail(f"Required tool or asset is missing: {required_path}")

    source = validate_source_project(project)
    open_processes = [] if args.self_test_host else open_unity_processes(project, host)
    preflight = {
        "ok": True,
        "host_platform": host,
        "project": str(project),
        "target_repo": str(target),
        "unity_version": unity_version,
        "unity_editor": str(unity),
        "application_id": source["application_id"],
        "min_sdk": source["min_sdk"],
        "backend": "IL2CPP",
        "abi": "arm64-v8a",
        "target_sdk": source["target_sdk"],
        "enabled_scenes": source["enabled_scenes"],
        "project_open_in_unity": bool(open_processes),
        "page_size_policy": args.page_size_policy,
    }
    if args.preflight_only:
        print(json.dumps(preflight, ensure_ascii=False, indent=2))
        return 0
    if args.validate_only:
        completed = subprocess.run(
            [
                sys.executable,
                str(validator),
                "--project",
                str(target),
                "--manifest",
                str(target / ".vibelab-prebuilt.json"),
                "--page-size-policy",
                args.page_size_policy,
            ],
            check=False,
        )
        return completed.returncode

    if open_processes:
        fail("This project is open in Unity. Close that Editor before the full export.")
    with swap_lock(target):
        recover_swap(target)
    if not (target / ".git").exists():
        fail(f"Target repository must already contain .git: {target}")
    if shutil.disk_usage(tempfile.gettempdir()).free < MIN_FREE_BYTES:
        fail("At least 15 GiB free space is required on the temporary volume.")

    work = Path(tempfile.mkdtemp(prefix="vibelab-pico-export-"))
    raw = work / "raw"
    stage = work / "processed"
    logs = work / "logs"
    before_apk = work / "before.apk"
    after_apk = work / "after.apk"
    validation_json = work / "apk-validation.json"
    project_validation_json = work / "project-validation.json"
    lock = project / ".vibelab-export.lock"
    editor_directory = project / "Assets" / "Editor"
    editor_directory_existed = editor_directory.exists()
    temporary_export = editor_directory / "VibeLabExportSkill.cs"
    temporary_meta = Path(str(temporary_export) + ".meta")
    success = False
    lock_fd: int | None = None
    owns_export_entry = False
    source_rewrites: dict[str, list[str]] = {}
    baseline: dict[str, Any] = {}

    def source_inventory() -> dict[str, Any]:
        inventory = {}
        ignored = {temporary_export, temporary_meta}
        if not editor_directory_existed:
            ignored.add(Path(str(editor_directory) + ".meta"))
        for directory in ("Assets", "Packages", "ProjectSettings"):
            for name, record in file_inventory(project / directory).items():
                if project / directory / name not in ignored:
                    inventory[f"{directory}/{name}"] = record
        return inventory

    def record_source_rewrites(phase: str) -> None:
        nonlocal baseline
        current = source_inventory()
        source_rewrites[phase] = [
            f"{'added' if name not in baseline else 'deleted' if name not in current else 'modified'}: {name}"
            for name in sorted(baseline.keys() | current.keys())
            if baseline.get(name) != current.get(name)
        ]
        baseline = current
        (work / "unity-source-rewrites.json").write_text(
            json.dumps(source_rewrites, indent=2) + "\n", encoding="utf-8"
        )

    try:
        try:
            lock_fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            fail(f"Another VibeLab export may be running. Lock exists: {lock}")
        if temporary_export.exists():
            fail(f"Temporary Unity export entry already exists: {temporary_export}")
        baseline = source_inventory()
        for directory in ("Assets", "Packages", "ProjectSettings"):
            copy_tree(project / directory, work / "source-backup" / directory)
        (work / "source-baseline.json").write_text(
            json.dumps(baseline, indent=2) + "\n", encoding="utf-8"
        )
        editor_directory.mkdir(parents=True, exist_ok=True)
        shutil.copy2(export_template, temporary_export)
        owns_export_entry = True
        raw.mkdir(parents=True)
        stage.mkdir(parents=True)
        logs.mkdir(parents=True)

        try:
            run_logged(
                unity,
                [
                    "-batchmode",
                    "-nographics",
                    "-quit",
                    "-projectPath",
                    str(project),
                    "-buildTarget",
                    "Android",
                    "-logFile",
                    str(logs / "unity-compile.log"),
                ],
                logs / "unity-compile-process.log",
            )
        finally:
            record_source_rewrites("initialization")
        export_env = os.environ.copy()
        export_env["VIBELAB_EXPORT_DIR"] = str(raw)
        export_env["VIBELAB_UNITY_VERSION"] = unity_version
        try:
            run_logged(
                unity,
                [
                    "-batchmode",
                    "-nographics",
                    "-projectPath",
                    str(project),
                    "-buildTarget",
                    "Android",
                    "-executeMethod",
                    "VibeLabExport.Run",
                    "-logFile",
                    str(logs / "unity-export.log"),
                    "-quit",
                ],
                logs / "unity-export-process.log",
                env=export_env,
            )
        finally:
            record_source_rewrites("export")
        if not (raw / "unityLibrary").is_dir():
            fail("Unity did not produce a Gradle unityLibrary module.")
        copy_tree(raw, stage)
        raw_inventory = file_inventory(raw)
        properties = gradle_properties(stage / "gradle.properties")
        spec = importlib.util.spec_from_file_location("vibelab_apk_validator", validator)
        validation_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(validation_module)
        exported_settings: dict[str, Any] = {"errors": [], "warnings": []}
        validation_module.validate_export_settings(stage, exported_settings)
        if exported_settings["errors"]:
            fail("\n".join(exported_settings["errors"]))
        reject_external_skip_property(validation_module)
        wrapper = stage / "gradle" / "wrapper" / "gradle-wrapper.properties"
        wrapper_version = re.search(
            r"gradle-([\d.]+)-(?:bin|all)\.zip", wrapper.read_text(encoding="utf-8")
        )
        if (
            not wrapper_version
            or gradle_launcher.name != f"gradle-launcher-{wrapper_version.group(1)}.jar"
        ):
            fail("Unity-bundled Gradle does not match the exported wrapper version.")
        (stage / "local.properties").write_text(
            f"sdk.dir={str(sdk).replace(os.sep, '/')}\n",
            encoding="ascii",
        )

        gradle_args = [
            "-classpath",
            str(gradle_launcher),
            "org.gradle.launcher.GradleMain",
            "-p",
            str(stage),
            "--no-daemon",
            "--console=plain",
            "--stacktrace",
        ]
        gradle_env = os.environ.copy()
        gradle_env.update(
            JAVA_HOME=str(java.parent.parent), ANDROID_HOME=str(sdk), ANDROID_SDK_ROOT=str(sdk)
        )
        source_properties = gradle_properties(ndk / "source.properties")
        ndk_version = source_properties["Pkg.Revision"]
        if properties["unity.androidNdkVersion"] != ndk_version:
            fail("Exported NDK version does not match the Unity-bundled NDK.")
        for key, expected in (
            ("unity.androidSdkPath", sdk),
            ("unity.androidNdkPath", ndk),
            ("unity.jdkPath", java.parent.parent),
        ):
            # Java properties escape Windows drive letters and backslashes.
            exported_path = properties[key].replace("\\:", ":").replace("\\\\", "\\")
            if normalize_path(exported_path) != expected.resolve():
                fail(f"{key} does not point to the selected Unity-bundled toolchain.")
        il2cpp = stage / "unityLibrary" / "src" / "main" / "jniLibs" / "arm64-v8a" / "libil2cpp.so"
        il2cpp.unlink(missing_ok=True)
        run_logged(
            java,
            [
                *gradle_args,
                ":unityLibrary:buildIl2Cpp",
                "--rerun",
            ],
            logs / "gradle-il2cpp.log",
            cwd=stage,
            env=gradle_env,
        )
        task_lines = [
            line.strip()
            for line in (logs / "gradle-il2cpp.log").read_text(encoding="utf-8").splitlines()
            if line.strip().startswith("> Task :unityLibrary:buildIl2Cpp")
        ]
        if task_lines != ["> Task :unityLibrary:buildIl2Cpp"]:
            fail("IL2CPP precompile must execute, not be SKIPPED, UP-TO-DATE, or FROM-CACHE.")
        if not il2cpp.is_file():
            fail("The IL2CPP prebuild did not produce libil2cpp.so.")
        if il2cpp.stat().st_size > validation_module.GITHUB_LIMIT_BYTES:
            fail("libil2cpp.so exceeds GitHub's 100 MB limit; contact the platform.")
        il2cpp_hash = sha256_file(il2cpp)

        run_logged(
            java,
            [*gradle_args, ":launcher:assembleRelease"],
            logs / "gradle-before.log",
            cwd=stage,
            env=gradle_env,
        )
        release_apk = unique_release_apk(stage)
        shutil.copy2(release_apk, before_apk)
        debug_sha256 = None
        if validation_module.apk_has_signature(before_apk):
            debug_sha256 = validation_module.read_debug_certificate_sha256(
                keytool, validation_module.default_debug_keystore()
            )
        signing_args = [
            "--signing-policy",
            "unity-debug",
            "--apksigner",
            str(apksigner),
            "--java",
            str(java),
        ]
        if debug_sha256:
            signing_args.extend(["--expected-debug-sha256", debug_sha256])
        native_validation_args = [
            sys.executable,
            str(validator),
            "--before-apk",
            str(before_apk),
            "--expected-il2cpp",
            il2cpp_hash,
            "--zipalign",
            str(zipalign),
            "--readelf",
            str(readelf),
            "--ndk",
            str(ndk),
            "--page-size-policy",
            args.page_size_policy,
            *signing_args,
        ]
        completed = subprocess.run(native_validation_args, check=False)
        if completed.returncode != 0:
            fail("Pre-slim APK validation failed; IL2CPP intermediates were retained.")

        update_unity_library_gradle(stage / "unityLibrary" / "build.gradle")
        set_gradle_property(stage / "gradle.properties", "unityProjectPath", "")
        set_gradle_property(stage / "gradle.properties", "unity.projectPath", "")
        shutil.rmtree(stage / "unityLibrary" / "src" / "main" / "Il2CppOutputProject")
        remove_generated_outputs(stage)

        run_logged(
            java,
            [*gradle_args, ":launcher:assembleRelease"],
            logs / "gradle-after.log",
            cwd=stage,
            env=gradle_env,
        )
        release_apk = unique_release_apk(stage)
        shutil.copy2(release_apk, after_apk)

        validator_args = [
            sys.executable,
            str(validator),
            "--before-apk",
            str(before_apk),
            "--after-apk",
            str(after_apk),
            "--expected-il2cpp",
            il2cpp_hash,
            "--zipalign",
            str(zipalign),
            "--readelf",
            str(readelf),
            "--ndk",
            str(ndk),
            "--gradle-log",
            str(logs / "gradle-after.log"),
            "--page-size-policy",
            args.page_size_policy,
            "--json-output",
            str(validation_json),
            *signing_args,
        ]
        completed = subprocess.run(validator_args, check=False)
        if completed.returncode != 0:
            fail("APK validation failed.")

        write_prebuilt_manifest(stage, unity_version, ndk_version, il2cpp_hash)
        remove_generated_outputs(stage)
        write_export_gitignore(stage)

        completed = subprocess.run(
            [
                sys.executable,
                str(validator),
                "--project",
                str(stage),
                "--manifest",
                str(stage / ".vibelab-prebuilt.json"),
                "--page-size-policy",
                args.page_size_policy,
                "--json-output",
                str(project_validation_json),
            ],
            check=False,
        )
        if completed.returncode != 0:
            fail("Processed project validation failed.")

        if file_inventory(raw) != raw_inventory:
            fail("Raw export changed during processing; target repository was not synchronized.")
        sync_target(stage, target)
        stage_inventory = file_inventory(stage)
        target_inventory = file_inventory(target, exclude_git=True)
        if stage_inventory != target_inventory:
            fail("Target repository inventory differs from processed staging.")

        with (logs / "target-validation.log").open("w", encoding="utf-8") as stream:
            completed = subprocess.run(
                [
                    sys.executable,
                    str(validator),
                    "--project",
                    str(target),
                    "--manifest",
                    str(target / ".vibelab-prebuilt.json"),
                    "--page-size-policy",
                    args.page_size_policy,
                ],
                text=True,
                stdout=stream,
                stderr=subprocess.STDOUT,
                check=False,
            )
        if completed.returncode != 0:
            fail("Target repository validation failed.")

        apk_validation = json.loads(validation_json.read_text(encoding="utf-8"))
        project_validation = json.loads(project_validation_json.read_text(encoding="utf-8"))
        warnings = apk_validation["warnings"] + project_validation["warnings"]
        first_apk = next(iter(apk_validation["apks"].values()))
        properties = gradle_properties(stage / "gradle.properties")
        write_report(
            report,
            {
                "date": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "target_repo": str(target),
                "host_platform": host,
                "unity_version": unity_version,
                "application_id": properties["unity.applicationId"],
                "min_sdk": properties["unity.minSdkVersion"],
                "target_sdk": properties["unity.targetSdkVersion"],
                "ndk_version": ndk_version,
                "il2cpp_hash": il2cpp_hash,
                "native_library_count": first_apk["native_library_count"],
                "debug_certificate_sha256": debug_sha256,
                "warnings": warnings,
                "file_count": len(stage_inventory),
                "source_rewrites": source_rewrites,
            },
            args.page_size_policy,
        )
        success = True
        print(
            json.dumps(
                {
                    "ok": True,
                    "host_platform": host,
                    "target_repo": str(target),
                    "report": str(report),
                    "file_count": len(stage_inventory),
                    "il2cpp_sha256": il2cpp_hash,
                    "debug_certificate_sha256": debug_sha256,
                    "validation_warnings": len(warnings),
                    "committed": False,
                    "pushed": False,
                    "source_rewrites": source_rewrites,
                    "source_backup": str(work / "source-backup")
                    if any(source_rewrites.values())
                    else None,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    finally:
        if owns_export_entry:
            for temporary in (temporary_export, temporary_meta):
                if temporary.exists():
                    temporary.unlink()
        if (
            not editor_directory_existed
            and editor_directory.exists()
            and not any(editor_directory.iterdir())
        ):
            editor_directory.rmdir()
            editor_meta = Path(str(editor_directory) + ".meta")
            if editor_meta.exists():
                editor_meta.unlink()
        if lock_fd is not None:
            os.close(lock_fd)
            lock.unlink()
        if baseline:
            record_source_rewrites("cleanup")
        if success and not args.keep_work_dir and not any(source_rewrites.values()):
            shutil.rmtree(work)
        elif not success:
            print(
                f"Export failed. Diagnostic workspace retained at {work}",
                file=sys.stderr,
            )


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
