"""Prepare the Skill's pinned workspace venv; no global installs or third-party imports."""

import argparse
from contextlib import contextmanager
import hashlib
import json
import math
import tempfile
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

VERSION = "26.8"
LOCK = Path(__file__).resolve().parents[1] / "requirements.lock.txt"
PROBE = """import importlib.util,json,sys,sysconfig,platform
print(json.dumps(dict(version=list(sys.version_info[:3]),implementation=sys.implementation.name,
abi=sysconfig.get_config_var('SOABI'),platform=sys.platform,machine=platform.machine(),
executable=sys.executable, ensurepip=importlib.util.find_spec('ensurepip') is not None)))"""
SMOKE = """import importlib.metadata,json,tempfile
from pathlib import Path
from pxr import Usd,UsdGeom
assert importlib.metadata.version('usd-core') == '26.8'
with tempfile.TemporaryDirectory(dir=__import__('sys').argv[1]) as folder:
 p=str(Path(folder)/'smoke.usda')
 s=Usd.Stage.CreateNew(p)
 s.SetDefaultPrim(UsdGeom.Xform.Define(s,'/Root').GetPrim())
 s.GetRootLayer().Save()
 reopened=Usd.Stage.Open(p)
 assert reopened.GetDefaultPrim()
print(json.dumps(dict(runtimeVersion=importlib.metadata.version('usd-core'))))"""


class EnvError(Exception):
    def __init__(self, code, message, remediation):
        super().__init__(message)
        self.code, self.remediation = code, remediation


def run(command, timeout=60):
    try:
        return subprocess.run(command, text=True, capture_output=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        raise EnvError(
            "TIMEOUT",
            "Environment command timed out.",
            "Retry preparation after checking network and interpreter responsiveness.",
        ) from None


def probe(executable):
    try:
        result = run([executable, "-I", "-c", PROBE], 20)
        info = json.loads(result.stdout) if result.returncode == 0 else None
    except (OSError, ValueError):
        info = None
    if not info:
        raise EnvError(
            "PYTHON_NOT_FOUND",
            "Cannot run the selected Python interpreter.",
            "Provide --python with an existing compatible CPython executable; this helper does not install Python.",
        )
    if info["implementation"] != "cpython" or not (3, 9) <= tuple(info["version"][:2]) <= (3, 14):
        raise EnvError(
            "UNSUPPORTED_PYTHON",
            "Pinned wheels require CPython 3.9–3.14.",
            "Select an existing compatible CPython using --python.",
        )
    machine = info["machine"].lower()
    if not (
        (info["platform"] == "darwin" and machine in ("arm64", "x86_64"))
        or (info["platform"] in ("win32", "linux") and machine in ("amd64", "x86_64"))
    ):
        raise EnvError(
            "NO_MATCHING_WHEEL",
            "No pinned wheel for this OS/architecture.",
            "Use macOS arm64/x64, Windows x64, or a compatible manylinux x64 environment; source builds are not attempted.",
        )
    return info


@contextmanager
def installation_lock(path, timeout):
    # Kernel locks are released after interruption; the lock file is never unlinked
    # (unlinking a locked inode would let a second installer enter).
    with open(path, "a+b") as handle:
        handle.seek(0, os.SEEK_END)
        if handle.tell() == 0:
            handle.write(b"0")
            handle.flush()
        deadline = time.monotonic() + timeout
        while True:
            try:
                handle.seek(0)
                if os.name == "nt":
                    import msvcrt

                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise EnvError(
                        "ENV_BUSY",
                        "Another preparation holds the environment lock.",
                        "Wait for that preparation to finish, then retry.",
                    ) from None
                time.sleep(0.1)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def atomic_json(path, value):
    # Exclusive creation avoids following a stale or linked temporary file.
    import tempfile

    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=path.name + ".", delete=False
    ) as handle:
        temporary = Path(handle.name)
        handle.write(json.dumps(value, indent=2) + "\n")
    temporary.replace(path)


def venv_python(env, platform):
    return env / ("Scripts/python.exe" if platform == "win32" else "bin/python")


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def smoke(python, directory):
    if not python.is_file():
        return False
    result = run([str(python), "-I", "-c", SMOKE, str(directory)])
    if result.returncode:
        print(result.stderr, file=sys.stderr)
    return result.returncode == 0


