#!/usr/bin/env python3
"""Check declared Preview resources; never execute application JavaScript."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import subprocess
from urllib.parse import urljoin, urlsplit

from check_preview_icon_resources import PreviewParser, check_preview, local_file


REFERENCE = Path(__file__).resolve().parents[1] / "design-reference/runtime"
RESOURCE_KEYS = {
    "src",
    "srcset",
    "cover",
    "coverurl",
    "coverpath",
    "image",
    "img",
    "imageurl",
    "imagepath",
    "imagesrc",
    "iconsrc",
    "iconurl",
    "iconpath",
    "thumbnail",
    "thumbnailurl",
    "thumbnailpath",
    "poster",
    "assetpath",
    "assetsrc",
}
RESOURCE_LISTS = {"assets", "resources", "images", "covers", "icons", "thumbnails"}
IMAGE_PATH = re.compile(r"\.(?:svg|png|jpe?g|gif|webp|avif|bmp|ico)(?:[?#].*)?$", re.I)
JS_TOKENS = re.compile(
    r"(?P<comment>//[^\n]*|/\*[\s\S]*?\*/)|"
    r'(?P<string>"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\'|`(?:\\[\s\S]|[^`\\])*`)|'
    r"(?P<name>[A-Za-z_$][\w$]*)|(?P<punct>[^\s])"
)
JS_REGEX = re.compile(r"/(?:\\.|[^/\\\n\[]|\[(?:\\.|[^\]\\\n])*\])+/[a-z]*")
CSS_TOKENS = re.compile(
    r'/\*[\s\S]*?\*/|url\(\s*(?:"((?:\\.|[^"\\])*)"|\'((?:\\.|[^\'\\])*)\'|([^)]*))\s*\)|'
    r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
    re.I,
)


def key(value):
    return value.lower().replace("_", "").replace("-", "")


def literal(value):
    try:
        if value.startswith("`"):
            if "${" in value:
                return None
            value = (
                '"' + value[1:-1].replace("\\`", "`").replace('"', '\\"').replace("\n", "\\n") + '"'
            )
        return ast.literal_eval(value).replace("\\/", "/")
    except (ValueError, SyntaxError):
        return None


def data_tokens(source):
    """Keep comments, quoted snippets and regex bodies out of declaration matching."""
    tokens, skip_until = [], 0
    for token in JS_TOKENS.finditer(source):
        if token.start() < skip_until or token.lastgroup == "comment":
            continue
        previous = tokens[-1].group() if tokens else ""
        if token.group() == "/" and previous in {"", "=", "(", ":", ",", "[", "{", ";", "return"}:
            regex = JS_REGEX.match(source, token.start())
            if regex:
                skip_until = regex.end()
                continue
        tokens.append(token)
    return tokens


class ResourceParser(PreviewParser):
    def handle_data(self, data):
        if self.stack:
            node = self.stack[-1]
            node["text"] = node.get("text", "") + data


class ResourceScan:
    def __init__(self, preview, target):
        self.preview = Path(preview).resolve()
        self.target = Path(target).resolve()
        self.refs = []
        self.observations = []
        self.visited = set()

    def origin(self, source, line, element, attribute):
        return dict(path=str(source), line=line, element=element, attribute=attribute)

    def observe(self, origin, value, reason):
        self.observations.append(dict(**origin, value=value, reason=reason))

    def bundled_runtime(self, file):
        original = REFERENCE / file.name
        if file.name not in {"components.js", "tokens.css"} or not original.is_file():
            return False
        try:
            return (
                file.resolve() == original.resolve()
                or hashlib.sha256(file.read_bytes()).digest()
                == hashlib.sha256(original.read_bytes()).digest()
            )
        except OSError:
            return False

    def add(self, value, base, origin, dependency=False, document_base=None):
        value = value.strip()
        if not value or value.startswith("#"):
            return
        if "${" in value:
            self.observe(origin, value, "Runtime expression; use the existing interaction review.")
            return
        reference = value.replace("\\", "/")
        if re.match(r"^[A-Za-z]:/", reference):
            reference = PureWindowsPath(reference).as_uri()
        resolved_url = urljoin(base, reference)
        if urlsplit(resolved_url).scheme != "file":
            self.observe(
                origin, value, "Non-local resource; local containment was not checked or fetched."
            )
            return
        try:
            file = Path(os.path.abspath(local_file(reference, base)))
        except ValueError as exc:
            self.observe(origin, value, str(exc))
            return
        if dependency and self.bundled_runtime(file):
            return
        self.refs.append(dict(**origin, value=value, file=str(file)))
        if not dependency or file.suffix.lower() not in {".css", ".js", ".mjs", ".json"}:
            return
        try:
            resolved = file.resolve(strict=True)
            resolved.relative_to(self.target)
            visit = (file, document_base or base)
            if visit in self.visited or not resolved.is_file():
                return
            self.visited.add(visit)
            source = resolved.read_text(encoding="utf-8")
        except (OSError, ValueError):
            return  # The shared file checker reports missing and out-of-project files.
        except UnicodeError:
            self.observe(
                origin,
                value,
                "Source could not be decoded as UTF-8; declarations were not inspected.",
            )
            return
        if file.suffix.lower() == ".css":
            self.css(source, file, file.as_uri(), 1)
        else:
            # Setting img.src or calling Window.fetch uses the document base, even
            # inside an external script. Module imports use the importing file.
            self.data(
                source, file, document_base or base, 1, json_list=file.suffix.lower() == ".json"
            )

    def srcset(self, value, base, origin):
        # URL tokens may contain commas (notably data URLs); descriptors end at a comma.
        position = 0
        while position < len(value):
            while position < len(value) and (value[position].isspace() or value[position] == ","):
                position += 1
            start = position
            while position < len(value) and not value[position].isspace():
                position += 1
            candidate = value[start:position]
            if candidate:
                self.add(candidate.rstrip(","), base, origin)
            if candidate.endswith(","):
                continue
            while position < len(value) and value[position] != ",":
                position += 1

    def css(self, source, file, base, first_line):
        for match in CSS_TOKENS.finditer(source):
            token = match.group()
            if token.startswith("/*"):
                continue
            imported = bool(re.search(r"@import\s*$", source[: match.start()], re.I))
            if token.lower().startswith("url("):
                value = next(v for v in match.groups() if v is not None).strip()
            elif imported:
                value = token[1:-1]
            else:
                continue
            value = re.sub(
                r"\\([0-9a-fA-F]{1,6}\s?|.)",
                lambda m: (
                    chr(int(m[1].strip(), 16))
                    if re.fullmatch(r"[0-9a-fA-F]{1,6}\s?", m[1])
                    else m[1]
                ),
                value,
            )
            origin = self.origin(
                file, first_line + source[: match.start()].count("\n"), "style", "url"
            )
            self.add(value, base, origin, dependency=imported)

    def data(self, source, file, base, first_line, json_list=False):
        tokens = data_tokens(source)
        list_depths = []
        depth = 0
        for i, token in enumerate(tokens):
            text = token.group()
            previous = tokens[i - 1].group() if i else ""
            owner = tokens[i - 2].group() if i > 1 else ""
            owner = literal(owner) if owner.startswith(('"', "'", "`")) else owner
            owner_key = key(owner) if isinstance(owner, str) else ""
            if text == "[":
                depth += 1
                if (previous in {"=", ":"} and owner_key in RESOURCE_LISTS) or (
                    json_list and i == 0
                ):
                    list_depths.append(depth)
            elif text == "]":
                if list_depths and list_depths[-1] == depth:
                    list_depths.pop()
                depth -= 1
            origin = self.origin(
                file, first_line + source[: token.start()].count("\n"), "data", owner or "resource"
            )
            is_field = previous in {"=", ":"} and owner_key in RESOURCE_KEYS
            if token.lastgroup != "string":
                if is_field and text not in {"{", "["}:
                    self.observe(
                        origin,
                        text,
                        "Resource value is computed at runtime; use the existing interaction review.",
                    )
                continue
            value = literal(text)
            if value is None:
                if is_field:
                    self.observe(origin, text, "Resource value is not a static string.")
                continue
            following = tokens[i + 1].group() if i + 1 < len(tokens) else ""
            fetching = (
                previous == "(" and owner == "fetch" and urlsplit(value).path.endswith(".json")
            )
            importing = (
                previous in {"from", "import"} or (previous == "(" and owner == "import")
            ) and urlsplit(value).path.endswith((".js", ".mjs", ".json"))
            in_list = (
                bool(list_depths)
                and bool(IMAGE_PATH.search(value))
                and (
                    previous in {"[", ","}
                    or (previous == ":" and owner_key in {"url", "path", "file"})
                )
            )
            if not (is_field or in_list or fetching or importing):
                continue
            line_end = (
                i + 1 < len(tokens)
                and "\n" in source[token.end() : tokens[i + 1].start()]
                and following
                not in {
                    ".",
                    "[",
                    "(",
                    "+",
                    "-",
                    "*",
                    "/",
                    "?",
                    "&",
                    "|",
                    "^",
                    "%",
                    "in",
                    "instanceof",
                    "=",
                    "!",
                    "<",
                    ">",
                    ":",
                }
                and not following.startswith("`")
            )
            if (
                following not in {"", ",", ";", "}", "]", ")"}
                and not line_end
                and not (importing and following in {"with", "assert"})
            ):
                self.observe(
                    origin,
                    text,
                    "Resource value is part of an expression; use the existing interaction review.",
                )
                continue
            if owner_key == "srcset":
                self.srcset(value, base, origin)
            else:
                module_base = file.as_uri() if file != self.preview else base
                self.add(
                    value,
                    module_base if importing else base,
                    origin,
                    dependency=fetching or importing,
                    document_base=base,
                )

    def collect(self):
        parser = ResourceParser()
        parser.feed(self.preview.read_text(encoding="utf-8"))
        document = self.preview.as_uri()
        base = next(
            (
                urljoin(document, n["attrs"]["href"])
                for n in parser.nodes
                if n["tag"] == "base" and n["attrs"].get("href")
            ),
            document,
        )
        for node in parser.nodes:
            tag, attrs = node["tag"], node["attrs"]
            element = attrs.get("id", tag)
            rel_tokens = (attrs.get("rel") or "").lower().split()
            for attribute in ("src", "srcset", "href", "xlink:href", "poster"):
                image = (
                    (tag in {"img", "sui-icon", "input"} and attribute == "src")
                    or (tag in {"img", "source"} and attribute == "srcset")
                    or (tag == "image" and attribute in {"href", "xlink:href"})
                    or (tag == "video" and attribute == "poster")
                    or (tag == "link" and "icon" in rel_tokens and attribute == "href")
                )
                dependency = (tag == "script" and attribute == "src") or (
                    tag == "link" and "stylesheet" in rel_tokens and attribute == "href"
                )
                if (image or dependency) and attrs.get(attribute):
                    origin = self.origin(self.preview, node["line"], element, attribute)
                    if attribute == "srcset":
                        self.srcset(attrs[attribute], base, origin)
                    else:
                        self.add(attrs[attribute], base, origin, dependency, document_base=base)
            if tag in {"sui-alert-dialog", "sui-spatial-popup"} and attrs.get("surface-image"):
                self.add(
                    attrs["surface-image"],
                    base,
                    self.origin(self.preview, node["line"], element, "surface-image"),
                    document_base=base,
                )
            if attrs.get("image-src"):
                self.add(
                    attrs["image-src"],
                    base,
                    self.origin(self.preview, node["line"], element, "image-src"),
                )
            if attrs.get("style"):
                self.css(attrs["style"], self.preview, base, node["line"])
            if tag == "style":
                self.css(node.get("text", ""), self.preview, base, node["line"])
            if tag == "script" and not attrs.get("src"):
                self.data(
                    node.get("text", ""),
                    self.preview,
                    base,
                    node["line"],
                    json_list=attrs.get("type", "").lower()
                    in {"application/json", "application/ld+json"},
                )


def check_preview_resources(preview, target):
    scan = ResourceScan(preview, target)
    issues = check_preview(preview)
    try:
        scan.collect()
        result = subprocess.run(
            ["node", str(Path(__file__).with_name("check_preview_asset_files.mjs"))],
            input=json.dumps(
                dict(
                    projectRoot=str(scan.target),
                    assets=[dict(id=str(i), src=ref["file"]) for i, ref in enumerate(scan.refs)],
                )
            ),
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode not in (0, 1):
            raise ValueError(
                result.stderr.strip() or result.stdout.strip() or "Shared asset checker failed."
            )
        for issue in json.loads(result.stdout)["issues"]:
            match = re.fullmatch(r"\$\.assets\[(\d+)\]\.src", issue.get("path", ""))
            origin = (
                scan.refs[int(match[1])] if match else scan.origin(scan.preview, 1, "document", "")
            )
            issues.append(
                dict(
                    **origin,
                    level="error",
                    code=issue["code"],
                    message=issue["message"].replace(
                        "update assets[].src", "update this Preview resource reference"
                    ),
                )
            )
    except (
        OSError,
        UnicodeError,
        ValueError,
        KeyError,
        IndexError,
        RecursionError,
        subprocess.TimeoutExpired,
    ) as exc:
        issues.append(
            dict(
                **scan.origin(scan.preview, 1, "document", ""),
                level="error",
                code="preview-resource-checker",
                message=str(exc),
            )
        )
    return dict(
        status="FAIL" if issues else "PASS",
        errors=len(issues),
        issues=issues,
        scope="declared-local-preview-resources",
        coverage="HTML image/icon URLs, CSS URLs/imports, literal resource fields/lists in inline or project-local JS/JSON, and literal JSON fetch/module imports; no application JS execution or remote fetching.",
        resources=scan.refs,
        observations=scan.observations,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = check_preview_resources(args.preview, args.target)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for issue in report["issues"]:
            print(
                f"{issue['path']}:{issue['line']} #{issue['element']}.{issue['attribute']} {issue['code']}: {issue['message']}"
            )
        print(
            f"[preview-resources] {report['status']} errors={report['errors']} observations={len(report['observations'])} (declared resources only)"
        )
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
