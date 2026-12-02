#!/usr/bin/env python3
"""Inspect the actual Git submission tree and application identity."""

import argparse
import importlib.util
import json
import re
import subprocess
from pathlib import Path


def git(root, *args):
    result = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(root), *args],
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise ValueError("Git submission tree is unavailable")
    return result.stdout


def load_tree(root, mode, revision):
    if Path(git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve() != root:
        raise ValueError("Project root must equal repository root")
    if mode == "revision":
        if not re.fullmatch(r"[0-9a-fA-F]{40}", revision or ""):
            raise ValueError("An exact 40-character source SHA is required")
        entries = git(root, "ls-tree", "-rz", "--full-tree", revision).split(b"\0")
        paths = {}
        for entry in filter(None, entries):
            metadata, name = entry.split(b"\t", 1)
            permissions, kind, oid = metadata.split()
            if kind != b"blob":
                raise ValueError("Submission contains an unresolved submodule")
            paths[name.decode()] = (permissions.decode(), oid.decode())
    elif mode == "index":
        paths = {}
        for entry in filter(None, git(root, "ls-files", "--stage", "-z").split(b"\0")):
            metadata, name = entry.split(b"\t", 1)
            permissions, oid, stage = metadata.split()
            if stage != b"0":
                raise ValueError("Submission index has unresolved conflicts")
            paths[name.decode()] = (permissions.decode(), oid.decode())
    else:
        names = git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
        paths = {name.decode(): (None, None) for name in names.split(b"\0") if name}

    def read(name):
        permissions, oid = paths[name]
        if permissions == "120000" or (mode == "worktree" and (root / name).is_symlink()):
            raise ValueError("Submission input is a symlink: " + name)
        return git(root, "cat-file", "blob", oid) if oid else (root / name).read_bytes()

    return paths, read


def plugin_is_applied(tokens, after):
    """Share apply(false) handling for literal IDs and version-catalog aliases."""
    if after < len(tokens) and tokens[after][1] == ")":
        after += 1
    if after < len(tokens) and tokens[after][1] == ".":
        after += 1
    if after < len(tokens) and tokens[after][1] == "version":
        after += 1
        if after < len(tokens) and tokens[after][1] == "(":
            depth = 1
            after += 1
            while after < len(tokens) and depth:
                depth += int(tokens[after][1] == "(") - int(tokens[after][1] == ")")
                after += 1
        else:
            after += 1
        if after < len(tokens) and tokens[after][1] == ".":
            after += 1
    if tokens[after : after + 2] == [("identifier", "apply"), ("identifier", "false")]:
        return False
    return tokens[after : after + 4] != [
        ("identifier", "apply"),
        ("symbol", "("),
        ("identifier", "false"),
        ("symbol", ")"),
    ]


def application_plugin_aliases(text):
    try:
        import tomllib
    except ImportError:
        import tomli as tomllib

    plugins = tomllib.loads(text).get("plugins", {})
    aliases = set()
    if not isinstance(plugins, dict):
        raise ValueError("Version-catalog plugins must be a TOML table")
    for alias, definition in plugins.items():
        plugin_id = (
            definition.get("id")
            if isinstance(definition, dict)
            else str(definition).split(":", 1)[0]
        )
        if plugin_id == "com.android.application":
            aliases.add(alias.replace("-", ".").replace("_", "."))
    return aliases


def configured_version_catalogs(paths, read, tokenize):
    catalogs = {"libs": "gradle/libs.versions.toml"}

    def block_end(tokens, start):
        depth = 1
        end = start + 1
        while end < len(tokens) and depth:
            if tokens[end][0] == "symbol":
                depth += int(tokens[end][1] == "{") - int(tokens[end][1] == "}")
            end += 1
        return end

    for name in ("settings.gradle", "settings.gradle.kts"):
        if name not in paths:
            continue
        tokens = tokenize(read(name).decode("utf-8-sig"))
        for index, token in enumerate(tokens):
            if token != ("identifier", "versionCatalogs") or tokens[index + 1 : index + 2] != [
                ("symbol", "{")
            ]:
                continue
            end = block_end(tokens, index + 1)
            cursor = index + 2
            while cursor < end:
                catalog = None
                opening = cursor + 1
                if tokens[cursor] == ("identifier", "create") and tokens[
                    cursor + 1 : cursor + 2
                ] == [("symbol", "(")]:
                    if (
                        cursor + 4 < end
                        and tokens[cursor + 2][0] == "string"
                        and tokens[cursor + 3] == ("symbol", ")")
                    ):
                        catalog = tokens[cursor + 2][1]
                        opening = cursor + 4
                elif tokens[cursor][0] == "identifier":
                    catalog = tokens[cursor][1]
                if catalog is None or tokens[opening : opening + 1] != [("symbol", "{")]:
                    cursor += 1
                    continue
                closing = block_end(tokens, opening)
                for item in range(opening + 1, closing):
                    if (
                        tokens[item : item + 4]
                        == [
                            ("identifier", "from"),
                            ("symbol", "("),
                            ("identifier", "files"),
                            ("symbol", "("),
                        ]
                        and item + 6 < closing
                        and tokens[item + 4][0] == "string"
                        and tokens[item + 5 : item + 7] == [("symbol", ")"), ("symbol", ")")]
                    ):
                        catalogs[catalog] = Path(tokens[item + 4][1].replace("\\", "/")).as_posix()
                cursor = closing
    return {catalog: path for catalog, path in catalogs.items() if path in paths}


def inspect_tree(root, platform, mode, revision=None):
    paths, read = load_tree(root, mode, revision)
    findings = []

    def finding(category, file):
        findings.append({"category": category, "file": file})

    settings = [p for p in ("settings.gradle", "settings.gradle.kts") if p in paths]
    if len(settings) != 1:
        finding("project-root-settings", ".")
    required = ["gradle/wrapper/gradle-wrapper.properties"]
    if platform == "spatial":
        required += ["gradlew", "gradlew.bat", "gradle/wrapper/gradle-wrapper.jar"]
    for name in required:
        if name not in paths:
            finding("missing-submitted-wrapper", name)
        elif not read(name):
            finding("empty-submitted-wrapper", name)
    for name in paths:
        if Path(name).name == "local.properties" or Path(name).suffix.lower() in {
            ".jks",
            ".keystore",
        }:
            finding("forbidden-submitted-file", name)
        if Path(name).name == "gradle.properties":
            text = read(name).decode("utf-8-sig")
            text = re.sub(r"\\\r?\n\s*", "", text)
            text = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m[1], 16)), text)
            text = re.sub(r"\\([^u])", r"\1", text)
            if re.search(r"(?m)^\s*org\.gradle\.java\.home(?:\s*[:=]|\s+|$)", text):
                finding("gradle-java-home", name)

    spec = importlib.util.spec_from_file_location(
        "vibelab_gradle", Path(__file__).with_name("Validate-VibeLabApk.py")
    )
    gradle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gradle)
    aliases = set()
    for catalog, path in configured_version_catalogs(
        paths, read, gradle.gradle_signing_tokens
    ).items():
        aliases.update(
            catalog + ".plugins." + alias
            for alias in application_plugin_aliases(read(path).decode("utf-8-sig"))
        )
    applications = []
    for name in paths:
        if Path(name).name not in {"build.gradle", "build.gradle.kts"}:
            continue
        tokens = gradle.gradle_signing_tokens(read(name).decode("utf-8-sig"))
        plugin = False
        for index, (kind, value) in enumerate(tokens):
            if kind != "string" or value != "com.android.application":
                continue
            prefix = [value for _, value in tokens[max(0, index - 4) : index]]
            declaration = (
                prefix[-1:] == ["id"]
                or prefix[-2:] == ["id", "("]
                or prefix[-3:] == ["apply", "plugin", ":"]
                or prefix == ["apply", "(", "plugin", "="]
            )
            if declaration and plugin_is_applied(tokens, index + 1):
                plugin = True
        for index, (kind, value) in enumerate(tokens):
            if (
                kind != "identifier"
                or value != "alias"
                or tokens[index + 1 : index + 2] != [("symbol", "(")]
            ):
                continue
            end = index + 2
            while end < len(tokens) and tokens[end][1] != ")":
                end += 1
            accessor = "".join(value for _, value in tokens[index + 2 : end])
            if accessor in aliases and plugin_is_applied(tokens, end + 1):
                plugin = True
        if plugin:
            applications.append(str(Path(name).parent))
    if len(applications) != 1 or (platform == "unity" and applications != ["launcher"]):
        finding("application-module-count", ".")
    return {
        "findings": findings,
        "application_modules": applications,
        "module_detection": "literal and version-catalog plugins; verify evaluated convention plugins separately",
        "tree": mode,
        "revision": revision,
        "file_count": len(paths),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--platform", choices=("spatial", "unity"), required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--worktree", action="store_true")
    group.add_argument("--index", action="store_true")
    group.add_argument("--revision")
    parser.add_argument("--package-id")
    parser.add_argument("--template-package", action="append", default=[])
    parser.add_argument("--previous-package")
    args = parser.parse_args()
    try:
        mode = "revision" if args.revision else "index" if args.index else "worktree"
        result = inspect_tree(args.project.resolve(), args.platform, mode, args.revision)
        if args.package_id:
            invalid = (
                not re.fullmatch(r"[A-Za-z]\w*(?:\.[A-Za-z]\w*)+", args.package_id)
                or args.package_id in args.template_package
                or bool(
                    re.match(r"com\.(?:DefaultCompany|UnityTechnologies)\.", args.package_id, re.I)
                )
            )
            if invalid or (args.previous_package and args.package_id != args.previous_package):
                result["findings"].append({"category": "application-package-identity", "file": "."})
        result["package_uniqueness"] = "requires platform evidence"
        result["ok"] = not result["findings"]
    except (OSError, ValueError, KeyError, UnicodeError, ImportError) as error:
        result = {
            "ok": False,
            "findings": [
                {"category": "submission-inspection-unavailable", "detail": type(error).__name__}
            ],
        }
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
