#!/usr/bin/env python3
"""Shared Gradle gates and installation of the APK confirmed by the current run."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import time
import uuid
import xml.etree.ElementTree as ET
import zipfile


class GateError(Exception):
    def __init__(self, reason, message, code=1):
        super().__init__(message)
        self.reason = reason
        self.code = code if code > 0 else 1


def write_json(path, value):
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")
    temporary.replace(path)


def digest(path):
    with path.open("rb") as stream:
        checksum = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
        return checksum.hexdigest()


def contained(path, root):
    resolved = path.resolve(strict=True)
    try:
        resolved.relative_to(root.resolve(strict=True))
    except ValueError as exc:
        raise GateError(
            "artifact_outside_project", f"Artifact escapes module outputs: {path}"
        ) from exc
    return resolved


class Project:
    def __init__(self, target):
        self.target = Path(target).resolve(strict=True)
        if not self.target.is_dir():
            raise GateError("target_not_found", f"Not a directory: {self.target}", 2)
        self.scratch = self.target / ".scratch"
        self.scratch.mkdir(exist_ok=True)
        root_result = subprocess.run(
            ["node", str(Path(__file__).with_name("gradle-root.mjs")), str(self.target)],
            capture_output=True,
            text=True,
            check=False,
        )
        if root_result.returncode:
            raise GateError("gradle_root_failed", root_result.stderr.strip(), 2)
        root = root_result.stdout.strip()
        if not root:
            raise GateError("gradlew_not_found", f"gradlew not found above {self.target}", 2)
        self.root = Path(root)
        self.module = ":app" if self.root == self.target else ":" + self.target.name
        self.module_dir = self.target / "app" if self.root == self.target else self.target
        self.build_dir = self.module_dir / "build"
        self.result = self.scratch / "gradle_validation_result.json"


def test_reports(project, log):
    task = project.module + ":testDebugUnitTest"
    if re.search(r"^> Task " + re.escape(task) + r" (?:NO-SOURCE|SKIPPED)\s*$", log, re.M):
        raise GateError(
            "no_unit_tests", "Unit-test task did not execute; old XML is not current evidence.", 3
        )
    directory = project.build_dir / "test-results/testDebugUnitTest"
    totals = dict(tests=0, failures=0, errors=0)
    for file in sorted(directory.glob("TEST-*.xml")):
        root = ET.parse(file).getroot()
        suites = list(root.iter("testsuite"))
        # A testsuites wrapper may repeat aggregate counts; count leaf suites only.
        for suite in suites:
            if suite.find("testsuite") is not None:
                continue
            for field in totals:
                count = int(suite.get(field, "0"))
                if count < 0:
                    raise GateError("unit_test_report", f"Negative {field} count in {file}", 3)
                totals[field] += count
    if totals["tests"] == 0:
        raise GateError("no_unit_tests", f"No JVM unit tests reported under {directory}", 3)
    if totals["failures"] or totals["errors"]:
        raise GateError("unit_tests_failed", f"JUnit reports failures/errors: {totals}", 3)
    return dict(passed=True, **totals, results_dir=str(directory))


def apk_outputs(project):
    outputs = project.build_dir / "outputs/apk"
    manifests = []
    for file in sorted(outputs.glob("**/output-metadata.json")):
        contained(file, outputs)
        metadata = json.loads(file.read_text(encoding="utf-8"))
        if not isinstance(metadata, dict):
            raise GateError("apk_metadata", f"Expected an APK metadata object: {file}")
        if metadata.get("variantName") == "debug":
            manifests.append((file, metadata))
    if len(manifests) != 1:
        raise GateError(
            "apk_metadata",
            "Expected one debug APK output-metadata.json; refusing an arbitrary/old APK.",
        )
    file, metadata = manifests[0]
    contained(file, outputs)
    package = metadata.get("applicationId")
    if not isinstance(package, str) or not re.fullmatch(
        r"[A-Za-z]\w*(?:\.[A-Za-z]\w*)+", package, re.ASCII
    ):
        raise GateError("apk_metadata", "APK metadata has no valid applicationId.")
    if (
        not isinstance(metadata.get("artifactType"), dict)
        or metadata["artifactType"].get("type") != "APK"
    ):
        raise GateError("apk_metadata", "Build output is not an APK.")
    elements = metadata.get("elements")
    if not isinstance(elements, list) or not elements:
        raise GateError("apk_metadata", "No APK elements in build metadata.")
    artifacts = []
    for element in elements:
        if not isinstance(element, dict):
            raise GateError("apk_metadata", "Malformed APK output element.")
        name = element.get("outputFile")
        if not isinstance(name, str) or not name.lower().endswith(".apk"):
            raise GateError("apk_metadata", "APK outputFile is missing or invalid.")
        apk = contained(file.parent / name, outputs)
        filters = element.get("filters", [])
        if not isinstance(filters, list) or not all(isinstance(f, dict) for f in filters):
            raise GateError("apk_metadata", "Malformed APK filters.")
        with zipfile.ZipFile(apk) as archive:
            abis = sorted(
                {
                    p.split("/")[1]
                    for p in archive.namelist()
                    if p.startswith("lib/") and len(p.split("/")) > 2
                }
            )
        artifacts.append(
            dict(
                path=str(apk),
                sha256=digest(apk),
                filters=filters,
                type=element.get("type"),
                native_abis=abis,
            )
        )
    return dict(
        package=package,
        variant="debug",
        metadata_path=str(file.resolve()),
        metadata_sha256=digest(file),
        artifacts=artifacts,
    )


def run_gradle(project, mode, run_id, skip_sync=False, skip_tests=False):
    sync = mode == "sync" or (mode == "verify" and not skip_sync)
    build = mode in {"build", "verify"}
    tests = mode == "tests" or (mode == "verify" and not skip_tests)
    tasks = (
        (["projects"] if sync else [])
        + ([project.module + ":assembleDebug"] if build else [])
        + ([project.module + ":testDebugUnitTest"] if tests else [])
    )
    log_path = project.scratch / "gradle_validation.log"
    result = dict(
        passed=False,
        status="running",
        run_id=run_id,
        target=str(project.target),
        gradle_root=str(project.root),
        module_path=project.module,
        tasks=tasks,
        log=str(log_path),
    )
    # Invalidates an older build receipt before spawning Gradle, including interrupted runs.
    write_json(project.result, result)
    reports = {}
    if sync:
        reports["gradle_sync_result.json"] = dict(
            passed=False,
            reason="not_completed",
            gradle_root=str(project.root),
            module_path=project.module,
            ide_sync_required=True,
            ide_sync_note="Run Android Studio: Sync Project with Gradle Files before first IDE run/config selection.",
            log=str(log_path),
        )
    if build:
        reports["smoke_build_result.json"] = dict(
            passed=False, reason="not_completed", log=str(log_path)
        )
    if tests:
        reports["unit_tests_result.json"] = dict(
            passed=False, reason="not_completed", log=str(log_path)
        )
    for name, report in reports.items():
        write_json(project.scratch / name, dict(report, run_id=run_id))
    try:
        # Existing entry points already require Bash; using argv also supports a
        # non-executable wrapper and paths with spaces on macOS and Git Bash.
        command = [
            "bash",
            (project.root / "gradlew").as_posix(),
            *tasks,
            "--no-daemon",
            "--console=plain",
        ]
        print("[gradle] " + shlex.join(command), flush=True)
        with log_path.open("w", encoding="utf-8") as output:
            process = subprocess.run(
                command, cwd=project.root, stdout=output, stderr=subprocess.STDOUT, check=False
            )
        log = log_path.read_text(encoding="utf-8", errors="replace")
        for active, old_name in (
            (sync, "gradle_sync.log"),
            (build, "smoke_build.log"),
            (tests, "unit_tests.log"),
        ):
            if active:
                shutil.copyfile(log_path, project.scratch / old_name)
        if process.returncode:
            failed = re.search(r"Execution failed for task '([^']+)'", log)
            reason = f"Gradle failed at {failed[1]}" if failed else "Gradle failed"
            print("\n".join(log.splitlines()[-80:]), file=sys.stderr)
            raise GateError("gradle_failed", reason, process.returncode)
        if sync:
            if not re.search(r"Project '" + re.escape(project.module) + r"'", log):
                raise GateError(
                    "module_not_visible_to_gradle",
                    f"Module {project.module} is not visible in projects output.",
                )
            reports["gradle_sync_result.json"].update(
                passed=True, reason="gradle_project_discovered_cli_proxy_for_ide_sync"
            )
            print(
                f"[gradle-sync] PASS module={project.module}; Android Studio IDE sync is still required before first IDE run."
            )
        if build and re.search(
            r"^> Task "
            + re.escape(project.module + ":assembleDebug")
            + r" (?:NO-SOURCE|SKIPPED)\s*$",
            log,
            re.M,
        ):
            raise GateError(
                "apk_build_skipped",
                "APK assembly was skipped; old outputs are not current build evidence.",
            )
        if tests:
            reports["unit_tests_result.json"].update(
                test_reports(project, log), reason="unit_tests_passed"
            )
            print(f"[unit-test] PASS tests={reports['unit_tests_result.json']['tests']}")
        if build:
            result.update(apk_outputs(project))
            reports["smoke_build_result.json"].update(
                passed=True, reason="apk_built", artifacts=result["artifacts"]
            )
            for artifact in result["artifacts"]:
                print(f"[smoke] APK: {artifact['path']}")
        result.update(passed=True, status="passed", reason="gradle_gates_passed")
        return result
    except GateError as exc:
        result.update(status="failed", reason=exc.reason, error=str(exc))
        for report in reports.values():
            if not report["passed"]:
                report.update(reason=exc.reason, error=str(exc))
        raise
    except (OSError, ValueError, TypeError, KeyError, ET.ParseError, zipfile.BadZipFile) as exc:
        result.update(status="failed", reason="invalid_build_output", error=str(exc))
        for report in reports.values():
            if not report["passed"]:
                report.update(reason="invalid_build_output", error=str(exc))
        raise GateError("invalid_build_output", str(exc), 2) from exc
    finally:
        write_json(project.result, result)
        for name, report in reports.items():
            write_json(project.scratch / name, dict(report, run_id=run_id))


def read_build_result(project, path, run_id):
    result = json.loads(Path(path).read_text(encoding="utf-8"))
    if (
        not isinstance(result, dict)
        or not run_id
        or result.get("run_id") != run_id
        or result.get("passed") is not True
        or result.get("target") != str(project.target)
    ):
        raise GateError(
            "stale_build_result", "Build result is not a successful result for this run and target."
        )
    current = apk_outputs(project)
    if any(result.get(field) != current[field] for field in current):
        raise GateError(
            "changed_build_artifacts",
            "APK outputs changed after build verification; rerun the current validation.",
        )
    return result


def select_apk(artifacts, abis, density=None):
    choices = []
    densities = dict(ldpi=120, mdpi=160, tvdpi=213, hdpi=240, xhdpi=320, xxhdpi=480, xxxhdpi=640)
    for artifact in artifacts:
        filters = {}
        for item in artifact["filters"]:
            name = item.get("filterType")
            if name in filters:
                raise GateError("apk_filters", "Duplicate APK filter types.")
            filters[name] = item.get("value", item.get("identifier"))
        if set(filters) - {"ABI", "DENSITY"} or artifact.get("type") == "SPLIT":
            continue  # Do not install one config split as a standalone application.
        abi = filters.get("ABI")
        if abi and abi not in abis:
            continue
        native = artifact["native_abis"]
        if native and not set(native).intersection(abis):
            continue
        dpi = filters.get("DENSITY")
        density_value = str(densities.get(dpi, dpi))
        if re.fullmatch(r"[0-9]+dpi", density_value):
            density_value = density_value[:-3]
        if dpi and density_value != str(density):
            continue
        # Prefer a universal APK, then the device's preferred ABI. Never choose
        # between equally suitable different files based on filesystem order.
        rank = (int(bool(abi)), abis.index(abi) if abi else 0, int(bool(dpi)))
        choices.append((rank, artifact))
    if not choices:
        raise GateError(
            "no_compatible_apk",
            f"No standalone APK compatible with device ABIs {abis} and density {density}.",
        )
    best = min(rank for rank, _ in choices)
    matches = [artifact for rank, artifact in choices if rank == best]
    if len(matches) != 1:
        raise GateError(
            "ambiguous_apk", "Multiple equally compatible APKs; refusing an arbitrary APK."
        )
    return matches[0]


def run_runtime(project, run_id, build_result=None):
    path = project.scratch / "runtime_launch_result.json"
    log_path = project.scratch / "runtime_launch.log"
    result = dict(
        passed=False,
        reason="not_completed",
        run_id=run_id,
        package="",
        activity="",
        log=str(log_path),
    )
    write_json(path, result)
    log_path.write_text("", encoding="utf-8")

    def adb(arguments, serial=None, required=True):
        command = ["adb", *(["-s", serial] if serial else []), *arguments]
        completed = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False
        )
        text = completed.stdout + completed.stderr
        with log_path.open("a", encoding="utf-8") as stream:
            stream.write(shlex.join(command) + "\n" + text + "\n")
        if required and completed.returncode:
            raise GateError(
                "adb_failed", f"{shlex.join(command)} failed: {text.strip()}", completed.returncode
            )
        return text if completed.returncode == 0 else ""

    try:
        if not shutil.which("adb"):
            raise GateError("adb_not_found", "adb not found; cannot prove install/launch.")
        devices = [
            line.split()[0]
            for line in adb(["devices"]).splitlines()
            if re.match(r"^\S+\s+device(?:\s|$)", line)
        ]
        serial = os.environ.get("ANDROID_SERIAL")
        if serial:
            if serial not in devices:
                raise GateError(
                    "no_connected_device", f"Selected device {serial} is not connected/authorized."
                )
        elif len(devices) == 1:
            serial = devices[0]
        else:
            raise GateError(
                "no_connected_device" if not devices else "ambiguous_device",
                "Select exactly one connected device using ANDROID_SERIAL.",
            )
        result["device"] = serial
        built = (
            read_build_result(project, build_result, run_id)
            if build_result
            else run_gradle(project, "build", run_id)
        )
        result["package"] = package = built["package"]
        abis = [
            value.strip()
            for value in adb(["shell", "getprop", "ro.product.cpu.abilist"], serial)
            .strip()
            .split(",")
            if value.strip()
        ]
        if not abis:
            abis = [adb(["shell", "getprop", "ro.product.cpu.abi"], serial).strip()]
        if not any(abis):
            raise GateError("device_abi_unavailable", "Cannot determine target device ABI.")
        density = None
        if any(f.get("filterType") == "DENSITY" for a in built["artifacts"] for f in a["filters"]):
            values = re.findall(
                r"(?:Physical|Override) density:\s*(\d+)", adb(["shell", "wm", "density"], serial)
            )
            density = values[-1] if values else None
        artifact = select_apk(built["artifacts"], abis, density)
        result.update(apk_path=artifact["path"], apk_sha256=artifact["sha256"], device_abis=abis)
        install = adb(["install", "-r", "-t", artifact["path"]], serial)
        if not re.search(r"^Success\s*$", install, re.M):
            raise GateError("apk_install_failed", "APK installation did not report Success.")
        resolved = adb(["shell", "cmd", "package", "resolve-activity", "--brief", package], serial)
        activities = [
            line.strip()
            for line in resolved.splitlines()
            if re.fullmatch(re.escape(package) + r"/\S+", line.strip())
        ]
        if not activities:
            raise GateError(
                "launcher_activity_not_resolved", f"No launcher Activity for {package}."
            )
        result["activity"] = activity = activities[-1]
        adb(["logcat", "-c"], serial, required=False)
        launch = adb(["shell", "am", "start", "-W", "-n", activity], serial)
        if "Status: ok" not in launch:
            if "Status: timeout" not in launch:
                raise GateError("am_start_failed", launch.strip())
            time.sleep(3)
            if not adb(["shell", "pidof", package], serial, required=False).strip():
                raise GateError(
                    "am_start_timeout_process_not_running",
                    "Activity timed out and its process is not running.",
                )
        time.sleep(3)
        logcat = adb(["logcat", "-d", "-v", "time", "-t", "1200"], serial)
        (project.scratch / "runtime_launch_logcat.log").write_text(logcat, encoding="utf-8")
        if re.search(
            r"Process: "
            + re.escape(package)
            + r"(?:[, ]|$)|FATAL EXCEPTION[^\n]*"
            + re.escape(package),
            logcat,
            re.M,
        ):
            raise GateError(
                "android_runtime_crash_after_launch",
                "Crash detected after launch; see runtime logcat.",
            )
        result.update(passed=True, reason="installed_and_launched_without_immediate_crash")
        print(f"[runtime] PASS package={package} apk={artifact['path']} device={serial}")
    except GateError as exc:
        result.update(reason=exc.reason, error=str(exc))
        raise
    except (OSError, ValueError, TypeError, KeyError, zipfile.BadZipFile) as exc:
        result.update(reason="invalid_runtime_input", error=str(exc))
        raise GateError("invalid_runtime_input", str(exc), 2) from exc
    finally:
        write_json(path, result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("sync", "build", "tests", "verify", "runtime"))
    parser.add_argument("target", type=Path)
    parser.add_argument("--run-id")
    parser.add_argument("--build-result", type=Path)
    parser.add_argument("--skip-sync", action="store_true")
    parser.add_argument("--skip-tests", action="store_true")
    args = parser.parse_args()
    if args.build_result and (args.mode != "runtime" or not args.run_id):
        parser.error("--build-result requires runtime mode and the current --run-id")
    try:
        run_id = args.run_id or uuid.uuid4().hex
        # Even failure during project resolution must not leave an older PASS.
        if args.target.is_dir():
            scratch = args.target / ".scratch"
            scratch.mkdir(exist_ok=True)
            name = (
                "runtime_launch_result.json"
                if args.mode == "runtime"
                else "gradle_validation_result.json"
            )
            write_json(
                scratch / name,
                dict(passed=False, status="running", reason="not_completed", run_id=run_id),
            )
        project = Project(args.target)
        if args.mode == "runtime":
            run_runtime(project, run_id, args.build_result)
        else:
            run_gradle(project, args.mode, run_id, args.skip_sync, args.skip_tests)
        return 0
    except GateError as exc:
        print(f"[gradle-validation] FAIL {exc.reason}: {exc}", file=sys.stderr)
        return exc.code
    except (OSError, ValueError, TypeError, KeyError, ET.ParseError, zipfile.BadZipFile) as exc:
        print(f"[gradle-validation] FAIL invalid input/output: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