def install_error(result):
    detail = (result.stderr + "\n" + result.stdout)[-5000:]
    lowered = detail.lower()
    if "no module named pip" in lowered:
        code, fix = "PIP_UNAVAILABLE", "Select Python with venv/ensurepip support, then retry."
    elif "hashes" in lowered or "hash mismatch" in lowered:
        code, fix = (
            "HASH_MISMATCH",
            "Check the package mirror against the shipped dependency lock; do not bypass hashes.",
        )
    elif any(
        s in lowered
        for s in ("connection", "network", "certificate", "proxy", "timed out", "name resolution")
    ):
        code, fix = (
            "NETWORK_ERROR",
            "Restore permitted network/package-index access and retry; do not switch providers to bypass restrictions.",
        )
    elif "no matching distribution" in lowered or "could not find a version" in lowered:
        code, fix = (
            "NO_MATCHING_WHEEL",
            "Select a supported interpreter/platform and an index serving the pinned wheel.",
        )
    else:
        code, fix = (
            "INSTALL_FAILED",
            "Inspect pip diagnostics on stderr and retry with a compatible writable environment.",
        )
    print(detail, file=sys.stderr)
    raise EnvError(code, "Pinned usd-core wheel installation failed.", fix)


def cache_path(root, target):
    """Check cache-owned paths before reads, writes or cleanup (not venv interpreter links)."""
    for part in [target, *target.parents]:
        if part == root:
            break
        if part.is_symlink() or (part.exists() and not part.resolve().is_relative_to(root)):
            raise EnvError(
                "CACHE_NOT_OWNED",
                "Cache path escapes its private workspace directory.",
                "Use an ordinary workspace cache; existing linked paths will not be changed.",
            )
    return target


