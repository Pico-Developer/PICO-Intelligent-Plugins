# Private OpenUSD environment

## Lifecycle

`prepare_env.py` uses only the standard library. It probes an existing Python,
creates a private venv at its final location under
`<workspace>/.pico-cache/openusd/<cache-key>/venv`, installs the shipped
`requirements.lock.txt` and saves a `ready.json` receipt after pxr import and
Stage save/reopen succeed. It never moves a created venv. The key includes OS,
architecture, CPython version/ABI, base interpreter and lock digest.

The dependency is exactly `usd-core==26.8`; the lock records published wheel hashes
from [PyPI's version metadata](https://pypi.org/pypi/usd-core/26.8/json).
Pip uses `--require-hashes --only-binary=:all: --no-deps`, isolated mode, bounded
network timeout and no retries. It cannot build from source or select latest.
No package is installed in the base interpreter or plugin directory.

A kernel file lock serializes writers on macOS/Linux (`flock`) and Windows
(`msvcrt.locking`). The lock file persists; the OS releases its lock if the process
exits. The default lock wait and each setup command timeout are 180 seconds;
`--lock-timeout` and `--install-timeout` can override them. Interrupted preparation
leaves `preparing.json`. A retry rebuilds only the helper-owned unready venv.
No ready receipt is written on failure. A valid cached receipt is reused only
when its identity matches and the same interpreter passes the runtime smoke check.

`--offline` permits cache reuse and forbids a new installation, including pip
cache installation. Separately, `--no-install` represents `installationPolicy: deny`: it
also allows a valid cache but never creates a venv or runs pip on a cache miss, even
when network use is allowed. It returns `INSTALLATION_DISABLED` on that miss. Pass
both flags when both restrictions apply; neither changes providers or authorizes
any paid service.
Workflow callers provide a task-local `context.openusdPreparation` Python entry.
It supplies the workspace and required flags from the current request; run it instead
of the raw helper. The entry itself does not create a venv or install a package.
It is a managed invocation contract, not a sandbox for arbitrary Agent shell commands.
If the Host denies execution/network access, return the actual denial.

Before touching the cache, preparation checks its parent directories, entry, lock,
receipts and venv directory. Linked cache paths are rejected without modifying their
targets. Normal interpreter symlinks inside a private venv remain supported.

### Cache reuse, cleanup, and archives

Keep a ready entry to reuse it for later operations in the same workspace.
To reclaim space, wait for preparations and exports using that cache to finish,
then remove the obsolete `<cache-key>/` entry under `.pico-cache/openusd/`.
Confirm it is an ordinary directory whose `owner.json` names
`pico-openusd-mesh` and whose `cacheKey` matches the directory name. Leave the
sibling `<cache-key>.lock` in place. The next preparation recreates the entry
when installation is allowed.

Exclude `.pico-cache/openusd/` from version control and delivery or evidence
archives. Keep the MeshSpec, export receipt, and exported model files in the
revision archive. The venv and preparation receipts are local to the workspace.

## Compatibility and diagnostics

The pinned release publishes CPython 3.9–3.14 wheels for macOS universal2,
Windows x64 and manylinux x64. Wheel tags are availability evidence, not real
platform acceptance. macOS arm64 with Python 3.12 is the development validation
target; Windows runtime/paths require independent acceptance. Windows arm64 is
not supported by this lock. Linux needs compatible glibc and x64.

| errorCode                             | Meaning / next action                                                                                                                              |
| ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| PYTHON_NOT_FOUND                      | Selected executable cannot run; supply an existing CPython path. If no Python can launch the helper, the Agent reports this prerequisite directly. |
| UNSUPPORTED_PYTHON                    | Select existing CPython 3.9–3.14 with a compatible ABI.                                                                                            |
| VENV_UNAVAILABLE / PIP_UNAVAILABLE    | Use Python with `venv`. If `ensurepip` is absent, put an installed `uv` on PATH to install the locked wheels into the workspace venv.              |
| NO_MATCHING_WHEEL                     | Check platform, Python and access to the pinned package version; do not compile or loosen the lock.                                                |
| NETWORK_DISABLED                      | Offline request has no valid cache; return the block or reuse an already prepared workspace.                                                       |
| INSTALLATION_DISABLED                 | Installation policy denies preparation and no valid cache exists; reuse a prepared workspace cache or report the missing prerequisite.             |
| NETWORK_ERROR                         | Repair permitted connectivity, certificates or package-index access.                                                                               |
| PERMISSION_DENIED / FILESYSTEM_ERROR  | Supply a writable workspace and executable interpreter.                                                                                            |
| HASH_MISMATCH                         | Check package mirror contents against the shipped lock. Never bypass hashes.                                                                       |
| ENV_BUSY / TIMEOUT                    | Let the current preparation finish or fix the timed-out prerequisite, then retry.                                                                  |
| CACHE_NOT_OWNED                       | Inspect the conflicting cache directory or choose a different workspace; unrelated files are not removed.                                          |
| RUNTIME_CHECK_FAILED / INSTALL_FAILED | Inspect stderr diagnostics, fix the reported prerequisite and retry.                                                                               |

Helpers print exactly one JSON result to stdout for operational success/failure;
usage errors use argparse's nonzero usage exit. Subprocess diagnostics go to stderr.
Retain those diagnostics as operation evidence, avoiding credentials in shared logs.
The exporter needs only pxr plus the standard library. No NumPy, trimesh, Blender,
OpenUSD command-line tools or system Python installation is required.

## Shipping closure

Distribute `SKILL.md`, `requirements.lock.txt`, every file in `scripts/`, and both
reference Markdown files together at the same version. The workflow build copies
this source tree to `dist/asset-resources/pico-openusd-mesh`. The actual asset
Agent receives the resource root explicitly. Runtime does not read this repository
or depend on a parent session's installed Skill catalog.
