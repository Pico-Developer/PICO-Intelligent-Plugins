#!/usr/bin/env python3
"""Validate a processed Unity Android export and compare verification APKs."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any


ARM64_MACHINE = 183
MIN_16K_ALIGNMENT = 0x4000
GITHUB_WARNING_BYTES = 50 * 1024 * 1024
GITHUB_LIMIT_BYTES = 100 * 1024 * 1024


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_properties(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith(("#", "!")) or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def is_elf64_aarch64(path: Path) -> tuple[bool, str]:
    header = path.read_bytes()[:20]
    if len(header) < 20 or header[:4] != b"\x7fELF":
        return False, "not an ELF file"
    if header[4] != 2:
        return False, f"ELF class is {header[4]}, expected ELF64"
    if header[5] != 1:
        return False, f"ELF data encoding is {header[5]}, expected little-endian"
    machine = int.from_bytes(header[18:20], "little")
    if machine != ARM64_MACHINE:
        return False, f"ELF machine is {machine}, expected AArch64 ({ARM64_MACHINE})"
    return True, "ELF64 AArch64"


def add_error(result: dict[str, Any], message: str) -> None:
    result["errors"].append(message)


def add_warning(result: dict[str, Any], message: str) -> None:
    result["warnings"].append(message)


def android_ndk_identity(path: Path) -> dict[str, str] | None:
    """Read the Android note's release and build fields, without readelf's display formatting."""
    with path.open("rb") as stream:
        header = stream.read(64)
        if len(header) != 64 or header[:6] != b"\x7fELF\x02\x01":
            return None
        section_offset = struct.unpack_from("<Q", header, 40)[0]
        section_size, section_count = struct.unpack_from("<HH", header, 58)
        for index in range(section_count):
            stream.seek(section_offset + index * section_size)
            section = stream.read(section_size)
            if len(section) < 40 or struct.unpack_from("<I", section, 4)[0] != 7:
                continue
            offset, size = struct.unpack_from("<QQ", section, 24)
            stream.seek(offset)
            notes = stream.read(size)
            cursor = 0
            while cursor + 12 <= len(notes):
                name_size, desc_size, _ = struct.unpack_from("<III", notes, cursor)
                cursor += 12
                name = notes[cursor : cursor + name_size].rstrip(b"\0")
                cursor += (name_size + 3) & ~3
                desc = notes[cursor : cursor + desc_size]
                cursor += (desc_size + 3) & ~3
                if name == b"Android" and len(desc) >= 132:
                    return {
                        "release": desc[4:68].split(b"\0", 1)[0].decode("ascii"),
                        "build": desc[68:132].split(b"\0", 1)[0].decode("ascii"),
                    }
    return None


def gradle_signing_tokens(source: str) -> list[tuple[str, str]]:
    """Separate code and literal text while retaining executed GString interpolation."""

    def code(cursor: int, braced: bool = False) -> tuple[list[tuple[str, str]], int]:
        tokens: list[tuple[str, str]] = []
        while cursor < len(source):
            if source[cursor].isspace():
                cursor += 1
                continue
            if source.startswith("//", cursor):
                end = source.find("\n", cursor + 2)
                cursor = len(source) if end < 0 else end
                continue
            if source.startswith("/*", cursor):
                depth = 1
                cursor += 2
                while cursor < len(source) and depth:
                    if source.startswith("/*", cursor):
                        depth += 1
                        cursor += 2
                    elif source.startswith("*/", cursor):
                        depth -= 1
                        cursor += 2
                    else:
                        cursor += 1
                if depth:
                    raise ValueError("unclosed Gradle comment")
                continue
            if source[cursor] == "}" and braced:
                return tokens, cursor + 1
            if source[cursor] == "{":
                nested, cursor = code(cursor + 1, True)
                tokens.extend([("symbol", "{"), *nested, ("symbol", "}")])
                continue
            delimiter = None
            if source.startswith("$/", cursor):
                delimiter = "$/"
            elif source[cursor] in "\"'":
                quote = source[cursor]
                delimiter = quote * 3 if source.startswith(quote * 3, cursor) else quote
            elif source[cursor] == "/" and (
                not tokens or tokens[-1][1] in {"=", "~", "=~", "==~", "(", ",", "[", ":", "return"}
            ):
                delimiter = "/"
            if delimiter:
                closing = "/$" if delimiter == "$/" else delimiter
                interpolated = not delimiter.startswith("'")
                cursor += len(delimiter)
                value: list[str] = []
                executed: list[tuple[str, str]] = []
                while cursor < len(source) and not source.startswith(closing, cursor):
                    if source[cursor] == "\\" and delimiter != "$/":
                        if cursor + 1 >= len(source):
                            raise ValueError("unclosed Gradle escape")
                        if source[cursor + 1] == "u" and re.fullmatch(
                            r"[0-9a-fA-F]{4}", source[cursor + 2 : cursor + 6]
                        ):
                            value.append(chr(int(source[cursor + 2 : cursor + 6], 16)))
                            cursor += 6
                        else:
                            value.append(source[cursor + 1])
                            cursor += 2
                        continue
                    if delimiter == "$/" and source.startswith(("$$", "$/"), cursor):
                        value.append(source[cursor + 1])
                        cursor += 2
                        continue
                    if interpolated and source.startswith("${", cursor):
                        nested, cursor = code(cursor + 2, True)
                        executed.extend(nested)
                        continue
                    if interpolated and source[cursor] == "$":
                        name = re.match(r"\$([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)", source[cursor:])
                        if name:
                            for part in name.group(1).split("."):
                                executed.append(("identifier", part))
                            cursor += len(name.group(0))
                            continue
                    value.append(source[cursor])
                    cursor += 1
                if cursor >= len(source):
                    raise ValueError("unclosed Gradle string")
                cursor += len(closing)
                tokens.append(("string", "".join(value)))
                if executed:
                    tokens.extend([("symbol", "{"), *executed, ("symbol", "}")])
                continue
            name = re.match(r"[A-Za-z_]\w*", source[cursor:])
            if name:
                tokens.append(("identifier", name.group(0)))
                cursor += len(name.group(0))
            elif source.startswith(("==~", "=~"), cursor):
                operator = "==~" if source.startswith("==~", cursor) else "=~"
                tokens.append(("symbol", operator))
                cursor += len(operator)
            else:
                tokens.append(("symbol", source[cursor]))
                cursor += 1
        if braced:
            raise ValueError("unclosed Gradle block")
        return tokens, cursor

    return code(0)[0]


def has_gradle_signing_configuration(source: str, *, allow_unity_debug: bool = False) -> bool:
    tokens = gradle_signing_tokens(source)
    if allow_unity_debug:
        filtered = []
        cursor = 0
        while cursor < len(tokens):
            end = cursor + 1
            if tokens[cursor] == ("identifier", "signingConfig") and (
                cursor == 0 or tokens[cursor - 1][1] not in {".", "[", "("}
            ):
                if end < len(tokens) and tokens[end] == ("symbol", "="):
                    end += 1
                if tokens[end : end + 3] == [
                    ("identifier", "signingConfigs"),
                    ("symbol", "."),
                    ("identifier", "debug"),
                ] and (
                    end + 3 == len(tokens)
                    or tokens[end + 3][0] == "identifier"
                    or tokens[end + 3][1] in {"}", ";"}
                ):
                    cursor = end + 3
                    continue
            filtered.append(tokens[cursor])
            cursor += 1
        tokens = filtered
    names = {
        "storeFile",
        "storePassword",
        "keyAlias",
        "keyPassword",
        "signingConfig",
        "setSigningConfig",
    }
    accessors = {
        "getProperty",
        "setProperty",
        "property",
        "findProperty",
        "gradleProperty",
        "get",
        "set",
        "put",
    }
    for index, (kind, value) in enumerate(tokens):
        if kind == "identifier" and value in names:
            return True
        if kind != "string" or not (
            value in names or value.startswith("android.injected.signing.")
        ):
            continue
        if index >= 2 and tokens[index - 1][1] == "(" and tokens[index - 2][1] in accessors:
            return True
        if index >= 2 and tokens[index - 1][1] == ".":
            return True
        if (
            index >= 2
            and tokens[index - 1][1] == "["
            and (tokens[index - 2][0] == "identifier" or tokens[index - 2][1] in {")", "]"})
        ):
            return True
    code_text = "".join(value for kind, value in tokens if kind != "string")
    return "android.injected.signing." in code_text


def declares_skip_property(source: str) -> bool:
    # Java properties allow escaped keys, ':' separators and line continuation.
    # Gradle promotes user-level systemProp.org.gradle.project.* to project properties.
    keys = set()
    pending = ""
    for line in source.splitlines():
        line = pending + line.lstrip(" \t\f")
        if not pending and line.startswith(("#", "!")):
            continue
        trailing = len(line) - len(line.rstrip("\\"))
        if trailing % 2:
            pending = line[:-1]
            continue
        pending = ""
        match = re.match(r"(?:\\.|[^ \t\f:=\\])+", line)
        if match:
            key = re.sub(
                r"\\u([0-9a-fA-F]{4})|\\(.)",
                lambda m: chr(int(m[1], 16)) if m[1] else m[2],
                match[0],
            )
            keys.add(key)
    if pending:
        # A final continuation still defines the accumulated key at EOF.
        return declares_skip_property(source + "\n\n")
    return bool(keys & {"skipIl2CppBuild", "systemProp.org.gradle.project.skipIl2CppBuild"})


def has_gradle_skip_configuration(source: str) -> bool:
    tokens = gradle_signing_tokens(source)
    for index, (kind, value) in enumerate(tokens):
        if value != "skipIl2CppBuild":
            continue
        if (
            kind == "string"
            and tokens[max(0, index - 2) : index]
            == [("identifier", "hasProperty"), ("symbol", "(")]
            and tokens[index + 1 : index + 2] == [("symbol", ")")]
        ):
            # Keep Unity's unmodified fallback task body; this query does not enable it.
            continue
        return True
    return False


def validate_export_settings(project: Path, result: dict[str, Any]) -> None:
    if not (project / "launcher/build.gradle").is_file():
        add_error(result, "Unity launcher build.gradle is missing")
        return
    properties = parse_properties(project / "gradle.properties")
    for key, allowed in (
        ("unity.abiFilters", {"arm64-v8a"}),
        ("unity.debugSymbolLevel", {"none"}),
        ("unity.targetSdkVersion", {"35", "36"}),
    ):
        if properties.get(key) not in allowed:
            add_error(result, f"{key} must be one of {sorted(allowed)}")
    if "org.gradle.java.home" in properties:
        add_error(result, "Do not specify org.gradle.java.home")
    if not (project / "gradle/wrapper/gradle-wrapper.properties").is_file():
        add_error(result, "Unity's gradle/wrapper/gradle-wrapper.properties must be preserved")
    fingerprint = (
        project
        / "unityLibrary/src/main/resources/META-INF/com.android.games.engine.build_fingerprint"
    )
    if not fingerprint.is_file():
        add_error(result, "Unity build fingerprint is missing")
    else:
        fields = fingerprint.read_text(encoding="utf-8").strip().split(";")
        version = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)([abfp])(\d+)", fields[0])
        if (
            not version
            or int(version.group(1)) < 6000
            or (
                version.group(1, 2) == ("6000", "0")
                and (
                    int(version.group(3)) < 38
                    or (int(version.group(3)) == 38 and version.group(4) in {"a", "b"})
                )
            )
        ):
            add_error(result, "Unsupported Unity version in build fingerprint")
        if len(fields) < 2 or fields[1] != "IL2CPP":
            add_error(result, "Build fingerprint backend must be IL2CPP")
    applications = []
    for gradle in project.rglob("build.gradle"):
        relative = gradle.relative_to(project)
        if len(relative.parts) == 1 or "src" in relative.parts or ".git" in relative.parts:
            continue
        text = gradle.read_text(encoding="utf-8-sig")
        if re.search(
            r"(?:apply\s+plugin:\s*|id\s*(?:\(\s*)?)[\"']com\.android\.application[\"']", text
        ):
            applications.append(relative.as_posix())
    if applications != ["launcher/build.gradle"]:
        add_error(result, "launcher must be the only Application module")
    library = (project / "unityLibrary/build.gradle").read_text(encoding="utf-8-sig")
    cmake = (project / "unityLibrary/src/main/cpp/CMakeLists.txt").is_file()
    if cmake != bool(re.search(r"\bexternalNativeBuild\s*\{", library)):
        add_error(result, "CMake glue must retain both CMakeLists.txt and externalNativeBuild")
    launcher = (project / "launcher/build.gradle").read_text(encoding="utf-8-sig")
    # Template literals must agree with the accompanying properties; keep both unchanged.
    for name, text in (("launcher", launcher), ("unityLibrary", library)):
        for key, expression in (
            ("unity.targetSdkVersion", r"\btargetSdk(?:Version)?\s*(?:=\s*)?(\d+)\b"),
            ("unity.minSdkVersion", r"\bminSdk(?:Version)?\s*(?:=\s*)?(\d+)\b"),
            ("unity.compileSdkVersion", r"\bcompileSdk(?:Version)?\s*(?:=\s*)?(\d+)\b"),
            ("unity.buildToolsVersion", r"\bbuildToolsVersion\s*(?:=\s*)?[\"']([^\"']+)[\"']"),
            ("unity.androidNdkVersion", r"\bndkVersion\s*(?:=\s*)?[\"']([^\"']+)[\"']"),
            ("unity.debugSymbolLevel", r"\bdebugSymbolLevel\s*(?:=\s*)?[\"']([^\"']+)[\"']"),
            ("unity.abiFilters", r"\babiFilters\s*(?:=\s*)?[\"']([^\"']+)[\"']"),
        ):
            match = re.search(expression, text)
            if match and match.group(1) != properties.get(key):
                add_error(result, f"{name}/build.gradle disagrees with {key}")
    for gradle in project.rglob("*"):
        if not gradle.is_file() or not (
            gradle.name.endswith(".gradle") or gradle.name.endswith(".gradle.kts")
        ):
            continue
        relative = gradle.relative_to(project)
        if ".git" in relative.parts:
            continue
        try:
            gradle_source = gradle.read_text(encoding="utf-8-sig")
            signing = has_gradle_signing_configuration(
                gradle_source,
                allow_unity_debug=relative.as_posix() == "launcher/build.gradle",
            )
            if has_gradle_skip_configuration(gradle_source):
                add_error(
                    result, "skipIl2CppBuild must never be configured in " + relative.as_posix()
                )
        except ValueError:
            add_error(result, "Cannot parse Gradle signing declarations in " + relative.as_posix())
            continue
        if signing:
            add_error(
                result,
                "Platform signing prohibits custom keystores/signing; only Unity's launcher debug binding is allowed in "
                + relative.as_posix(),
            )
    if declares_skip_property((project / "gradle.properties").read_text(encoding="utf-8-sig")):
        add_error(result, "skipIl2CppBuild must never be configured")


def validate_project(project: Path, manifest_path: Path, result: dict[str, Any]) -> None:
    required = [
        project / "settings.gradle",
        project / "launcher" / "build.gradle",
        project / "unityLibrary" / "build.gradle",
        project / "gradle.properties",
        manifest_path,
    ]
    for path in required:
        if not path.is_file():
            add_error(result, f"Required file is missing: {path}")

    if result["errors"]:
        return
    validate_export_settings(project, result)

    forbidden_files: list[str] = []
    forbidden_dirs = {
        "build",
        ".gradle",
        ".cxx",
    }
    modules = {project} | {
        path.parent
        for path in project.rglob("build.gradle")
        if "src" not in path.relative_to(project).parts
        and ".git" not in path.relative_to(project).parts
    }
    forbidden_suffixes = {".apk", ".aab", ".keystore", ".jks"}
    for path in project.rglob("*"):
        relative = path.relative_to(project)
        if ".git" in relative.parts:
            continue
        if path.is_dir() and (
            (path.parent in modules and path.name in forbidden_dirs)
            or path == project / "unityLibrary/symbols"
            or path == project / "unityLibrary/src/main/Il2CppOutputProject"
            or (path.parent == project and path.name.endswith("_BurstDebugInformation_DoNotShip"))
        ):
            forbidden_files.append(str(relative))
        if path.is_file():
            if path.name == "local.properties" or path.suffix.lower() in forbidden_suffixes:
                forbidden_files.append(str(relative))
            size = path.stat().st_size
            if size > GITHUB_LIMIT_BYTES:
                add_error(result, f"{relative} exceeds GitHub's 100 MB limit; contact the platform")
            elif size > GITHUB_WARNING_BYTES:
                add_warning(result, f"{relative} exceeds GitHub's 50 MB warning threshold")
    if forbidden_files:
        add_error(
            result,
            "Processed project contains forbidden outputs: "
            + ", ".join(sorted(forbidden_files)[:20]),
        )

    library_gradle = (project / "unityLibrary" / "build.gradle").read_text(encoding="utf-8-sig")
    if not re.search(r"jni\.srcDirs\s*=\s*\[\s*\]", library_gradle):
        add_error(result, "unityLibrary/build.gradle does not clear jni.srcDirs")
    if not re.search(
        r"tasks\.named\(['\"]buildIl2Cpp['\"]\)"
        r"\.configure\s*\{\s*enabled\s*=\s*false\s*\}",
        library_gradle,
    ):
        add_error(result, "unityLibrary/build.gradle does not disable buildIl2Cpp")
    if "tasks.register('buildIl2Cpp')" not in library_gradle and (
        'tasks.register("buildIl2Cpp")' not in library_gradle
    ):
        add_error(result, "The original buildIl2Cpp task body is missing")

    properties = parse_properties(project / "gradle.properties")
    for key in ("unityProjectPath", "unity.projectPath"):
        if properties.get(key, ""):
            add_error(result, f"{key} must be empty in gradle.properties")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as error:
        add_error(result, f"Cannot parse {manifest_path}: {error}")
        return

    expected_fields = {
        "schema",
        "processor_revision",
        "il2cpp_so_sha256",
        "global_metadata_sha256",
        "unity_version",
        "unity_template_version",
        "ndk_version",
        "abi",
        "target_sdk",
        "native_inventory",
        "generated_at",
    }
    if not isinstance(manifest, dict) or set(manifest) != expected_fields:
        add_error(result, "Prebuilt manifest fields must match the official schema")
        return
    if (
        type(manifest["schema"]) is not int
        or manifest["schema"] != 1
        or manifest["processor_revision"] != "il2cpp-prebuild-v6"
    ):
        add_error(result, "Unsupported prebuilt schema or processor_revision")
    if not isinstance(manifest["native_inventory"], list) or any(
        not isinstance(item, dict)
        or set(item) != {"name", "sha256"}
        or not isinstance(item["name"], str)
        or not re.fullmatch(r"[^/\\]+\.so", item["name"])
        or not isinstance(item["sha256"], str)
        or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"])
        for item in manifest["native_inventory"]
    ):
        add_error(result, "Malformed prebuilt native_inventory")
        return
    application_id = properties.get("unity.applicationId")

    launcher_gradle = (project / "launcher" / "build.gradle").read_text(encoding="utf-8-sig")
    application_match = re.search(r"\bapplicationId\s+[\"']([^\"']+)[\"']", launcher_gradle)
    if not application_match or application_match.group(1) != application_id:
        add_error(result, "launcher applicationId does not match gradle.properties")

    native_dir = project / "unityLibrary" / "src" / "main" / "jniLibs" / "arm64-v8a"
    actual_libraries = {path.name: sha256_file(path) for path in sorted(native_dir.glob("*.so"))}
    expected_libraries = {
        item["name"]: item["sha256"]
        for item in manifest.get("native_inventory", [])
        if "name" in item and "sha256" in item
    }
    if actual_libraries != expected_libraries:
        add_error(result, "jniLibs inventory does not match .vibelab-prebuilt.json")

    for path in sorted(native_dir.glob("*.so")):
        valid, detail = is_elf64_aarch64(path)
        if not valid:
            add_error(result, f"{path.name}: {detail}")

    il2cpp_path = native_dir / "libil2cpp.so"
    if not il2cpp_path.is_file():
        add_error(result, "libil2cpp.so is missing from arm64-v8a jniLibs")
    elif manifest.get("il2cpp_so_sha256") != sha256_file(il2cpp_path):
        add_error(result, "libil2cpp.so hash does not match the manifest")

    metadata_files = [
        path
        for path in project.rglob("global-metadata.dat")
        if ".git" not in path.relative_to(project).parts
    ]
    if len(metadata_files) != 1:
        add_error(
            result,
            f"Expected one global-metadata.dat, found {len(metadata_files)}",
        )
    elif manifest.get("global_metadata_sha256") != sha256_file(metadata_files[0]):
        add_error(result, "global-metadata.dat hash does not match the manifest")

    result["project"] = {
        "path": str(project),
        "application_id": application_id,
        "native_library_count": len(actual_libraries),
        "il2cpp_sha256": actual_libraries.get("libil2cpp.so"),
        "manifest": str(manifest_path),
    }


def apk_inventory(apk: Path) -> dict[str, dict[str, Any]]:
    inventory: dict[str, dict[str, Any]] = {}
    with zipfile.ZipFile(apk) as archive:
        for info in archive.infolist():
            if re.fullmatch(r"lib/(?!arm64-v8a/)[^/]+/[^/]+\.so", info.filename):
                raise ValueError("APK contains an unsupported native ABI")
            match = re.fullmatch(r"lib/arm64-v8a/([^/]+\.so)", info.filename)
            if not match:
                continue
            content = archive.read(info)
            inventory[match.group(1)] = {
                "sha256": hashlib.sha256(content).hexdigest(),
                "size": len(content),
                "compressed": info.compress_type != zipfile.ZIP_STORED,
            }
    return inventory


def apk_has_signature(apk: Path) -> bool:
    with zipfile.ZipFile(apk) as archive:
        if any(
            re.fullmatch(r"META-INF/[^/]+\.(?:RSA|DSA|EC|SF)", name, re.I)
            for name in archive.namelist()
        ):
            return True
        if archive.start_dir >= 16:
            with apk.open("rb") as stream:
                stream.seek(archive.start_dir - 16)
                return stream.read(16) == b"APK Sig Block 42"
    return False


def default_debug_keystore() -> Path:
    if os.environ.get("ANDROID_USER_HOME"):
        directory = Path(os.environ["ANDROID_USER_HOME"])
    elif os.environ.get("ANDROID_SDK_HOME"):
        directory = Path(os.environ["ANDROID_SDK_HOME"]) / ".android"
    else:
        directory = Path.home() / ".android"
    return (directory / "debug.keystore").resolve()


def read_debug_certificate_sha256(keytool: Path, keystore: Path) -> str:
    """Read only the public certificate digest from the standard AGP debug store."""
    if keystore.resolve() != default_debug_keystore() or not keystore.is_file():
        raise ValueError("Expected default debug keystore is unavailable")
    completed = subprocess.run(
        [
            str(keytool),
            "-J-Duser.language=en",
            "-J-Duser.country=US",
            "-list",
            "-v",
            "-keystore",
            str(keystore),
            "-alias",
            "androiddebugkey",
            "-storepass",
            "android",
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    matches = re.findall(r"(?m)^\s*SHA256:\s*([0-9a-fA-F:]+)\s*$", completed.stdout)
    if completed.returncode or len(matches) != 1:
        raise ValueError("Cannot read the default debug certificate digest")
    digest = matches[0].replace(":", "").lower()
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("Malformed debug certificate digest")
    return digest


def validate_apk_signing(
    apk: Path,
    policy: str,
    apksigner: Path | None,
    java: Path | None,
    expected_debug_sha256: str | None,
    result: dict[str, Any],
) -> None:
    evidence = {"policy": policy, "status": "unverified"}
    result.setdefault("signing", {})[apk.name] = evidence
    try:
        if not apk_has_signature(apk):
            evidence["status"] = "unsigned"
            return
        if not apksigner or not apksigner.is_file():
            raise ValueError("APK signature verification tool is unavailable")
        if apksigner.suffix.lower() in {".bat", ".cmd"}:
            raise ValueError("Use the SDK apksigner JAR with the selected Java executable")
        command = [str(apksigner)]
        if apksigner.suffix.lower() == ".jar":
            if not java or not java.is_file():
                raise ValueError("Selected Java executable is unavailable")
            command = [str(java), "-jar", str(apksigner)]
        completed = subprocess.run(
            [*command, "verify", "--verbose", "--print-certs", str(apk)],
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
        digests = re.findall(
            r"(?m)^Signer #\d+ certificate SHA-256 digest:\s*([0-9a-fA-F]{64})\s*$",
            completed.stdout,
        )
        if completed.returncode or not digests:
            raise ValueError("APK cryptographic signature verification failed")
        evidence["certificate_sha256"] = [digest.lower() for digest in digests]
        if policy == "unity-debug":
            expected = (expected_debug_sha256 or "").replace(":", "").lower()
            if not re.fullmatch(r"[0-9a-f]{64}", expected):
                raise ValueError("Validated default debug certificate baseline is unavailable")
            if evidence["certificate_sha256"] != [expected]:
                evidence["status"] = "unexpected-signer"
                add_error(
                    result,
                    "Unity release signer differs from the validated default debug certificate",
                )
                return
            evidence["status"] = "verified-default-debug"
        else:
            evidence["status"] = "verified-signature"
            evidence["spatial_source_fallback"] = "requires separate source/build evidence"
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.TimeoutExpired) as error:
        evidence["error"] = str(error) if isinstance(error, ValueError) else type(error).__name__
        add_error(result, "APK signing evidence unavailable: " + evidence["error"])


def validate_apk_prebuilt_binding(
    apk: Path,
    manifest_path: Path,
    inventory: dict[str, dict[str, Any]],
    result: dict[str, Any],
) -> None:
    """Check metadata and core Unity hashes; packaged plugins may legitimately be stripped."""
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        native = manifest.get("native_inventory")
        metadata_hash = manifest.get("global_metadata_sha256")
        if not isinstance(native, list) or not native or not isinstance(metadata_hash, str):
            raise ValueError("prebuilt native/metadata identity is incomplete")
        for record in native:
            if not isinstance(record, dict) or not isinstance(record.get("name"), str):
                raise ValueError("prebuilt native inventory is malformed")
            name = record["name"]
            expected = record.get("sha256")
            if name not in inventory:
                add_error(result, f"Final APK is missing a prebuilt native library: {name}")
            elif name in {"libil2cpp.so", "libmain.so", "libunity.so"} and (
                not isinstance(expected, str) or inventory[name].get("sha256") != expected
            ):
                add_error(
                    result, f"Final APK native library differs from prebuilt inventory: {name}"
                )
        with zipfile.ZipFile(apk) as archive:
            metadata = archive.read("assets/bin/Data/Managed/Metadata/global-metadata.dat")
        if hashlib.sha256(metadata).hexdigest() != metadata_hash:
            add_error(result, "Final APK global-metadata.dat differs from prebuilt manifest")
    except (OSError, ValueError, KeyError, AttributeError, zipfile.BadZipFile) as error:
        add_error(result, f"Cannot bind final APK to prebuilt native/metadata identity: {error}")


def run_zipalign(zipalign: Path, apk: Path) -> tuple[bool, str]:
    completed = subprocess.run(
        [str(zipalign), "-c", "-P", "16", "-v", "4", str(apk)],
        text=True,
        capture_output=True,
        check=False,
    )
    output = "\n".join(part for part in (completed.stdout, completed.stderr) if part)
    return completed.returncode == 0, output.strip()


def read_load_alignment(readelf: Path, library: Path) -> int | None:
    completed = subprocess.run(
        [str(readelf), "-lW", str(library)],
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        return None
    alignments: list[int] = []
    for line in completed.stdout.splitlines():
        fields = line.split()
        if fields and fields[0] == "LOAD":
            try:
                alignments.append(int(fields[-1], 16))
            except ValueError:
                continue
    return min(alignments) if alignments else None


def inspect_apk(
    apk: Path,
    zipalign: Path | None,
    readelf: Path | None,
    page_size_policy: str,
    result: dict[str, Any],
    ndk: Path | None = None,
) -> dict[str, dict[str, Any]]:
    if not apk.is_file():
        add_error(result, f"APK is missing: {apk}")
        return {}
    try:
        inventory = apk_inventory(apk)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        add_error(result, f"Cannot inspect APK {apk}: {error}")
        return {}
    if not inventory:
        add_error(result, f"APK has no arm64-v8a native libraries: {apk}")
        return inventory
    for name in ("libil2cpp.so", "libmain.so", "libunity.so"):
        if name not in inventory:
            add_error(result, f"APK is missing required Unity native library: {name}")

    zipalign_result: dict[str, Any] = {}
    if zipalign:
        if not zipalign.is_file():
            add_error(result, f"zipalign is missing: {zipalign}")
        else:
            aligned, output = run_zipalign(zipalign, apk)
            zipalign_result = {
                "ok": aligned,
                "output": output,
                "native_16kb": (
                    "not applicable: compressed native libraries"
                    if all(record["compressed"] for record in inventory.values())
                    else "see zipalign output for uncompressed entries"
                ),
            }
            if not aligned:
                add_error(result, f"zipalign validation failed for {apk}: {output}")

    alignments: dict[str, str] = {}
    identities: dict[str, Any] = {}
    expected_ndk = parse_properties(ndk / "source.properties") if ndk else None
    if readelf:
        if not readelf.is_file():
            add_error(result, f"llvm-readelf is missing: {readelf}")
        else:
            with tempfile.TemporaryDirectory(prefix="vibelab-apk-") as temp_dir:
                temp_root = Path(temp_dir)
                with zipfile.ZipFile(apk) as archive:
                    for name in sorted(inventory):
                        entry = f"lib/arm64-v8a/{name}"
                        extracted = temp_root / name
                        extracted.write_bytes(archive.read(entry))
                        valid, detail = is_elf64_aarch64(extracted)
                        if not valid:
                            add_error(result, f"{apk.name}/{name}: {detail}")
                            continue
                        identity = android_ndk_identity(extracted)
                        identities[name] = identity
                        if (
                            name == "libil2cpp.so"
                            and expected_ndk is not None
                            and identity
                            != {
                                "release": expected_ndk["Pkg.ReleaseName"],
                                "build": expected_ndk["Pkg.Revision"].rsplit(".", 1)[-1],
                            }
                        ):
                            add_error(
                                result,
                                "libil2cpp.so Android NDK release/build do not match the Unity NDK",
                            )
                        alignment = read_load_alignment(readelf, extracted)
                        if alignment is None:
                            add_error(
                                result,
                                f"Could not read LOAD alignment for {apk.name}/{name}",
                            )
                            continue
                        alignments[name] = hex(alignment)
                        if alignment < MIN_16K_ALIGNMENT:
                            message = (
                                f"{apk.name}/{name} has LOAD alignment "
                                f"{hex(alignment)}, below 0x4000"
                            )
                            if page_size_policy == "fail":
                                add_error(result, message)
                            else:
                                add_warning(result, message)

    result.setdefault("apks", {})[str(apk)] = {
        "native_library_count": len(inventory),
        "native_inventory": inventory,
        "load_alignments": alignments,
        "android_ndk_identities": identities,
        "zipalign": zipalign_result,
    }
    return inventory


def validate_gradle_log(path: Path, result: dict[str, Any]) -> None:
    if not path.is_file():
        add_error(result, f"Gradle verification log is missing: {path}")
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    if not re.search(r":unityLibrary:buildIl2Cpp\s+SKIPPED", text):
        add_error(result, "Final Gradle log does not show buildIl2Cpp SKIPPED")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Processed Gradle project")
    parser.add_argument("--manifest", type=Path, help="Prebuilt manifest path")
    parser.add_argument("--before-apk", type=Path)
    parser.add_argument("--after-apk", type=Path)
    parser.add_argument("--expected-il2cpp", help="Expected libil2cpp.so SHA-256")
    parser.add_argument("--zipalign", type=Path)
    parser.add_argument("--readelf", type=Path)
    parser.add_argument("--ndk", type=Path)
    parser.add_argument("--gradle-log", type=Path)
    parser.add_argument("--signing-policy", choices=("unity-debug", "spatial-observe"))
    parser.add_argument("--apksigner", type=Path)
    parser.add_argument("--java", type=Path)
    parser.add_argument("--keytool", type=Path)
    parser.add_argument("--debug-keystore", type=Path)
    parser.add_argument("--expected-debug-sha256")
    parser.add_argument("--page-size-policy", choices=("warn", "fail"), default="warn")
    parser.add_argument("--json-output", type=Path)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    result: dict[str, Any] = {"errors": [], "warnings": []}

    if not args.project and not args.before_apk and not args.after_apk:
        add_error(result, "Provide --project and/or APK paths")

    if args.project:
        project = args.project.resolve()
        manifest = args.manifest.resolve() if args.manifest else project / ".vibelab-prebuilt.json"
        validate_project(project, manifest, result)

    before_inventory: dict[str, dict[str, Any]] = {}
    after_inventory: dict[str, dict[str, Any]] = {}
    inspect_native = bool(args.project) or args.signing_policy != "spatial-observe"
    if not inspect_native and any(
        (args.expected_il2cpp, args.ndk, args.readelf, args.zipalign, args.gradle_log)
    ):
        add_error(
            result, "Spatial observation is signature-only; validate its package/source separately"
        )
    if args.before_apk and inspect_native:
        before_inventory = inspect_apk(
            args.before_apk.resolve(),
            args.zipalign.resolve() if args.zipalign else None,
            args.readelf.expanduser().absolute() if args.readelf else None,
            args.page_size_policy,
            result,
            args.ndk,
        )
    if args.after_apk and inspect_native:
        after_inventory = inspect_apk(
            args.after_apk.resolve(),
            args.zipalign.resolve() if args.zipalign else None,
            args.readelf.expanduser().absolute() if args.readelf else None,
            args.page_size_policy,
            result,
            args.ndk,
        )
        if args.project and after_inventory:
            validate_apk_prebuilt_binding(
                args.after_apk.resolve(), manifest, after_inventory, result
            )
    if (
        args.before_apk
        and args.after_apk
        and (
            {name: item["sha256"] for name, item in before_inventory.items()}
            != {name: item["sha256"] for name, item in after_inventory.items()}
        )
    ):
        add_error(result, "Before/after APK native inventories differ")

    if args.expected_il2cpp:
        expected = args.expected_il2cpp.lower()
        for label, inventory in (
            ("before APK", before_inventory),
            ("after APK", after_inventory),
        ):
            if inventory and inventory.get("libil2cpp.so", {}).get("sha256") != expected:
                add_error(result, f"{label} libil2cpp.so hash differs from baseline")

    if args.gradle_log:
        validate_gradle_log(args.gradle_log.resolve(), result)

    signing_policy = "unity-debug" if args.project else args.signing_policy
    if args.project and args.signing_policy == "spatial-observe":
        add_error(result, "A Unity project cannot opt out of its debug-signing verification")
    if signing_policy:
        expected = args.expected_debug_sha256
        if (
            signing_policy == "unity-debug"
            and not expected
            and args.keytool
            and args.debug_keystore
        ):
            try:
                if any(
                    path and apk_has_signature(path.resolve())
                    for path in (args.before_apk, args.after_apk)
                ):
                    expected = read_debug_certificate_sha256(
                        args.keytool.resolve(), args.debug_keystore.resolve()
                    )
            except (OSError, ValueError, zipfile.BadZipFile, subprocess.TimeoutExpired):
                add_error(result, "Default debug certificate baseline is unavailable")
        for path in (args.before_apk, args.after_apk):
            if path:
                validate_apk_signing(
                    path.resolve(), signing_policy, args.apksigner, args.java, expected, result
                )

    result["ok"] = not result["errors"]
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if args.json_output:
        args.json_output.parent.mkdir(parents=True, exist_ok=True)
        args.json_output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