def prepare(
    workspace, executable, offline=False, lock_timeout=180, install_timeout=180, no_install=False
):
    if any(not math.isfinite(value) or value < 0 for value in (lock_timeout, install_timeout)):
        raise EnvError(
            "INVALID_TIMEOUT",
            "Timeouts must be finite nonnegative seconds.",
            "Provide a finite nonnegative lock and installation timeout.",
        )
    info = probe(executable)
    lock_hash = hashlib.sha256(LOCK.read_bytes()).hexdigest()
    identity = dict(
        platform=info["platform"],
        machine=info["machine"],
        abi=info["abi"],
        pythonVersion=info["version"],
        baseInterpreter=info["executable"],
        lockSha256=lock_hash,
    )
    key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()[:24]
    root = Path(workspace).expanduser().resolve()
    cache = cache_path(root, root / ".pico-cache" / "openusd")
    cache.mkdir(parents=True, exist_ok=True)
    entry = cache_path(root, cache / key)
    receipt_path = entry / "ready.json"
    env = entry / "venv"
    python = venv_python(env, info["platform"])
    for owned in [receipt_path, env, entry / "owner.json", entry / "preparing.json"]:
        cache_path(root, owned)
    with installation_lock(cache_path(root, cache / (key + ".lock")), lock_timeout):
        marker = entry / "owner.json"
        owner = {"owner": "pico-openusd-mesh", "cacheKey": key}
        if entry.exists() and read_json(marker) != owner:
            raise EnvError(
                "CACHE_NOT_OWNED",
                "Cache directory has no matching ownership marker.",
                "Choose a different workspace or inspect the conflicting directory; it will not be deleted.",
            )
        receipt = read_json(receipt_path)
        if (
            isinstance(receipt, dict)
            and receipt.get("identity") == identity
            and receipt.get("ready") is True
            and receipt.get("interpreterPath") == str(python)
            and smoke(python, entry)
        ):
            return dict(receipt, reused=True)
        if receipt_path.exists():
            receipt_path.unlink()
        if no_install:
            raise EnvError(
                "INSTALLATION_DISABLED",
                "No usable cached environment and installation policy forbids preparation.",
                "Reuse a prepared workspace cache or return this prerequisite to the caller; network availability does not authorize installation.",
            )
        if offline:
            raise EnvError(
                "NETWORK_DISABLED",
                "No usable cached environment and offline mode forbids installation.",
                "Reuse a prepared workspace cache or permit preparation when network access is authorized.",
            )
        if not entry.exists():
            # Publish ownership and directory together; interruption leaves only a private staging dir.
            with tempfile.TemporaryDirectory(dir=cache, prefix=".preparing-") as staging:
                staged = Path(staging) / "entry"
                staged.mkdir()
                atomic_json(staged / "owner.json", owner)
                staged.rename(entry)
        receipt_path.unlink(missing_ok=True)
        atomic_json(entry / "preparing.json", dict(identity=identity, pid=os.getpid()))
        # Rebuild only our own unready venv, at its final location. Never move a venv.
        if env.is_symlink():
            raise EnvError(
                "CACHE_NOT_OWNED",
                "Refusing a symlinked venv directory.",
                "Use a workspace with an ordinary private cache directory.",
            )
        if env.exists():
            shutil.rmtree(env)
        uv = None if info["ensurepip"] else shutil.which("uv")
        if not info["ensurepip"] and uv is None:
            raise EnvError(
                "PIP_UNAVAILABLE",
                "The selected Python has no ensurepip and uv is unavailable.",
                "Put the installed uv on PATH or select a Python with ensurepip support.",
            )
        venv_args = ["--without-pip"] if uv else []
        created = run(
            [info["executable"], "-I", "-m", "venv", *venv_args, str(env)], install_timeout
        )
        if created.returncode:
            print(created.stderr or created.stdout, file=sys.stderr)
            detail = created.stderr + created.stdout
            code = (
                "PIP_UNAVAILABLE"
                if "ensurepip" in detail or "pip" in detail
                else "VENV_UNAVAILABLE"
            )
            raise EnvError(
                code,
                "Could not create the isolated venv.",
                "Select an existing Python with working venv support; no global package is installed.",
            )
        installer = (
            [uv, "--no-config", "pip", "install", "--python", str(python)]
            if uv
            else [
                str(python),
                "-I",
                "-m",
                "pip",
                "--isolated",
                "install",
                "--disable-pip-version-check",
                "--retries",
                "0",
                "--timeout",
                "30",
            ]
        )
        installed = run(
            [
                *installer,
                "--only-binary=:all:",
                "--require-hashes",
                "--no-deps",
                "-r",
                str(LOCK),
            ],
            install_timeout,
        )
        if installed.returncode:
            install_error(installed)
        if not smoke(python, entry):
            raise EnvError(
                "RUNTIME_CHECK_FAILED",
                "Pinned pxr import or Stage save/reopen failed.",
                "Check platform compatibility and retry preparation; the failed environment has no ready receipt.",
            )
        receipt = dict(
            ready=True,
            interpreterPath=str(python),
            runtimeVersion=VERSION,
            errorCode=None,
            cacheKey=key,
            reused=False,
            receiptPath=str(receipt_path),
            identity=identity,
        )
        atomic_json(receipt_path, receipt)
        (entry / "preparing.json").unlink(missing_ok=True)
        return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument(
        "--no-install",
        action="store_true",
        help="Reuse a ready cache; never create a venv or run pip",
    )
    parser.add_argument("--lock-timeout", type=float, default=180)
    parser.add_argument("--install-timeout", type=float, default=180)
    args = parser.parse_args()
    try:
        result = prepare(
            args.workspace,
            args.python,
            args.offline,
            args.lock_timeout,
            args.install_timeout,
            args.no_install,
        )
    except EnvError as error:
        result = dict(
            ready=False,
            interpreterPath=None,
            runtimeVersion=VERSION,
            errorCode=error.code,
            message=str(error),
            remediation=error.remediation,
        )
    except OSError as error:
        result = dict(
            ready=False,
            interpreterPath=None,
            runtimeVersion=VERSION,
            errorCode="PERMISSION_DENIED"
            if isinstance(error, PermissionError)
            else "FILESYSTEM_ERROR",
            message=str(error),
            remediation="Use a writable workspace and an executable existing Python; do not elevate or install globally.",
        )
    print(json.dumps(result))
    return 0 if result["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
